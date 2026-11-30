import unittest
import urllib.error
from unittest.mock import call, patch

from scripts.build_standalone import download_with_retries


class StandaloneBuildDownloadTests(unittest.TestCase):
    def test_transient_network_error_retries_and_returns_bytes(self):
        class Response:
            def __enter__(self):
                return self

            def __exit__(self, *_):
                return False

            def read(self):
                return b"tokenizer vocabulary"

        with patch(
            "scripts.build_standalone.urllib.request.urlopen",
            side_effect=[urllib.error.URLError("temporary DNS failure"), Response()],
        ) as urlopen, patch("scripts.build_standalone.time.sleep") as sleep:
            result = download_with_retries("https://example.invalid/vocabulary")

        self.assertEqual(result, b"tokenizer vocabulary")
        self.assertEqual(urlopen.call_count, 2)
        sleep.assert_called_once_with(1)

    def test_http_error_is_not_retried(self):
        error = urllib.error.HTTPError(
            "https://example.invalid/vocabulary", 404, "not found", {}, None
        )
        with patch(
            "scripts.build_standalone.urllib.request.urlopen", side_effect=error
        ) as urlopen, patch("scripts.build_standalone.time.sleep") as sleep:
            with self.assertRaises(urllib.error.HTTPError):
                download_with_retries("https://example.invalid/vocabulary")

        urlopen.assert_called_once()
        sleep.assert_not_called()

    def test_retries_stop_after_five_attempts(self):
        error = urllib.error.URLError("DNS unavailable")
        with patch(
            "scripts.build_standalone.urllib.request.urlopen", side_effect=error
        ) as urlopen, patch("scripts.build_standalone.time.sleep") as sleep:
            with self.assertRaises(urllib.error.URLError):
                download_with_retries("https://example.invalid/vocabulary")

        self.assertEqual(urlopen.call_count, 5)
        self.assertEqual(sleep.call_args_list, [call(1), call(2), call(4), call(8)])


if __name__ == "__main__":
    unittest.main()
