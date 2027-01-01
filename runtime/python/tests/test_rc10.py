from unittest import TestCase
from unittest.mock import patch
from pathlib import Path
import recognize

class Recovery(TestCase):
    @patch("recognize.emit")
    @patch("recognize.FasterWhisperRecognizer")
    def test_oom_redacts_detail_and_recovers(self, factory, emit):
        opts=recognize.RecognitionOptions("tiny","ja","cuda","float16",False,Path("."),False,False)
        factory.return_value.recognize.side_effect=[recognize.AttError("ATT_MODEL_LOAD_FAILED","CUDA out of memory sensitive-marker"),(iter(["ok"]),"ja")]
        rows=[]
        result,_=recognize.collect_segments(opts,Path("x"),1,None,rows)
        self.assertEqual((result.device,rows,factory.call_count),("cpu",["ok"],2))
        self.assertNotIn("sensitive-marker",str(emit.call_args_list))
