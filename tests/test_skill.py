import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT))
import install
from astra import profile, signature
from regular import guard


class TestSkill(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)

    def run_script(self, script, *args, success=True):
        result = subprocess.run([sys.executable, ROOT / script, *args], cwd=self.base,
                                capture_output=True)
        self.assertEqual(result.returncode == 0, success, result.stderr)

    def test_demo(self):
        self.run_script("scripts/demo.py")
        script = self.base / "demo/replay.jsx"
        self.assertIn("strokePath", script.read_text("utf8"))
        self.assertEqual(len(json.loads((script.parent/"ink.json").read_text("utf8"))), 5)
        self.run_script("scripts/demo.py", success=False)

    def test_outside_sheet(self):
        self.run_script("scripts/demo.py")
        (self.base/"demo/ink.json").write_text('[["X",[[0,0],[960,540]]]]')
        self.run_script("scripts/build.py", "demo", success=False)

    def test_guard(self):
        data = [["test", [(5, 6), (12, 15)]]]
        guard(data, (0, 0, 20, 20), 1)
        with self.assertRaises(ValueError):
            guard(data, (0, 0, 10, 20), 1)

    def test_name(self):
        self.assertEqual(signature(0, 0, 80, 20), [])
        with self.assertRaises(ValueError):
            profile(self.base, 1, (0, 0, 80, 20))
        self.assertFalse((self.base/"ink.json").exists())

    def test_install(self):
        args = ("both", "--project", self.base, "--use-current")
        self.run_script("install.py", *args)
        for root in (".agents", ".claude"):
            folder = self.base/root/"skills/photoshop-exam-ink"
            self.assertEqual((folder/"SKILL.md").read_bytes(), (ROOT/"SKILL.md").read_bytes())
            self.assertTrue((folder/"scripts/build.py").exists())
        self.run_script("install.py", *args, success=False)

    def test_default_uses_running_python(self):
        self.run_script("install.py", "codex", "--project", self.base)
        path = self.base/".agents/skills/photoshop-exam-ink/python-path.txt"
        self.assertTrue(Path(path.read_text("utf8")).samefile(sys.executable))

    def test_no_pip_when_ready(self):
        with patch.object(install.metadata, "version", return_value="99.0"), patch.object(install.subprocess, "run") as run:
            install.prepare()
            run.assert_not_called()

    def test_only_missing_and_old(self):
        def version(name):
            if name in ("Pillow", "opencv-python-headless"):
                raise install.metadata.PackageNotFoundError(name)
            return "1.1" if name == "numpy" else "99.1"
        with patch.object(install.metadata, "version", side_effect=version), patch.object(install.subprocess, "run") as run:
            with self.assertRaises(SystemExit):
                install.prepare(check_only=True)
            run.assert_not_called()
            install.prepare()
            run.assert_called_once_with([sys.executable, "-m", "pip", "install", "Pillow>=11.2.1", "numpy>=1.26"], check=True)
