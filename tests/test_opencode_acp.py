import base64
import json
import queue
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image

from tokensaver_docs import providers


class _Stdout:
    def __init__(self):
        self.items = queue.Queue()

    def __iter__(self):
        while True:
            item = self.items.get(timeout=5)
            if item is None:
                return
            yield item


class _Stdin:
    def __init__(self, process):
        self.process = process

    def write(self, line):
        request = json.loads(line)
        method = request['method']
        self.process.requests.append(request)
        result = {}
        if method == 'initialize':
            result = {'agentCapabilities': {'promptCapabilities': {'image': True}}}
        elif method == 'session/new':
            result = {'sessionId': 'test-session'}
        elif method == 'session/prompt':
            prompt = request['params']['prompt']
            self.process.prompt = prompt
            self.process.stdout.items.put(json.dumps({
                'jsonrpc': '2.0', 'method': 'session/update',
                'params': {'sessionId': 'test-session', 'update': {
                    'sessionUpdate': 'agent_message_chunk',
                    'content': {'type': 'text', 'text': '{"image_text":"영수증","image_description":"영수증 사진"}'}
                }}
            }) + '\n')
            result = {'stopReason': 'end_turn'}
        self.process.stdout.items.put(json.dumps({
            'jsonrpc': '2.0', 'id': request['id'], 'result': result
        }) + '\n')

    def flush(self):
        pass

    def close(self):
        pass


class _Process:
    def __init__(self):
        self.stdout = _Stdout()
        self.stdin = _Stdin(self)
        self.returncode = None
        self.prompt = None
        self.requests = []

    def poll(self):
        return self.returncode

    def terminate(self):
        self.returncode = 0
        self.stdout.items.put(None)

    def wait(self, timeout=None):
        self.returncode = 0
        return 0

    def kill(self):
        self.returncode = -9
        self.stdout.items.put(None)


class OpenCodeACPImageTests(unittest.TestCase):
    def test_sends_image_as_acp_image_block_and_sets_exact_model(self):
        with tempfile.TemporaryDirectory() as temp:
            project = Path(temp) / 'project'
            attachments = Path(temp) / 'attachments'
            project.mkdir()
            attachments.mkdir()
            image = attachments / 'receipt.jpg'
            Image.new('RGB', (32, 24), 'white').save(image, 'JPEG')
            process = _Process()
            with patch.object(providers.shutil, 'which', return_value='/usr/bin/opencode'), \
                 patch.object(providers.subprocess, 'Popen', return_value=process) as spawn:
                result = providers._generate_opencode(
                    image, 'openrouter/example/vision', project_dir=project
                )

            self.assertEqual(spawn.call_args.kwargs['cwd'], str(project.resolve()))
            self.assertFalse((project / '.opencode').exists(),
                             'temporary agent configuration must be removed')
            self.assertIn('"image_text":"영수증"', result['text'])
            self.assertEqual(process.prompt[-1]['type'], 'text')
            image_blocks = [part for part in process.prompt if part.get('type') == 'image']
            self.assertEqual(len(image_blocks), 1)
            self.assertEqual(image_blocks[0]['mimeType'], 'image/png')
            decoded = base64.b64decode(image_blocks[0]['data'])
            self.assertTrue(decoded.startswith(b'\x89PNG\r\n\x1a\n'))
            model_requests = [request for request in process.requests
                              if request['method'] == 'session/set_config_option']
            self.assertEqual(model_requests[0]['params']['value'], 'openrouter/example/vision')
            self.assertEqual([request['method'] for request in process.requests], [
                'initialize', 'session/new', 'session/set_config_option',
                'session/set_mode', 'session/prompt', 'session/delete'
            ])

    def test_large_image_adds_bounded_detail_tiles(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / 'large.png'
            Image.new('RGB', (3000, 1800), 'white').save(source)
            with tempfile.TemporaryDirectory() as work:
                views = providers._opencode_image_views(source, Path(work))
            self.assertEqual(len(views), 1 + 4)
            self.assertTrue(all(view.suffix == '.png' for view in views))


if __name__ == '__main__':
    unittest.main()
