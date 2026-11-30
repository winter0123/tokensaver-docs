import json
import subprocess
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from tokensaver_docs.cli import token_encoder
from tokensaver_docs.reader import select_evidence


def sample_result():
    return {
        'status': 'ready',
        'sources': ['policy.md'],
        'excerpts': [
            {'file': 'policy.md', 'start_line': 1, 'end_line': 2, 'status': '완료',
             'text': 'Refund requests are allowed within seven days.'},
            {'file': 'policy.md', 'start_line': 10, 'end_line': 11, 'status': '완료',
             'text': 'Exception: custom orders are excluded.'},
        ],
        'truncated': False,
        'next': None,
    }


class ReaderMeasurementTests(unittest.TestCase):
    def test_claude_reader_reports_explicit_request_and_reply_token_estimates(self):
        response = json.dumps({'result': '[0]'})
        with patch('tokensaver_docs.reader.reader_settings', return_value={
            'runtime': 'claude', 'model': 'sonnet-test',
        }), patch('tokensaver_docs.reader.subprocess.run', return_value=SimpleNamespace(stdout=response)) as run:
            result = select_evidence(sample_result(), 'What is the refund deadline?')

        self.assertEqual(run.call_count, 1)
        sent = run.call_args.kwargs['input']
        measurement = result['reader_payload_measurement']
        encoder = token_encoder('cl100k_base')
        expected_input = len(encoder.encode(sent, disallowed_special=()))
        expected_output = len(encoder.encode('[0]', disallowed_special=()))

        self.assertEqual(measurement['runtime'], 'claude')
        self.assertEqual(measurement['model'], 'sonnet-test')
        self.assertEqual(measurement['input_payload_tokens_estimate'], expected_input)
        self.assertEqual(measurement['output_payload_tokens_estimate'], expected_output)
        self.assertEqual(measurement['total_payload_tokens_estimate'], expected_input + expected_output)
        self.assertEqual(measurement['input_payload_characters'], len(sent))
        self.assertEqual(measurement['output_payload_characters'], len('[0]'))
        self.assertIn('excludes hidden host instructions', measurement['scope'])
        self.assertNotIn('Refund requests are allowed', json.dumps(measurement))

    def test_opencode_reader_counts_attached_prompt_agent_instructions_and_cli_request(self):
        captured = {}

        def fake_run(args, **kwargs):
            evidence_path = Path(args[args.index('--file') + 1])
            agent_path = Path(kwargs['cwd']) / '.opencode' / 'agents' / 'tokensaver-reader.md'
            captured['evidence'] = evidence_path.read_text(encoding='utf-8')
            captured['agent'] = agent_path.read_text(encoding='utf-8')
            captured['cli_request'] = args[-1]
            captured['stdin'] = kwargs['input']
            return SimpleNamespace(stdout=json.dumps({
                'type': 'text',
                'part': {'text': '[1]'},
            }))

        with patch('tokensaver_docs.reader.reader_settings', return_value={
            'runtime': 'opencode', 'model': 'openai/gpt-test',
        }), patch('tokensaver_docs.reader.subprocess.run', side_effect=fake_run) as run:
            result = select_evidence(sample_result(), 'What is the exception?')

        self.assertEqual(run.call_count, 1)
        self.assertEqual(result['excerpts'][0]['text'], 'Exception: custom orders are excluded.')
        self.assertEqual(captured['stdin'], '')
        self.assertEqual(captured['cli_request'], 'Select evidence using the attached request.')
        expected_request = (
            captured['evidence'] + '\n' + captured['agent'] +
            '\n' + captured['cli_request']
        )
        measurement = result['reader_payload_measurement']
        encoder = token_encoder('cl100k_base')
        self.assertEqual(
            measurement['input_payload_tokens_estimate'],
            len(encoder.encode(expected_request, disallowed_special=())),
        )
        self.assertEqual(
            measurement['output_payload_tokens_estimate'],
            len(encoder.encode('[1]', disallowed_special=())),
        )
        self.assertEqual(measurement['runtime'], 'opencode')
        self.assertEqual(measurement['model'], 'openai/gpt-test')
        self.assertNotIn('Refund requests are allowed', json.dumps(measurement))

    def test_reader_is_skipped_when_only_one_excerpt_is_available(self):
        result = sample_result()
        result['excerpts'] = result['excerpts'][:1]
        with patch('tokensaver_docs.reader.reader_settings', side_effect=AssertionError('reader must not be selected')), patch(
            'tokensaver_docs.reader.subprocess.run',
            side_effect=AssertionError('reader process must not be started'),
        ):
            returned = select_evidence(result, 'What is the refund deadline?')
        self.assertIs(returned, result)
        self.assertNotIn('reader_payload_measurement', returned)

    def test_local_default_does_not_call_reader_or_add_usage_measurement(self):
        original = sample_result()
        with patch('tokensaver_docs.reader.reader_settings', return_value={
            'runtime': 'local', 'model': None,
        }), patch('tokensaver_docs.reader.subprocess.run', side_effect=AssertionError('local reader must not spawn a host model')):
            result = select_evidence(original, 'What is the refund deadline?')
        self.assertIs(result, original)
        self.assertNotIn('reader_payload_measurement', result)


if __name__ == '__main__':
    unittest.main()
