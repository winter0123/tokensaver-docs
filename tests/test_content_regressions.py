import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from docx import Document
from PIL import Image
from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, NameObject

from tokensaver_docs.engine import convert
from tokensaver_docs.media import normalize_image
from tokensaver_docs.providers import PROMPT_VERSION
from tokensaver_docs.storage import digest, file_hash, save_state


class ContentRegressionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.output = self.root / '결과'
        self.profiles = {'image': {'provider': 'codex', 'model': '사용자선택'}}

    def tearDown(self):
        self.temp.cleanup()

    def vector_pdf(self, path):
        writer = PdfWriter()
        page = writer.add_blank_page(width=100, height=100)
        stream = DecodedStreamObject()
        stream.set_data(b'0 0 0 rg 10 10 50 50 re f')
        page[NameObject('/Contents')] = writer._add_object(stream)
        with path.open('wb') as f:
            writer.write(f)

    def test_nested_word_tables_preserve_text_order_and_amounts(self):
        path = self.root / '중첩표.docx'
        doc = Document()
        cell = doc.add_table(rows=1, cols=1).cell(0, 0)
        cell.text = '본문 앞'
        inner = cell.add_table(rows=1, cols=2)
        inner.cell(0, 0).text = '환불액 12345원'
        inner.cell(0, 1).text = '다음 열'
        inner.cell(0, 0).add_table(rows=1, cols=1).cell(0, 0).text = '깊은 표 678원'
        cell.add_paragraph('본문 뒤')
        doc.sections[0].header.add_table(rows=1, cols=1, width=100).cell(0, 0).text = '머리글 표'
        doc.save(path)
        with patch('tokensaver_docs.providers.generate', side_effect=AssertionError('AI 호출 금지')):
            result = convert(path, self.output)
        text = (self.output / (path.name + '.md')).read_text()
        for expected in ('환불액 12345원', '깊은 표 678원', '다음 열', '머리글 표'):
            self.assertIn(expected, text)
        self.assertLess(text.index('본문 앞'), text.index('환불액 12345원'))
        self.assertLess(text.index('환불액 12345원'), text.index('본문 뒤'))
        self.assertEqual(result[0]['status'], '완료')

    def test_vector_pdf_is_blocked_without_model_instead_of_declared_empty(self):
        path = self.root / '벡터.pdf'
        self.vector_pdf(path)
        with patch('tokensaver_docs.providers.generate', side_effect=AssertionError('모델 미설정')):
            result = convert(path, self.output)
        self.assertEqual(result[0]['status'], '차단')
        self.assertNotIn('(빈 페이지)', (self.output / (path.name + '.md')).read_text())

    def test_vector_pdf_uses_selected_image_model_and_empty_page_does_not(self):
        path = self.root / '벡터.pdf'
        self.vector_pdf(path)
        with patch('tokensaver_docs.providers.generate', return_value={'text': json.dumps({'image_text': '검은 도형', 'image_description': 'fixture image'}), 'usage': {}}) as ai:
            result = convert(path, self.output, profiles=self.profiles)
        self.assertEqual(ai.call_count, 1)
        self.assertEqual(result[0]['status'], '완료')
        self.assertIn('검은 도형', (self.output / (path.name + '.md')).read_text())
        blank = self.root / '빈문서.pdf'
        writer = PdfWriter()
        writer.add_blank_page(width=100, height=100)
        with blank.open('wb') as f:
            writer.write(f)
        with patch('tokensaver_docs.providers.generate', side_effect=AssertionError('빈 페이지 AI 낭비')):
            result = convert(blank, self.output, profiles=self.profiles)
        self.assertEqual(result[0]['status'], '완료')
        self.assertIn('(빈 페이지)', (self.output / (blank.name + '.md')).read_text())

    def test_transparent_pixels_are_composited_on_white_without_losing_text(self):
        for mode in ('RGBA', 'LA', 'P'):
            with self.subTest(mode=mode):
                source = self.root / f'{mode}.png'
                target = self.root / f'{mode}-처리.png'
                if mode == 'RGBA':
                    im = Image.new(mode, (5, 5), (0, 0, 0, 0))
                    im.putpixel((2, 2), (0, 0, 0, 255))
                elif mode == 'LA':
                    im = Image.new(mode, (5, 5), (0, 0))
                    im.putpixel((2, 2), (0, 255))
                else:
                    im = Image.new(mode, (5, 5), 0)
                    im.putpalette([0, 0, 0, 0, 0, 0] + [0] * 762)
                    im.putpixel((2, 2), 1)
                    im.info['transparency'] = 0
                im.save(source)
                original_hash = file_hash(source)
                normalize_image(source, target)
                with Image.open(target) as result:
                    self.assertEqual(result.getpixel((0, 0)), (255, 255, 255))
                    self.assertEqual(result.getpixel((2, 2)), (0, 0, 0))
                self.assertEqual(file_hash(source), original_hash)

    def test_multiframe_tiff_transcribes_each_frame_and_reuses_cache(self):
        path = self.root / '여러장.tiff'
        Image.new('RGB', (20, 20), 'red').save(path, save_all=True, append_images=[Image.new('RGB', (20, 20), 'blue')])
        seen = []

        def transcribe(image, kind, profile):
            with Image.open(image) as im:
                seen.append(im.getpixel((0, 0)))
            return {'text': json.dumps({'image_text': f'{len(seen)}번째 전사', 'image_description': 'fixture image'}), 'usage': {}}

        with patch('tokensaver_docs.providers.generate', side_effect=transcribe):
            result = convert(path, self.output, profiles=self.profiles)
            convert(path, self.output, profiles=self.profiles)
        self.assertEqual(seen, [(255, 0, 0), (0, 0, 255)])
        self.assertEqual(result[0]['status'], '완료')
        text = (self.output / (path.name + '.md')).read_text()
        self.assertNotIn('프레임 1/2', text)
        self.assertNotIn('프레임 2/2', text)
        self.assertLess(text.index('1번째 전사'), text.index('2번째 전사'))

    def test_multiframe_tiff_resume_only_failed_frame(self):
        path = self.root / '재개.tiff'
        Image.new('RGB', (20, 20), 'red').save(path, save_all=True, append_images=[Image.new('RGB', (20, 20), 'blue')])
        with patch('tokensaver_docs.providers.generate', side_effect=[{'text': json.dumps({'image_text': '앞장', 'image_description': 'fixture image'}), 'usage': {}}, RuntimeError('실패')]) as ai:
            result = convert(path, self.output, profiles=self.profiles)
        self.assertEqual(ai.call_count, 2)
        self.assertEqual(result[0]['status'], '부분완료')
        with patch('tokensaver_docs.providers.generate', return_value={'text': json.dumps({'image_text': '뒷장', 'image_description': 'fixture image'}), 'usage': {}}) as ai:
            result = convert(path, self.output, profiles=self.profiles)
        self.assertEqual(ai.call_count, 1)
        self.assertEqual(result[0]['status'], '완료')

    def test_old_incorrect_image_cache_is_not_reused(self):
        path = self.root / '과거.png'
        Image.new('RGBA', (5, 5), (0, 0, 0, 0)).save(path)
        self.output.mkdir()
        target = self.output / (path.name + '.md')
        target.write_text('과거의 잘못된 전사')
        legacy_signature = digest(json.dumps({'source': file_hash(path), 'profiles': self.profiles,
                                             'pages': [], 'chunk': None, 'version': 1,
                                             'prompt': PROMPT_VERSION}, sort_keys=True).encode())
        save_state(self.output, {'version': 1, 'records': {target.name: {
            'source': str(path.resolve()), 'signature': legacy_signature,
            'output_hash': file_hash(target), 'status': '완료',
            'units': {'image': {'text': '과거의 잘못된 전사'}},
        }}})
        with patch('tokensaver_docs.providers.generate', return_value={'text': json.dumps({'image_text': '수정된 전사', 'image_description': 'fixture image'}), 'usage': {}}) as ai:
            result = convert(path, self.output, profiles=self.profiles)
        self.assertEqual(ai.call_count, 1)
        self.assertEqual(result[0]['status'], '완료')
        self.assertEqual(target.read_text(), '과거의 잘못된 전사')
        self.assertIn('수정된 전사', Path(result[0]['output']).read_text())

    def test_old_xlsx_embedded_image_cache_is_invalidated(self):
        from openpyxl import Workbook
        from openpyxl.drawing.image import Image as SheetImage
        image = self.root / '내장.png'
        Image.new('RGBA', (5, 5), (0, 0, 0, 0)).save(image)
        path = self.root / '내장이미지.xlsx'
        book = Workbook()
        book.active.add_image(SheetImage(str(image)))
        book.save(path)
        self.output.mkdir()
        target = self.output / (path.name + '.md')
        target.write_text('과거 이미지 전사')
        legacy = digest(json.dumps({'source': file_hash(path), 'profiles': self.profiles,
                                   'pages': [], 'chunk': None, 'version': 1,
                                   'prompt': PROMPT_VERSION}, sort_keys=True).encode())
        save_state(self.output, {'version': 1, 'records': {target.name: {
            'source': str(path.resolve()), 'signature': legacy, 'status': '확인필요',
            'output_hash': file_hash(target), 'units': {},
        }}})
        with patch('tokensaver_docs.providers.generate', return_value={'text': json.dumps({'image_text': '새 이미지 전사', 'image_description': 'fixture image'}), 'usage': {}}) as ai:
            result = convert(path, self.output, profiles=self.profiles)
        self.assertEqual(ai.call_count, 1)
        self.assertEqual(target.read_text(), '과거 이미지 전사')
        self.assertIn('새 이미지 전사', Path(result[0]['output']).read_text())

    def test_docx_headings_and_images_render_cleanly(self):
        from docx.shared import Inches
        path = self.root / '가이드.docx'
        image_path = self.root / 'embedded.png'
        Image.new('RGB', (8, 8), 'blue').save(image_path)
        doc = Document()
        doc.add_heading('1. 판매 API 연결 설정', level=1)
        doc.add_heading('1.1 SPP 앱 등록', level=2)
        doc.add_paragraph('SPP(Solution Provider Portal) 로그인')
        doc.add_picture(str(image_path), width=Inches(0.2))
        doc.save(path)

        result = convert(path, self.output, transcribe_images=False)[0]
        content = Path(result['output']).read_text(encoding='utf-8')
        self.assertIn('# 1. 판매 API 연결 설정', content)
        self.assertIn('## 1.1 SPP 앱 등록', content)
        self.assertIn('SPP(Solution Provider Portal) 로그인', content)
        self.assertIn('](images/', content)
        for generated in ('가이드.docx', str(path), '원본:', '상태:', '본문 문단', '본문 이미지',
                          '이미지 내용 정리 안 함', '확인 필요:', '전사 설정:'):
            self.assertNotIn(generated, content)
        images, = (self.output / 'images').glob('*.png')
        self.assertEqual(images.read_bytes(), image_path.read_bytes())

    def test_prepare_defaults_markdown_beside_source_for_document(self):
        from tokensaver_docs.preparation import prepare_documents
        path = self.root / 'same-folder.docx'
        doc = Document()
        doc.add_paragraph('본문')
        doc.save(path)
        result = prepare_documents(path, transcribe_images=False)
        self.assertEqual(Path(result['files'][0]['output']).resolve(), (self.root / 'same-folder.docx.md').resolve())
        self.assertFalse((self.root / 'converted').exists())
        self.assertEqual((self.root / 'same-folder.docx.md').read_text(encoding='utf-8').strip(), '본문')

    def test_directory_conversion_keeps_markdown_and_generated_images_beside_sources(self):
        source_dir = self.root / 'source'
        source_dir.mkdir()
        docx_path = source_dir / 'guide.docx'
        image_path = self.root / 'inside.png'
        Image.new('RGB', (8, 8), 'green').save(image_path)
        doc = Document()
        doc.add_paragraph('본문')
        doc.add_picture(str(image_path))
        doc.save(docx_path)

        results = convert(source_dir, source_dir, transcribe_images=False)
        self.assertEqual(len(results), 1)
        markdown = source_dir / 'guide.docx.md'
        self.assertTrue(markdown.is_file())
        content = markdown.read_text(encoding='utf-8')
        self.assertIn('](images/', content)
        self.assertNotIn('본문 이미지', content)
        self.assertNotIn('이미지 내용 정리 안 함', content)
        generated, = (source_dir / 'images').glob('*.png')
        self.assertEqual(generated.read_bytes(), image_path.read_bytes())
        self.assertEqual(len(convert(source_dir, source_dir, transcribe_images=False)), 1)

    def test_pdf_markdown_contains_text_only_not_page_or_warning_metadata(self):
        path = self.root / 'text.pdf'
        writer = PdfWriter()
        page = writer.add_blank_page(width=100, height=100)
        from pypdf.generic import DecodedStreamObject
        stream = DecodedStreamObject()
        stream.set_data(b'BT /F1 12 Tf 10 10 Td (PDF body) Tj ET')
        page[NameObject('/Contents')] = writer._add_object(stream)
        with path.open('wb') as f:
            writer.write(f)
        with patch('tokensaver_docs.engine.units', return_value=[{'id': 'page-1', 'title': '페이지 1', 'text': 'PDF body', 'warning': '확인 필요: fixture warning'}, {'id': 'warning', 'title': '확인 사항', 'text': 'PDF extraction warning', 'warning': '원본에서 확인하세요'}]):
            result = convert(path, self.output)[0]
        content = Path(result['output']).read_text(encoding='utf-8')
        self.assertIn('PDF body', content)
        for generated in (path.name, str(path), '원본:', '상태:', '페이지 1', '확인 필요:', 'PDF extraction warning', '원본에서 확인하세요'):
            self.assertNotIn(generated, content)

    def test_prepare_directory_with_nested_documents_uses_source_tree_as_output(self):
        from tokensaver_docs.preparation import prepare_documents
        source_dir = self.root / 'project'
        nested = source_dir / 'references'
        nested.mkdir(parents=True)
        path = nested / 'guide.docx'
        image_path = self.root / 'nested-image.png'
        Image.new('RGB', (8, 8), 'purple').save(image_path)
        doc = Document()
        doc.add_paragraph('Nested body')
        doc.add_picture(str(image_path))
        doc.save(path)
        result = prepare_documents(source_dir, transcribe_images=False)
        self.assertEqual(len(result['files']), 1)
        self.assertEqual(Path(result['files'][0]['output']).resolve(), (nested / 'guide.docx.md').resolve())
        self.assertFalse((source_dir / 'converted').exists())
        markdown = (nested / 'guide.docx.md').read_text(encoding='utf-8')
        self.assertIn('Nested body', markdown)
        self.assertIn('](images/', markdown)
        saved_image, = (nested / 'images').glob('*.png')
        self.assertEqual(saved_image.read_bytes(), image_path.read_bytes())
        self.assertFalse((source_dir / 'images').exists())
        repeated = prepare_documents(source_dir, transcribe_images=False)
        self.assertEqual(len(repeated['files']), 1)

    def test_legacy_converted_folder_is_not_recursively_reprocessed(self):
        source_dir = self.root / 'project'
        legacy = source_dir / 'converted' / 'assets'
        legacy.mkdir(parents=True)
        docx_path = source_dir / 'guide.docx'
        doc = Document()
        doc.add_paragraph('Current source')
        doc.save(docx_path)
        Image.new('RGB', (8, 8), 'red').save(legacy / 'old-output.png')

        results = convert(source_dir, source_dir, transcribe_images=False)
        self.assertEqual([Path(item['file']).name for item in results], ['guide.docx'])
        self.assertTrue((legacy / 'old-output.png').is_file())
        self.assertFalse((legacy / 'old-output.png.md').exists())


if __name__ == '__main__':
    unittest.main()
