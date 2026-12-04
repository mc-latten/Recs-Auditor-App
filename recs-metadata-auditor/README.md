# Recs Metadata Auditor

Web app for auditing Adobe Recommendations catalog CSV exports. Flags metadata issues so edits can be passed to the localization team.

## Run locally

```bash
cd recs-metadata-auditor
python3 -m pip install -r requirements.txt
python3 app.py
```

Open [http://127.0.0.1:5050](http://127.0.0.1:5050), choose an audit profile, upload a CSV, review flagged issues, and download annotated CSV or Excel.

## Audit profiles

### General EN (Primary requirements)

Audits **English rows only** (`language = en`) across any content type in the export.

Checks meta title length and trademark symbols, meta description length and duplication, product/topic tag presence and counts, and primary tag warnings.

Non-English rows are flagged as `wrong_language_for_profile`.

### General (All languages)

Audits **all languages and content types** in one pass using the same primary requirements as General EN (including 50–60 / 155–160 length targets).

Also checks that meta descriptions match the row language (untranslated or wrong-language messages are errors). Does **not** apply certification-specific title rules.

### Product pages (All languages)

Audits product-page exports in **all languages** with the same title, description, product-tag, and message-language checks as General (All languages), with these differences:

- **Topic taxonomy is not checked** (product pages do not require topic tags).
- **`taxonomy-product-line` is required** (blank values are errors).
- Title/description overlap uses a **near-identical** similarity check (default ratio `0.80`) instead of the looser substring “repeats title” rule. Exact title==description is still an error. Tune `NEAR_IDENTICAL_TITLE_MESSAGE_RATIO` in `audit/row_utils.py` if needed.

### Certifications (All languages)

Audits **certification** rows in all languages. Non-certification rows are flagged as `invalid_content_type`.

Includes message language checks and certification title rules for ZH, FR, and JA.

## CSV export for Google Sheets

The annotated CSV keeps all original catalog columns unchanged and appends audit columns grouped by field area:

- `audit_profile` — `general_en`, `general_all_langs`, `product_pages_all_langs`, or `cert_all_langs`
- `audit_status` — `pass` or `issues_found`
- `audit_severities` — comma-separated severities (`error`, `warning`)
- `audit_title_issues` — title/name issues for the row
- `audit_description_issues` — message/description issues for the row
- `audit_product_taxonomy_issues` — product tag issues for the row
- `audit_topic_taxonomy_issues` — topic tag issues for the row
- `audit_issues` — full summary of every issue on the row (last column)

Field-group columns use `[severity] Rule label | message`. Rows with multiple issues in the same area join them with ` || `. The summary column also includes the rule ID and flagged field for row-level issues such as language or content type.

Import into Google Sheets and filter like the app:

- Errors only: filter `audit_severities` → Text contains `error`
- Title issues: filter `audit_title_issues` → is not empty
- Description issues: filter `audit_description_issues` → is not empty
- Product taxonomy issues: filter `audit_product_taxonomy_issues` → is not empty
- Topic taxonomy issues: filter `audit_topic_taxonomy_issues` → is not empty
- Search: filter on `id` or `audit_issues`

## Excel export

Download **annotated Excel** to get background color highlighting on flagged cells (errors and warnings use rule-specific colors).

## Expected CSV columns

Minimum useful columns:

- `id`
- `name`
- `message`
- `language`
- `category` or `recommendationsGroup`
- `taxonomy-product`, `taxonomy-product-primary`
- `taxonomy-product-line` (required for Product pages profile)
- `taxonomy-topic`, `taxonomy-topic-primary`

## Tests

```bash
python3 test_message_language.py
python3 test_primary_en.py
python3 test_general_all_langs.py
python3 test_product_pages.py
```
