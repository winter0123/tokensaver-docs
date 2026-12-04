import json
import tempfile
import unittest
from pathlib import Path
from tokensaver_docs.context import document_context, serialize_context

class ContextTests(unittest.TestCase):
    def test_broad_summary_returns_cited_evidence_across_sections_within_budget(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / 'policy.md'
            source.write_text(
                '# Overview\nThis policy covers ordinary and custom orders.\n\n'
                '# Deadlines\nCustomers have seven days after delivery.\nCustom orders are excluded.\n\n'
                '# Exceptions\nCustom orders are excluded.\n\n'
                '# Shipping\nReturn shipping costs 4 USD.\n', encoding='utf-8')
            result = document_context(source, '문서 전체를 요약해줘', root / 'out', max_tokens=500)
            excerpts = result['excerpts']
            self.assertEqual(result['status'], 'ready')
            self.assertEqual(len(excerpts), 4)
            self.assertEqual([item['start_line'] for item in excerpts], [1, 4, 8, 11])
            self.assertIn('seven days', str(excerpts))
            self.assertIn('Custom orders are excluded.', excerpts[1]['text'])
            self.assertIn('Custom orders are excluded', str(excerpts))
            self.assertFalse(result['truncated'])
            from unittest.mock import patch
            with patch('tokensaver_docs.reader.select_evidence', side_effect=AssertionError('broad summaries stay local and unfiltered')):
                document_context(source, '문서 전체를 요약해줘', root / 'out', reader_runtime='opencode', reader_model='provider/model')

    def test_broad_summary_marks_omitted_sections_instead_of_calling_them_complete(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / 'long.md'
            source.write_text(''.join(f'# Section {i}\nEvidence {i}.\n\n' for i in range(40)), encoding='utf-8')
            result = document_context(source, 'Summarize the whole document', root / 'out', max_tokens=200)
            self.assertTrue(result['excerpts'])
            self.assertTrue(result['truncated'])
            self.assertIsNotNone(result['next'])
            self.assertTrue(all(item['file'] == 'long.md' for item in result['excerpts']))
            self.assertEqual(result['next']['file'], 'long.md')
            self.assertLessEqual(len(__import__('tiktoken').get_encoding('cl100k_base').encode(serialize_context(result))), 200)

    def test_focused_clause_summary_stays_on_matching_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / 'policy.md'
            source.write_text('# Refunds\nRefunds are allowed within seven days.\n\n'
                              '# Shipping\nReturn shipping costs 4 USD.\n', encoding='utf-8')
            result = document_context(source, 'Summarize only the refund clause', root / 'out')
            self.assertEqual(result['status'], 'ready')
            self.assertIn('seven days', str(result['excerpts']))
            self.assertNotIn('shipping costs', str(result['excerpts']))
            self.assertFalse(result['truncated'])

    def test_common_question_words_do_not_rank_repeated_admin_notes_over_clause(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / 'policy.md'
            notes = ''.join(
                f'## Administrative Note {i:03}\n'
                f'- Internal process reference {i:03}: review the routine handling notes.\n'
                '- Standard requests follow the normal sequence and retain their status.\n'
                '- The assigned operations team records completion in its log.\n'
                for i in range(1, 166)
            )
            source.write_text(
                '# Customer Policy\n\n' + notes +
                '## Refunds\n- Standard returns: submit a request within 14 calendar days after delivery.\n',
                encoding='utf-8',
            )
            result = document_context(
                source,
                'Using policy.md, what is the standard refund deadline? Cite the source as policy.md [L<n>].',
                root / 'out', max_tokens=500,
            )
            self.assertIn('14 calendar days', result['excerpts'][0]['text'])

    def test_broad_summary_respects_tiny_character_budgets(self):
        from tokensaver_docs.context import context_records
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / ('long-' + 'x' * 170 + '.md')
            source.write_text('# Title\nhello\nexception\n', encoding='utf-8')
            record = [{'file':str(source),'output':str(source),'status':'완료'}]
            result = context_records(record, '전체 요약', max_chars=100)
            self.assertLessEqual(len(json.dumps(result, ensure_ascii=False)), 100)
            self.assertEqual(result['status'], 'budget_exceeded')
            with self.assertRaisesRegex(ValueError, '출력 예산'):
                context_records(record, '전체 요약', max_chars=1)

    def test_no_match_search_hint_respects_small_response_budget(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / 'policy.md'
            source.write_text('# Refund policy', encoding='utf-8')
            normal = document_context(source, '환불', root / 'out')
            small = document_context(source, '환불', root / 'out', max_chars=125)
            self.assertEqual(normal['status'], 'no_match')
            self.assertIn('document language', normal['hint'])
            self.assertEqual(small['status'], 'no_match')
            self.assertLessEqual(len(json.dumps(small, ensure_ascii=False)), 125)

    def test_oversized_high_ranked_match_leaves_room_for_later_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / 'policy.md'
            source.write_text('# Policy\nRefund deadline ' + 'details ' * 200 +
                              '\n# Exceptions\nRefund exclusions apply to custom orders.\n', encoding='utf-8')
            result = document_context(source, 'refund deadline', root / 'out', max_chars=550)
            self.assertEqual(result['status'], 'ready')
            self.assertIn('custom orders', result['excerpts'][0]['text'])
            self.assertTrue(result['truncated'])
            self.assertEqual(result['next'], {'file': str(source), 'start_line': 1})
            self.assertLessEqual(len(json.dumps(result, ensure_ascii=False)), 550)

    def test_edited_output_is_not_silently_replaced_for_search(self):
        from unittest.mock import patch
        from tokensaver_docs.preparation import prepare_documents
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); source = root/'page.html'; source.write_text('<p>Refund in 7 days.</p>')
            with patch.dict('os.environ', {'TOKENSAVER_DOCS_CACHE_DIR':str(root/'cache')}):
                prepared = prepare_documents(source, root/'out', transcribe_images=False)
                result_file = Path(prepared['files'][0]['output'])
                result_file.write_text('User edited refund policy: refund in 30 days.')
                with patch('tokensaver_docs.context.load_profiles', return_value={'image': {'provider':'codex', 'model':'x'}}), patch('tokensaver_docs.providers.generate', side_effect=AssertionError('edited document must not be regenerated')):
                    for configured in (False, True):
                        result = document_context(source, 'refund', root/'out', use_configured_providers=configured)
                        self.assertEqual(result['status'], 'partial')
                        self.assertEqual(result['excerpts'], [])
                        self.assertIn('편집', str(result['pending']))
                self.assertEqual(result_file.read_text(), 'User edited refund policy: refund in 30 days.')

    def test_edited_output_is_not_treated_as_current_after_source_change(self):
        from unittest.mock import patch
        from tokensaver_docs.preparation import prepare_documents
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); source = root/'page.html'; source.write_text('<p>Refund in 7 days.</p>')
            with patch.dict('os.environ', {'TOKENSAVER_DOCS_CACHE_DIR':str(root/'cache')}):
                prepared = prepare_documents(source, root/'out', transcribe_images=False)
                result_file = Path(prepared['files'][0]['output'])
                result_file.write_text('User edited refund policy: 30 days.')
                source.write_text('<p>New refund policy: 90 days.</p>')
                result = document_context(source, 'refund', root/'out')
                self.assertEqual(result['status'], 'partial')
                self.assertEqual(result['excerpts'], [])
                self.assertIn('편집', str(result['pending']))

    def test_unprocessed_image_is_reported_as_pending(self):
        from PIL import Image
        from unittest.mock import patch
        from tokensaver_docs.preparation import prepare_documents
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            Image.new('RGB', (8, 8), 'red').save(root/'image.png')
            source = root/'page.html'; source.write_text('<p>Intro</p><img src="image.png">')
            with patch.dict('os.environ', {'TOKENSAVER_DOCS_CACHE_DIR': str(root/'cache')}):
                prepare_documents(source, root/'out', transcribe_images=False)
                result = document_context(source, 'triangle', root/'out')
            self.assertEqual(result['status'], 'partial')
            self.assertEqual(Path(result['pending'][0]['source']).resolve(), source.resolve())

    def test_directory_uses_each_documents_image_choice_offline(self):
        from PIL import Image
        from unittest.mock import patch
        from tokensaver_docs.engine import convert
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); docs = root / 'docs'; docs.mkdir()
            Image.new('RGB', (8, 8), 'red').save(docs / 'image.png')
            first = docs / 'one.html'; first.write_text('<p>First</p><img src="image.png">')
            second = docs / 'two.html'; second.write_text('<p>Second</p><img src="image.png">')
            response = json.dumps({'image_text': 'notice', 'image_description': 'red triangle'})
            with patch.dict('os.environ', {'TOKENSAVER_DOCS_CACHE_DIR': str(root / 'cache')}), patch('tokensaver_docs.providers.generate', return_value={'text': response}) as generate:
                convert(first, root/'out', profiles={'image': {'provider':'codex', 'model':'x'}}, cache_dir=root/'cache', transcribe_images=True)
                convert(second, root/'out', cache_dir=root/'cache', transcribe_images=False)
                result = document_context(docs, 'triangle', root/'out')
            self.assertEqual(generate.call_count, 1)
            self.assertIn('red triangle', str(result['excerpts']))
            self.assertNotIn('two.html', str(result['excerpts']))

    def test_search_reuses_selected_image_description_without_new_requests(self):
        from PIL import Image
        from unittest.mock import patch
        from tokensaver_docs.preparation import prepare_documents
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); docs = root / 'docs'; docs.mkdir()
            Image.new('RGB', (8, 8), 'red').save(docs/'image.png')
            source = docs/'page.html'; source.write_text('<p>Intro</p><img src="image.png">')
            response = json.dumps({'image_text':'notice', 'image_description':'red triangle'}, ensure_ascii=False)
            with patch.dict('os.environ', {'TOKENSAVER_DOCS_CACHE_DIR':str(root/'cache')}), patch('tokensaver_docs.preparation.load_profiles', return_value={'image':{'provider':'codex','model':'x'}}), patch('tokensaver_docs.providers.generate', return_value={'text':response}) as generate:
                prepared = prepare_documents(source, root/'out', transcribe_images=True)
                result = document_context(source, 'triangle', root/'out')
                self.assertEqual(generate.call_count, 1)
                self.assertIn('red triangle', str(result['excerpts']))
                self.assertEqual(result['excerpts'][0]['file'], prepared['files'][0]['output'])

    def test_changed_linked_image_cannot_reuse_old_description_as_current(self):
        from PIL import Image
        from unittest.mock import patch
        from tokensaver_docs.preparation import prepare_documents
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); image = root/'image.png'; Image.new('RGB',(8,8),'red').save(image)
            source = root/'page.html'; source.write_text('<p>Intro</p><img src="image.png">')
            responses = [
                {'text': json.dumps({'image_text':'notice', 'image_description':'red triangle'})},
                {'text': json.dumps({'image_text':'notice', 'image_description':'blue circle'})},
            ]
            with patch.dict('os.environ', {'TOKENSAVER_DOCS_CACHE_DIR':str(root/'cache')}), patch('tokensaver_docs.preparation.load_profiles', return_value={'image':{'provider':'codex','model':'x'}}), patch('tokensaver_docs.providers.generate', side_effect=responses) as generate:
                prepare_documents(source, root/'out', transcribe_images=True)
                Image.new('RGB',(8,8),'blue').save(image)
                result = document_context(source, 'triangle', root/'out')
                self.assertEqual(generate.call_count, 1)
                self.assertEqual(result['status'], 'partial')
                self.assertNotIn('red triangle', str(result['excerpts']))

                refreshed = prepare_documents(source, root/'out', transcribe_images=True)
                self.assertEqual(generate.call_count, 2)
                refreshed_text = Path(refreshed['files'][0]['output']).read_text(encoding='utf-8')
                self.assertIn('blue circle', refreshed_text)
                self.assertNotIn('red triangle', refreshed_text)

    def test_late_match_and_exception_fit_in_bounded_context(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / 'policy.md'
            source.write_text('# Policy\n' + 'Unrelated information.\n' * 500 +
                              'Refund deadline is seven days.\nException: custom items excluded.\n', encoding='utf-8')
            result = document_context(source, 'Refund', Path(tmp) / 'out', max_chars=600)
            self.assertIn('Refund deadline is seven days.', str(result['excerpts']))
            self.assertIn('Exception: custom items excluded.', str(result['excerpts']))
            self.assertTrue(result['truncated'])
            self.assertEqual(result['next'], {'file': str(source), 'start_line': 1})
            self.assertGreater(result['excerpts'][0]['start_line'], 1)
            self.assertLessEqual(len(json.dumps(result, ensure_ascii=False)), 600)

    def test_late_match_keeps_nearby_preceding_exception(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / 'policy.md'
            source.write_text('# Policy\n' + 'Unrelated information.\n' * 500 +
                              'Exception: custom items excluded.\nRefund deadline is seven days.\n', encoding='utf-8')
            result = document_context(source, 'Refund', Path(tmp) / 'out', max_chars=600)
            self.assertIn('Refund deadline is seven days.', str(result['excerpts']))
            self.assertIn('Exception: custom items excluded.', str(result['excerpts']))

    def test_prefers_match_and_exception_over_filler_at_budget_boundary(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / 'policy.md'
            source.write_text('# Policy\n' + 'Unrelated information.\n' * 8 +
                              'Refund deadline is seven days.\nException: custom items excluded.\n', encoding='utf-8')
            result = document_context(source, 'Refund', Path(tmp) / 'out', max_chars=500)
            self.assertIn('Refund deadline is seven days.', str(result['excerpts']))
            self.assertIn('Exception: custom items excluded.', str(result['excerpts']))

    def test_directory_context_includes_existing_markdown(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / 'documents'
            source.mkdir()
            (source / 'policy.md').write_text('# Refund\nRefunds are allowed within 7 days.', encoding='utf-8')
            output = source / 'output'
            output.mkdir()
            (output / 'old.md').write_text('# Refund\nRefunds never allowed.', encoding='utf-8')
            with patch.dict('os.environ', {'TOKENSAVER_DOCS_CACHE_DIR': str(root / 'cache')}):
                result = document_context(source, 'Refunds', output)
            self.assertEqual(result['status'], 'ready')
            self.assertIn('within 7 days', str(result['excerpts']))
            self.assertNotIn('never allowed', str(result['excerpts']))

    def test_conflicting_output_is_not_used_as_evidence(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            old_output = root / 'old.md'
            old_output.write_text('# Policy\nRefunds allowed for a different customer.', encoding='utf-8')
            conflict = {'file': str(root / 'new.pdf'), 'output': str(old_output), 'status': '충돌'}
            with patch('tokensaver_docs.context.convert', return_value=[conflict]):
                result = document_context(root / 'new.pdf', 'Refunds', root / 'out')
            self.assertEqual(result['status'], 'partial')
            self.assertEqual(result['excerpts'], [])
            self.assertEqual(result['pending'][0]['status'], '충돌')

    def test_multiline_evidence_preserves_exception_and_budget(self):
        with tempfile.TemporaryDirectory() as tmp:
            source=Path(tmp)/'policy.md'
            source.write_text('# Refund\nRefund requests\nwithin 7 days.\nException: custom items excluded.\n\n# Other\nSomething else.\n',encoding='utf-8')
            result=document_context(source,'Refund days',Path(tmp)/'out',max_tokens=300)
            self.assertIn('custom items',str(result['excerpts']))
            self.assertIn('7 days',str(result['excerpts']))
            import tiktoken
            self.assertLessEqual(len(tiktoken.get_encoding('cl100k_base').encode(json.dumps(result,ensure_ascii=False))),300)

    def test_tiny_budget_is_explicit(self):
        with tempfile.TemporaryDirectory() as tmp:
            source=Path(tmp)/'a.md';source.write_text('text')
            with self.assertRaises(ValueError):document_context(source,'text',Path(tmp)/'out',max_tokens=1)

    def test_word_rule_and_next_paragraph_exception(self):
        from docx import Document
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);source=root/'policy.docx'
            doc=Document();doc.add_paragraph('Refunds are allowed within 7 days.');doc.add_paragraph('Exception: custom items excluded.');doc.save(source)
            with patch.dict('os.environ',{'TOKENSAVER_DOCS_CACHE_DIR':str(root/'cache')}):
                result=document_context(source,'Refunds',root/'out',max_tokens=500)
            self.assertIn('custom items',str(result['excerpts']))

    def test_omitted_pending_metadata_remains_marked_truncated(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as tmp:
            with patch('tokensaver_docs.context.convert',return_value=[{'file':'x'*5000,'status':'차단'}]):
                result=document_context(Path(tmp)/'input.pdf','refund',Path(tmp)/'out',max_tokens=100)
            self.assertEqual(result['status'],'partial')
            self.assertTrue(result['truncated'])
