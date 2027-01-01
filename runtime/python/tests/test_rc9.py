import tempfile
import unittest
import wave
from pathlib import Path
from att_engine.speech_pipeline import trim_silent_tails, TranscriptPostProcessor

class TailTests(unittest.TestCase):
    def test_separate_repeated_utterances_survive(self):
        rows = [dict(text="はい", start=t, end=t+1) for t in (0, 9)]
        self.assertEqual(len(TranscriptPostProcessor().process(rows, 10, "ja")), 2)

    def test_tail_only(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/"test.wav"
            with wave.open(str(path), "wb") as wav:
                wav.setparams((1,2,16000,0,"NONE","NONE"))
                wav.writeframes(b"\1\0"*16000 + bytes(16000*2*19) + b"\1\0")
            rows = [dict(start=0,end=12),dict(start=0,end=20.0000625),
                    dict(start=0,end=7),dict(start=2,end=16)]
            trim_silent_tails(path, rows, Path(d)/"cancel")
            self.assertEqual([x["end"] for x in rows], [1.2,20.0000625,7,16])

            adjacent = [dict(start=0,end=20.0000625),dict(start=20.0000625,end=21)]
            trim_silent_tails(path, adjacent, None)
            self.assertEqual(adjacent[0]["end"], 1.2)
