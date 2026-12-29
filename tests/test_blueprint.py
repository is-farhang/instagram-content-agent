"""Offline structural regression checks for the sanitized Make blueprint."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCUMENT = json.loads((ROOT / "blueprint.json").read_text(encoding="utf-8"))
FLOW = DOCUMENT["flow"]
BY_ID = {m["id"]: m for m in FLOW}


def leaves(obj):
    if isinstance(obj, dict):
        for key, value in obj.items():
            yield key, value
            yield from leaves(value)
    elif isinstance(obj, list):
        for value in obj:
            yield from leaves(value)


class BlueprintTests(unittest.TestCase):
    def test_nine_unique_modules_in_original_order(self):
        expected = [
            (1, "whatsapp-business-cloud:watchEvents2"),
            (5, "builtin:BasicFeeder"),
            (2, "whatsapp-business-cloud:getMedia"),
            (6, "google-drive:uploadAFile"),
            (8, "google-sheets:addRow"),
            (9, "ai-tools:Extract"),
            (10, "google-sheets:updateRow"),
            (11, "ai-tools:Ask"),
            (12, "google-sheets:updateCell"),
        ]
        self.assertEqual([(m["id"], m["module"]) for m in FLOW], expected)
        self.assertEqual(len(BY_ID), len(FLOW))

    def test_mappings_reference_earlier_modules(self):
        seen = set()
        for module in FLOW:
            for _, value in leaves([module.get("mapper", {}), module.get("filter")]):
                if isinstance(value, str):
                    refs = {int(n) for n in re.findall(r"\b(\d+)\.[A-Za-z]", value)
                            if "{{" in value}
                    self.assertTrue(refs <= seen, (module["id"], refs - seen))
            seen.add(module["id"])

    def test_image_only_filter(self):
        self.assertEqual(BY_ID[5]["mapper"]["array"], "{{1.messages}}")
        self.assertEqual(BY_ID[2]["filter"]["conditions"],
                         [[{"a": "{{5.type}}", "b": "image", "o": "text:equal"}]])
        self.assertEqual(BY_ID[2]["mapper"]["mediaId"], "{{5.image.id}}")

    def test_original_media_storage(self):
        mapper = BY_ID[6]["mapper"]
        self.assertEqual(mapper["data"], "{{2.mediaData}}")
        self.assertEqual(mapper["filename"], "{{2.mediaName}}")
        self.assertFalse(mapper["convert"])
        self.assertEqual(mapper["folderId"], "REPLACE_WITH_DRIVE_FOLDER_ID")

    def test_tracking_row(self):
        values = BY_ID[8]["mapper"]["values"]
        self.assertEqual(values["0"], "{{now}}")
        self.assertEqual(values["1"], "{{5.from}}")
        self.assertEqual(values["5"], "{{5.image.caption}}")
        self.assertEqual(values["7"], "{{6.id}}")
        self.assertEqual(values["8"], "{{6.webViewLink}}")
        self.assertEqual([values[k] for k in ("9", "10", "11")],
                         ["Pending", "Not Published", "Not Published"])

    def test_extraction_fields(self):
        mapper = BY_ID[9]["mapper"]
        self.assertEqual(mapper["input"], "{{5.image.caption}}")
        self.assertEqual([f["name"] for f in mapper["fields"]], ["product_name", "brand", "price"])
        self.assertTrue(all(f["type"] == "string" for f in mapper["fields"]))

    def test_extracted_data_updates_same_row(self):
        mapper = BY_ID[10]["mapper"]
        self.assertEqual(mapper["rowNumber"], "{{8.rowNumber}}")
        for col, field in zip(("2", "3", "4"), ("product_name", "brand", "price")):
            self.assertEqual(mapper["values"][col], '{{get(9.information; "' + field + '")}}')

    def test_prompt_four_text_outputs_and_no_fabrication(self):
        prompt = BY_ID[11]["mapper"]["input"]
        for section in ("INSTAGRAM CAPTION", "INSTAGRAM STORY", "REEL SCRIPT", "VISUAL GUIDELINES"):
            self.assertIn(section, prompt)
        self.assertIn("Never invent prices", prompt)
        self.assertIn("Do not claim that images or videos have already been generated or published", prompt)
        self.assertIn("{{5.image.caption}}", prompt)

    def test_draft_written_to_original_row(self):
        mapper = BY_ID[12]["mapper"]
        self.assertEqual(mapper["cell"], "M{{8.rowNumber}}")
        self.assertEqual(mapper["value"], "{{11.answer}}")

    def test_no_bound_connections_or_restore_cache(self):
        for module in FLOW:
            for key in ("__IMTCONN__", "__IMTHOOK__", "makeConnectionId"):
                self.assertNotIn(key, module["parameters"])
            self.assertNotIn("restore", module["metadata"])

    def test_sheet_placeholders_and_raw_values(self):
        for module in (BY_ID[8], BY_ID[10], BY_ID[12]):
            mapper = module["mapper"]
            self.assertEqual(mapper["spreadsheetId"], "REPLACE_WITH_SPREADSHEET_ID")
            self.assertEqual(mapper["sheetId"], "Sheet1")
            self.assertEqual(mapper["valueInputOption"], "RAW")

    def test_no_common_plaintext_secret_patterns(self):
        text = (ROOT / "blueprint.json").read_text(encoding="utf-8")
        for pattern in (r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----",
                        r"sk-(?:proj-)?[A-Za-z0-9_-]{30,}",
                        r"gh[pousr]_[A-Za-z0-9_]{30,}",
                        r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}"):
            self.assertIsNone(re.search(pattern, text))
