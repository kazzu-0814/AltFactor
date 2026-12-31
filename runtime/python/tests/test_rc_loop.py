import unittest
from types import SimpleNamespace
from unittest.mock import Mock

from one_worker import repeated_decode, retry_loops


class LoopTests(unittest.TestCase):
    def test_normal(self):
        model = Mock()
        rows = [dict(start=1, end=2, text="はい はい はい")]
        retry_loops(model, range(48000), 0, rows, "ja")
        model.transcribe.assert_not_called()

    def test_excerpt(self):
        model = Mock()
        model.transcribe.return_value = ([SimpleNamespace(text="青い空")], None)
        rows = [dict(start=61, end=63, text="場所 " * 30)]
        retry_loops(model, range(100000), 60, rows, "ja")
        model.transcribe.assert_called_once()
        self.assertEqual(model.transcribe.call_args.args[0], range(16000, 48000))
        self.assertEqual(rows, [dict(start=61, end=63, text="青い空")])

    def test_unsuccessful_retry_keeps_original(self):
        for result in ["", "  ", "蜜" * 60]:
            model = Mock()
            model.transcribe.return_value = ([SimpleNamespace(text=result)], None)
            original = "蜂蜜の" * 30
            rows = [dict(start=1, end=3, text=original)]
            retry_loops(model, range(48000), 0, rows, "auto")
            self.assertEqual(rows[0]["text"], original)
            self.assertIsNone(model.transcribe.call_args.kwargs["language"])

    def test_long_sentence(self):
        self.assertFalse(repeated_decode("今日は青い空が広がっています。公園で動画を撮影します。" * 8))

    def test_full_whisper_window(self):
        model = Mock()
        model.transcribe.return_value = ([SimpleNamespace(text="再認識")], None)
        rows = [dict(start=0, end=30, text="東京" * 40)]
        retry_loops(model, range(480000), 0, rows, "ja")
        self.assertEqual(rows[0]["text"], "再認識")
