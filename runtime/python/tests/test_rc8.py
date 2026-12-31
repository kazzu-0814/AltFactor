from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
import recognize

class FallbackTests(TestCase):
    def options(self, device):
        return recognize.RecognitionOptions("tiny", "ja", device, "float16", False, Path("."), False, False)

    @patch("recognize.emit")
    @patch("recognize.FasterWhisperRecognizer")
    def test_lazy_cuda_failure_discards_partial_rows(self, recognizer, emit):
        def failing():
            yield "partial"
            raise recognize.AttError("TRANSCRIPTION_FAILED", "cublas missing")
        recognizer.return_value.recognize.side_effect = [(failing(), "ja"), (iter(["cpu"]), "ja")]
        rows = []
        options, language = recognize.collect_segments(self.options("cuda"), Path("x"), 1, None, rows)
        self.assertEqual((rows, options.device, options.compute_type, language), (["cpu"], "cpu", "int8", "ja"))
        self.assertEqual(recognizer.call_count, 2)

    @patch("recognize.FasterWhisperRecognizer")
    def test_cpu_failure_is_not_retried(self, recognizer):
        recognizer.return_value.recognize.side_effect = recognize.AttError("TRANSCRIPTION_FAILED", "bad audio")
        with self.assertRaises(recognize.AttError):
            recognize.collect_segments(self.options("cpu"), Path("x"), 1, None, [])
        self.assertEqual(recognizer.call_count, 1)
