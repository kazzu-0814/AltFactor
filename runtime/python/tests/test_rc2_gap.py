import unittest
from unittest.mock import Mock
from types import SimpleNamespace
import numpy as np
from one_worker import recover_gaps


class GapTests(unittest.TestCase):
    def test_boundary_tail(self):
        m = Mock()
        clip = np.zeros(160000)
        clip[:4000] = 0.5
        recover_gaps(m, clip, 0, [], "ja", 0, 10)
        m.transcribe.assert_not_called()

    def test_bounded_insert(self):
        m = Mock()
        m.transcribe.return_value = ([SimpleNamespace(start=-0.1,end=12,text="補正",avg_logprob=-0.3,no_speech_prob=0.01)],None)
        rows = [dict(start=60,end=62,text="前"),dict(start=70,end=72,text="後")]
        recover_gaps(m, np.ones(12*16000),60,rows,"ja",60,72)
        self.assertEqual(rows[1],dict(start=62,end=70,text="補正"))
        self.assertEqual(len(rows),3)

    def test_reject_uncertain(self):
        m = Mock()
        m.transcribe.return_value = ([SimpleNamespace(start=0,end=12,text="誤り",avg_logprob=-1.8,no_speech_prob=0.8)],None)
        rows = []
        recover_gaps(m,np.ones(60*16000),0,rows,"auto",0,60)
        self.assertEqual(rows,[])
        self.assertEqual(m.transcribe.call_count,4)
