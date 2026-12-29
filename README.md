# WhatsApp → Instagram Content Automation

A Make.com scenario created by **Amir Mohammad Farhangian** for a pet-product retail workflow. It receives a product image and caption from WhatsApp Business Cloud, stores the source media in Google Drive, records product data in Google Sheets, and uses AI to prepare Persian Instagram content.

This repository is a sanitized portfolio export of the original nine-module Make scenario. It does not include customer messages, actual store records, account connections, or credentials.

## Workflow

```mermaid
flowchart TD
    A[WhatsApp Business Cloud: watch events] --> B[Iterate incoming messages]
    B --> C{Image messages only}
    C -->|Image| D[Retrieve original media]
    D --> E[Upload image to Google Drive]
    E --> F[Append tracking row to Google Sheets]
    F --> G[AI: extract product name, brand, price]
    G --> H[Update product data]
    H --> I[AI: write Persian social content]
    I --> J[Save generated text in tracking sheet]
```

## What the supplied workflow actually implements

- Event-triggered receipt of WhatsApp messages and filtering for image attachments.
- Retrieval and storage of the original product image.
- Tracking record with sender, timestamp, original caption, media identifiers and publication status.
- Structured AI extraction of product name, brand and exact price from Persian input; missing data must not be invented.
- AI-generated Persian Instagram caption, three-frame story **text**, reel **script** and visual guidelines.
- Storage of the resulting content draft in the same tracking row.

The exported scenario contains **no image-generation, video-rendering or Instagram publishing module**. It generates textual content and creative instructions, not rendered media. There is no verified live run or outcome in this repository.

## Reuse in Make

1. Create a separate scenario and import `blueprint.json`; do not overwrite a working scenario.
2. Configure your own WhatsApp webhook and WhatsApp, Google Drive, Google Sheets and Make AI connections.
3. Replace `REPLACE_WITH_DRIVE_FOLDER_ID` and `REPLACE_WITH_SPREADSHEET_ID` with authorized resources. The original workflow targets a sheet named `Sheet1`.
4. Check the column schema below against an empty, dedicated test spreadsheet.
5. Keep the scenario disabled until integrations and output have been verified with synthetic product information.

The template deliberately omits account-bound connection and webhook identifiers and cached editor restore metadata. Make-specific reconfiguration is required; successful import and external service execution have not been demonstrated by these offline tests.

## Tracking sheet schema

| Column | Purpose |
|---|---|
| A | Timestamp |
| B | WhatsApp sender |
| C | Product name |
| D | Brand |
| E | Price |
| F | Original caption |
| G | WhatsApp media ID |
| H | Drive file ID |
| I | Drive view link |
| J | Processing status |
| K, L | Publication status fields |
| M | Generated AI content draft |

## Offline checks

```sh
python -m unittest discover -s tests -v
```

The tests parse the blueprint, verify the original module sequence, upstream data references, image filter, storage mappings, AI extraction fields, prompt sections, content draft destination and placeholder-only account bindings. They do not require any API calls and do not execute a real Make scenario.

## Portfolio preparation

- The original Make scenario and uploaded file remain unchanged.
- Removed account-specific webhook and connection IDs, Drive and spreadsheet IDs, and cached account labels from the export.
- Replaced Sheets input mode `USER_ENTERED` with `RAW` in the portfolio copy so incoming message text and AI output are treated as text instead of interpreted formulas. Validate date formatting and sheet behavior before live use.
- Preserved the original module sequence, image filter, mappings and AI prompts. The original prompt uses the spelling CAT HUP.
- The tests cannot establish live service compatibility, security of the configured deployment, AI output accuracy, or actual publishing performance.
