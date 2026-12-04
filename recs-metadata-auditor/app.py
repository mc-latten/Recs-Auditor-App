from __future__ import annotations

import io
from datetime import datetime

from flask import Flask, jsonify, render_template, request, send_file

from audit.engine import audit_csv_text
from audit.profiles import get_profile
from audit.xlsx_export import rows_to_xlsx_bytes

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 25 * 1024 * 1024


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/api/audit")
def audit_upload():
    uploaded = request.files.get("file")
    if uploaded is None or uploaded.filename == "":
        return jsonify({"error": "Upload a CSV file to audit."}), 400

    csv_text = uploaded.read().decode("utf-8-sig", errors="replace")
    if not csv_text.strip():
        return jsonify({"error": "The uploaded file is empty."}), 400

    profile_id = request.form.get("profile")
    result = audit_csv_text(csv_text, profile_id=profile_id)
    return jsonify(result)


def _download_name(profile_id: str | None, extension: str) -> str:
    profile = get_profile(profile_id)
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    return f"recs-metadata-audit-{profile.download_slug}-{timestamp}.{extension}"


@app.post("/api/download/csv")
def download_csv():
    payload = request.get_json(silent=True) or {}
    annotated_csv = payload.get("annotated_csv")
    if not annotated_csv:
        return jsonify({"error": "No annotated CSV available. Run an audit first."}), 400

    profile_id = payload.get("profile")
    buffer = io.BytesIO(annotated_csv.encode("utf-8"))
    buffer.seek(0)
    return send_file(
        buffer,
        mimetype="text/csv",
        as_attachment=True,
        download_name=_download_name(profile_id, "csv"),
    )


@app.post("/api/download/xlsx")
def download_xlsx():
    payload = request.get_json(silent=True) or {}
    annotated_rows = payload.get("annotated_rows") or []
    issues = payload.get("issues") or []
    if not annotated_rows:
        return jsonify({"error": "No annotated rows available. Run an audit first."}), 400

    profile_id = payload.get("profile")
    xlsx_bytes = rows_to_xlsx_bytes(annotated_rows, _issues_from_payload(issues))
    buffer = io.BytesIO(xlsx_bytes)
    buffer.seek(0)
    return send_file(
        buffer,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        as_attachment=True,
        download_name=_download_name(profile_id, "xlsx"),
    )


def _issues_from_payload(issues: list[dict]):
    from audit.models import Issue

    return [
        Issue(
            row_id=item.get("row_id", ""),
            field=item.get("field", ""),
            severity=item.get("severity", "error"),
            rule=item.get("rule", ""),
            message=item.get("message", ""),
            language=item.get("language", ""),
            category=item.get("category", ""),
            value=item.get("value", ""),
        )
        for item in issues
    ]


if __name__ == "__main__":
    app.run(debug=True, port=5050)
