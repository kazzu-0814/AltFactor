from unittest import TestCase
from unittest.mock import patch
from pathlib import Path
from att_engine import compute as engine

class AdaptiveTests(TestCase):
    def setUp(self):
        engine._choices.clear()
        self.addCleanup(engine._choices.clear)

    def choose(self,*args):
        return engine.select(Path(__file__).parent,*args,report=lambda _:None)

    def test_cpu_is_lazy(self):
        with patch.object(engine,"probe",side_effect=AssertionError):
            self.assertEqual(self.choose("cpu"),("cpu","int8",0))

    def test_missing_model(self):
        with patch.object(engine,"probe",side_effect=AssertionError):
            self.assertEqual(engine.select(Path("not-installed"))[0],"cpu")

    def test_low_memory_penalty(self):
        self.assertGreater(engine.score(dict(times=[.4],free_after=10)),engine.score(dict(times=[.6],free_after=None)))

    def test_trials(self):
        with patch.object(Path,"is_file",return_value=True),patch.object(Path,"stat",return_value=type("Stat",(),{"st_mtime_ns":1})),patch.object(engine,"prepare"),patch.object(engine,"probe") as probe:
            probe.side_effect=[dict(cuda=[dict(index=0,name="test")]),dict(error="DLL"),dict(device="cuda",index=0,precision="int8_float16",times=[1],free_after=None),dict(device="cpu",index=0,precision="int8",times=[.5],free_after=None)]
            self.assertEqual(self.choose("auto")[0],"cpu")
            self.assertEqual(self.choose("auto")[0],"cpu")
            self.assertEqual(probe.call_count,4)

    def test_invalid_index(self):
        with patch.object(Path,"is_file",return_value=True),patch.object(Path,"stat",return_value=type("Stat",(),{"st_mtime_ns":1})),patch.object(engine,"probe",return_value={"cuda":[{"index":0}]}):
            self.assertEqual(self.choose("cuda",1)[0],"cpu")
