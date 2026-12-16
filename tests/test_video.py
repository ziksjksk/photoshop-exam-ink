import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from exam_demo import example
from render import render
from timeline import plan
from verify import video
from prepare import prepare


class ExamVideo(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.source=Path(tmp.name)/"input"
        example(self.source)
        self.path=self.source/"exam.json"
        self.data=json.loads(self.path.read_text("utf8"))

    def reject(self):
        self.path.write_text(json.dumps(self.data))
        with self.assertRaises(ValueError):
            plan(self.source)

    def test_no_answer_before_question(self):
        self.data["shots"].pop(1)
        self.reject()

    def test_bad_crop(self):
        self.data["shots"][0]["box"]=[0,0,10,10]
        self.reject()

    def test_missing_stroke(self):
        self.data["shots"][-1]["end"]-=1
        self.reject()

    def test_complete(self):
        dest=self.source.parent/"out"
        render(self.source,dest,640,360,24,6,.2)
        result=json.loads((dest/"verification.json").read_text("utf8"))
        self.assertEqual(result["pages"],3)
        self.assertEqual(result["fps"],24)
        with self.assertRaises(ValueError):
            video(dest/"exam.mp4",result["frames"]+1)
        imported = self.source.parent/"imported"
        prepare(dest/"paper.pdf", dest/"card.pdf", imported)
        self.assertEqual(len(json.loads((imported/"exam.json").read_text())["pages"]),3)
        with self.assertRaises(FileExistsError):
            render(self.source,dest)
