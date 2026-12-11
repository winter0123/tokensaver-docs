import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image

from tokensaver_docs import extractors
from tokensaver_docs.engine import format_version, image_link


class FakePdfPage:
    mediabox = types.SimpleNamespace(height=800)

    @property
    def images(self):
        return [object(), object()]

    def get_contents(self):
        return None

    def extract_text(self, visitor_text=None):
        if visitor_text:
            visitor_text("첫 번째 설명", None, (1, 0, 0, 1, 10, 700), None, 12)
            visitor_text("두 번째 설명", None, (1, 0, 0, 1, 10, 500), None, 12)
        return "첫 번째 설명\n두 번째 설명"


class FakeTransformedPdfPage(FakePdfPage):
    def extract_text(self, visitor_text=None):
        if visitor_text:
            visitor_text("변환된 설명", (1, 0, 0, 1, 0, -300), (1, 0, 0, 1, 10, 700), None, 12)
        return "변환된 설명"


class FakeImageObject:
    def __init__(self, top, color):
        self.top = top
        self.color = color

    def get_bounds(self):
        return (10, self.top - 100, 200, self.top)

    def extract(self, prefix):
        Image.new("RGB", (20, 10), self.color).save(f"{prefix}.png")


class FakePdfiumPage:
    def get_objects(self, filter=None):
        return [FakeImageObject(650, "red"), FakeImageObject(250, "blue")]

    def close(self):
        pass


class FakePdfiumDocument:
    def __init__(self, path):
        pass

    def __len__(self):
        return 1

    def __getitem__(self, index):
        return FakePdfiumPage()

    def close(self):
        pass


class PdfInlineImageTests(unittest.TestCase):
    def test_text_and_individual_images_are_interleaved(self):
        fake_pdfium = types.SimpleNamespace(
            PdfDocument=FakePdfiumDocument,
            raw=types.SimpleNamespace(FPDF_PAGEOBJ_IMAGE=3),
        )
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "sample.pdf"
            source.write_bytes(b"fake pdf")
            with patch.object(extractors, "PdfReader") as reader, patch.dict(sys.modules, {"pypdfium2": fake_pdfium}):
                reader.return_value.is_encrypted = False
                reader.return_value.pages = [FakePdfPage()]
                units = list(extractors.extract(source, root, embedded_pdf_images=True))

            self.assertEqual(
                [unit["id"] for unit in units],
                ["page-1-text-1", "page-1-image-1", "page-1-text-2", "page-1-image-2"],
            )
            image_units = [unit for unit in units if unit.get("kind") == "image"]
            self.assertEqual(len(image_units), 2)
            self.assertTrue(all(unit["path"].is_file() for unit in image_units))

            markdown = root / "sample.md"
            markdown.touch()
            links = [image_link(unit["path"], root, markdown) for unit in image_units]
            self.assertTrue(all("images/" in link for link in links))
            self.assertTrue((root / "images").is_dir())

    def test_transformed_text_is_sorted_against_image_bounds(self):
        fake_pdfium = types.SimpleNamespace(
            PdfDocument=FakePdfiumDocument,
            raw=types.SimpleNamespace(FPDF_PAGEOBJ_IMAGE=3),
        )
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "sample.pdf"
            source.write_bytes(b"fake pdf")
            with patch.object(extractors, "PdfReader") as reader, patch.dict(sys.modules, {"pypdfium2": fake_pdfium}):
                reader.return_value.is_encrypted = False
                reader.return_value.pages = [FakeTransformedPdfPage()]
                units = list(extractors.extract(source, root, embedded_pdf_images=True))

        self.assertEqual(
            [unit["id"] for unit in units],
            ["page-1-image-1", "page-1-text-1", "page-1-image-2"],
        )

    def test_pdf_text_is_grouped_into_markdown_headings_and_paragraphs(self):
        blocks = extractors.pdf_markdown_blocks([
            (10, 10, "1. 판매 API 연결 설정", 18),
            (40, 10, "1.1 SPP 앱 등록", 15),
            (75, 10, "SPP(Solution Provider Portal) 로그인", 10),
            (88, 10, "로그인 후 지역 선택", 10),
            (125, 10, "새 앱 클라이언트 추가", 10),
        ])
        self.assertEqual([text for _, _, text, _ in blocks], [
            "# 1. 판매 API 연결 설정",
            "## 1.1 SPP 앱 등록",
            "SPP(Solution Provider Portal) 로그인 로그인 후 지역 선택",
            "새 앱 클라이언트 추가",
        ])

    def test_pdf_paragraph_breaks_follow_relative_vertical_whitespace(self):
        blocks = extractors.pdf_markdown_blocks([
            (10, 10, "첫 문장 첫 줄", 10),
            (22, 10, "첫 문장 둘째 줄", 10),
            (34, 10, "첫 문장 셋째 줄", 10),
            (58, 10, "다음 문단", 10),
            (70, 10, "다음 문단 이어짐", 10),
        ])
        self.assertEqual([block[2] for block in blocks], [
            "첫 문장 첫 줄 첫 문장 둘째 줄 첫 문장 셋째 줄",
            "다음 문단 다음 문단 이어짐",
        ])
        self.assertEqual(blocks[0][3], "")
        self.assertEqual(blocks[1][3], "\\n\\n")

    def test_pdf_heading_is_detected_when_page_has_only_two_font_sizes(self):
        blocks = extractors.pdf_markdown_blocks([
            (10, 10, "1. 설정", 18),
            (40, 10, "본문 설명", 10),
        ])
        self.assertEqual(blocks[0][2], "# 1. 설정")
        self.assertEqual(blocks[1][2], "본문 설명")

    def test_pdf_wrapped_lines_stay_in_one_paragraph(self):
        blocks = extractors.pdf_markdown_blocks([
            (10, 10, "첫 번째 줄", 10),
            (22, 10, "두 번째 줄", 10),
        ])
        self.assertEqual(len(blocks), 1)
        self.assertEqual(blocks[0][2], "첫 번째 줄 두 번째 줄")

    def test_text_position_applies_current_page_transform(self):
        x, y = extractors.pdf_text_origin(
            (1, 0, 0, 1, 0, -300),
            (1, 0, 0, 1, 10, 700),
        )
        self.assertEqual((x, y), (10.0, 400.0))

    def test_text_position_without_page_transform(self):
        self.assertEqual(
            extractors.pdf_text_origin(None, (1, 0, 0, 1, 10, 700)),
            (10.0, 700.0),
        )

    def test_text_position_transforms_origin_through_current_matrix(self):
        self.assertEqual(
            extractors.pdf_text_origin(
                (2, 0, 0, 3, 5, 7),
                (1, 0, 0, 1, 11, 13),
            ),
            (27.0, 46.0),
        )

    def test_invalid_text_matrix_is_rejected(self):
        with self.assertRaises(ValueError):
            extractors.pdf_text_origin(None, (1, 0, 0))

    def test_only_pdf_cache_version_changes(self):
        self.assertEqual(format_version(Path("sample.pdf")), 9)
        self.assertEqual(format_version(Path("sample.docx")), 4)
        self.assertEqual(format_version(Path("sample.xlsx")), 5)


if __name__ == "__main__":
    unittest.main()
