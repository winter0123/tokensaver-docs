import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image
from tokensaver_docs.image_analysis import analyze_image
from tokensaver_docs.providers import ConversionError, IMAGE_PROMPT, IMAGE_PROMPT_VERSION, ProviderRequired
from tokensaver_docs.shared_cache import UnitStore


class ImageAnalysisTests(unittest.TestCase):
    def test_prompt_separates_screen_text_from_visual_description(self):
        self.assertIn('화면 UI·기사 제목·캡션·본문', IMAGE_PROMPT)
        self.assertIn('글자가 아닌 시각 자료', IMAGE_PROMPT)
        self.assertIn('주변 기사 문구와 섞지 말고', IMAGE_PROMPT)
        self.assertIn('image_region', IMAGE_PROMPT)
        self.assertEqual(IMAGE_PROMPT_VERSION, '4')

    def test_text_and_description_are_reused_without_second_model_call(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            asset = root / 'image.png'
            Image.new('RGB', (8, 8), 'red').save(asset)
            profile = {'provider': 'openrouter', 'model': 'chosen:free'}
            store = UnitStore(root)
            with patch('tokensaver_docs.image_analysis.providers.generate', return_value={'text': json.dumps({'image_text': '환불 안내', 'image_description': '빨간 사각형.'}), 'usage': {'input_tokens': 7}}) as generate:
                calls = []
                record, cached = analyze_image(asset, profile, store, on_call=lambda: calls.append(1))
                reused, cached_again = analyze_image(asset, None, store, on_call=lambda: calls.append(1))
            self.assertFalse(cached)
            self.assertTrue(cached_again)
            self.assertEqual(record, reused)
            self.assertEqual(len(calls), 1)
            self.assertEqual(generate.call_count, 1)
            self.assertEqual(record['text'], '환불 안내\n\n**이미지 설명**\n\n빨간 사각형.')
            self.assertEqual(record['usage']['input_tokens'], 7)

    def test_region_is_validated_and_preserved(self):
        with tempfile.TemporaryDirectory() as temp:
            asset = Path(temp) / 'image.png'
            Image.new('RGB', (8, 8)).save(asset)
            profile = {'provider':'opencode','model':'vision'}
            output = json.dumps({'image_text':'기사 제목','image_description':'왼쪽 사진',
                                 'image_region':[0.02,0.18,0.34,0.76]}, ensure_ascii=False)
            with patch('tokensaver_docs.image_analysis.providers.generate', return_value={'text':output}):
                record, _ = analyze_image(asset, profile, None)
            self.assertEqual(record['image_region'], [0.02,0.18,0.34,0.76])
            for region in ([0,0,1], [0.8,0,0.2,1], [0,0,1.1,1], 'all'):
                bad = json.dumps({'image_text':'제목','image_description':'사진','image_region':region})
                with patch('tokensaver_docs.image_analysis.providers.generate', return_value={'text':bad}):
                    with self.assertRaises(ConversionError):
                        analyze_image(asset, profile, None)

    def test_fenced_or_prefaced_json_is_parsed_without_losing_layout(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            asset = root / 'image.png'
            Image.new('RGB', (8, 8)).save(asset)
            profile = {'provider': 'opencode', 'model': 'openrouter/vision-model'}
            output = '분석 결과입니다.\n```json\n' + json.dumps({
                'image_text': '제목\n\n| 날짜 | 기사 |\n|---|---|\n| 12월 1일 | 환불 안내 |',
                'image_description': '여러 기사 카드가 세로로 배치된 화면.'
            }, ensure_ascii=False) + '\n```'
            with patch('tokensaver_docs.image_analysis.providers.generate',
                       return_value={'text': output, 'usage': {}}):
                record, cached = analyze_image(asset, profile, None)
            self.assertFalse(cached)
            self.assertIn('| 날짜 | 기사 |', record['image_text'])
            self.assertIn('12월 1일', record['image_text'])
            self.assertIn('기사 카드가 세로로 배치', record['image_description'])

    def test_textless_image_is_valid_and_description_only_is_not_prefixed_with_empty_text(self):
        with tempfile.TemporaryDirectory() as temp:
            asset = Path(temp) / 'photo.png'
            Image.new('RGB', (8, 8), 'blue').save(asset)
            output = json.dumps({'image_text': '', 'image_description': '파란색 물체가 보입니다.'}, ensure_ascii=False)
            with patch('tokensaver_docs.image_analysis.providers.generate',
                       return_value={'text': output, 'usage': {}}):
                record, cached = analyze_image(asset, {'provider': 'opencode', 'model': 'openrouter/vision'}, None)
            self.assertFalse(cached)
            self.assertEqual(record['image_text'], '')
            self.assertEqual(record['text'], '**이미지 설명**\n\n파란색 물체가 보입니다.')

    def test_text_only_image_does_not_require_redundant_description(self):
        with tempfile.TemporaryDirectory() as temp:
            asset = Path(temp) / 'text.png'
            Image.new('RGB', (8, 8), 'white').save(asset)
            output = json.dumps({'image_text': '# 안내\n\n환불은 7일 이내 가능합니다.', 'image_description': ''}, ensure_ascii=False)
            with patch('tokensaver_docs.image_analysis.providers.generate',
                       return_value={'text': output, 'usage': {}}):
                record, _ = analyze_image(asset, {'provider': 'opencode', 'model': 'openrouter/vision'}, None)
            self.assertEqual(record['text'], '# 안내\n\n환불은 7일 이내 가능합니다.')

    def test_missing_invalid_or_partial_output_is_not_cached(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            asset = root / 'image.png'
            Image.new('RGB', (8, 8)).save(asset)
            store = UnitStore(root)
            with self.assertRaises(ProviderRequired):
                analyze_image(asset, None, store)
            for output in ('not json', '{}', '{"image_text":"","image_description":""}', '{"image_text":[],"image_description":"photo"}', '{"image_text":"text"}'):
                with patch('tokensaver_docs.image_analysis.providers.generate', return_value={'text': output}):
                    with self.assertRaises(ConversionError):
                        analyze_image(asset, {'provider':'openrouter','model':'selected:free'}, store)
            self.assertFalse(list((root / 'units').glob('*/unit.json')))
