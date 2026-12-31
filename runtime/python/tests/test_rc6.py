import unittest
from att_engine.speech_pipeline import TranscriptPostProcessor

class TimingRoundoff(unittest.TestCase):
    def test_boundary(self):
        rows = [{"start": 164.48, "end": 170.16000000000003, "text": "first"},
                {"start": 170.16, "end": 175.84, "text": "second"},
                {"start": 175.83, "end": 176.0, "text": "third"}]
        result = TranscriptPostProcessor().process(rows, 180, "en")
        self.assertEqual(result[0]["end"], result[1]["start"])
        self.assertEqual(result[2]["start"], 175.83)
        self.assertEqual(rows[1]["start"], 170.16)
