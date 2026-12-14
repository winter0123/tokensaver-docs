import unittest
from pathlib import Path

from tokensaver_docs import extractors
from tokensaver_docs.engine import format_version


class PdfTextLayoutTests(unittest.TestCase):
    def test_font_size_includes_text_and_page_transform_scales(self):
        self.assertAlmostEqual(
            extractors.pdf_text_size(
                (0.24, 0, 0, 0.24, 0, 639.84),
                (67, 0, 0, 67, 300, 130),
                1,
            ),
            16.08,
        )

    def test_font_size_handles_rotation_and_untransformed_text(self):
        self.assertAlmostEqual(
            extractors.pdf_text_size((0, 1, -1, 0, 0, 0), (0, 0, 12, 0, 0, 0), 1),
            12,
        )
        self.assertAlmostEqual(
            extractors.pdf_text_size(None, (1, 0, 0, 1, 0, 0), 12),
            12,
        )

    def test_scaled_font_sizes_restore_headings_and_paragraph_grouping(self):
        transform = (0.24, 0, 0, 0.24, 0, 639.84)
        def size(scale):
            return extractors.pdf_text_size(transform, (scale, 0, 0, scale, 0, 0), 1)

        blocks = extractors.pdf_markdown_blocks([
            (10, 10, "1. 판매 API 연결 설정", size(67)),
            (100, 10, "첫 문장 첫 줄", size(46)),
            (121.8, 10, "첫 문장 둘째 줄", size(46)),
            (165, 10, "다음 문단", size(46)),
        ])
        self.assertEqual(blocks[0][2], "# 1. 판매 API 연결 설정")
        self.assertEqual(blocks[1][2], "첫 문장 첫 줄 첫 문장 둘째 줄")
        self.assertEqual(blocks[2][2], "다음 문단")
        self.assertEqual(blocks[2][3], "\\n\\n")

    def test_pdf_cache_version_invalidates_old_layout(self):
        self.assertEqual(format_version(Path("sample.pdf")), 10)
        self.assertEqual(format_version(Path("sample.docx")), 4)


if __name__ == "__main__":
    unittest.main()
