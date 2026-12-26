"""Run from a host checkout with local CD 2 resources and a built viewer."""
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile
import unittest

from prepare import lab, prepare

ROOT = Path(__file__).resolve().parents[1]


class ArchiveTests(unittest.TestCase):
    def test_lab(self):
        blob = (struct.pack("<4sIIIIIII", b"LABN", 65536, 1, 2, 0, 34, 3, 0)
                + b"x\0abc")
        self.assertEqual(bytes(lab(blob)["X"]), b"abc")
        for bad in (blob[:-1], blob.replace(b"x\0", b"xy"),
                    blob[:20] + bytes(4) + blob[24:]):
            with self.assertRaises(ValueError):
                lab(bad)

    def test_wrong_disc(self):
        empty = struct.pack("<4sIII", b"LABN", 65536, 0, 0)
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError, "CD 2"):
                prepare(lambda name: empty, Path(tmp))


class GalleryTests(unittest.TestCase):
    def check(self, data):
        return subprocess.run([ROOT / "build/host/outlaws-gallery", data, "--check"],
                              capture_output=True, text=True)

    def test_scene(self):
        result = self.check(ROOT / "game-data")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("76 sectors, 426 walls, 274 plane triangles per side", result.stdout)
        self.assertIn("19 textures, 14 placements", result.stdout)
        self.assertIn("1204 triangles", result.stdout)
        self.assertIn("death, respawn and weapon inventory passed", result.stdout)
        self.assertIn("spawn to center range passed", result.stdout)
        self.assertIn("12 plates, 36 actions and bonus gate passed", result.stdout)
        self.assertIn("shooting, reload and reset passed", result.stdout)

    @unittest.skipUnless((ROOT / "game-data/story/OUTLAWS.RCS").exists(), "prepare both discs")
    def test_campaign(self):
        app = ROOT / "build/host/outlaws-gallery"
        data = ROOT / "game-data"
        result = subprocess.run([app, data, "--inspect"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        order = [line.split()[1] for line in result.stdout.splitlines() if line.startswith("Cleared ")]
        self.assertEqual(order, "HIDEOUT TOWN TRAIN CANYON MILL SIMMS MINER CLIFF RANCH".split())
        with tempfile.TemporaryDirectory() as tmp:
            checkpoint = Path(tmp) / "outlaws.progress"
            for saved, expected in (("TOWN", "TOWN"), ("MILL", "MILL"), ("COMPLETE", "HIDEOUT")):
                checkpoint.write_text(saved)
                result = subprocess.run([app, data, "--campaign", "--check"], cwd=tmp,
                                        capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("Cleared " + expected, result.stdout)
                self.assertEqual(checkpoint.read_text(), saved)
            result = subprocess.run([app, data, "--mission", "10"], capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)

    def test_bad_gameplay_data(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp) / "game-data"
            shutil.copytree(ROOT / "game-data", data)
            for name in ("BGY5.NWX", "IJPISTOL.NWX", "GALLERY.INF", "AIR.PHY", "PISTOL.WAV"):
                with self.subTest(name=name):
                    path = data / name
                    original = path.read_bytes()
                    path.write_bytes(original[:18])
                    result = self.check(data)
                    self.assertEqual(result.returncode, 1)
                    self.assertIn("Gallery:", result.stderr)
                    path.write_bytes(original)

    def test_damaged_resources(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp) / "game-data"
            data.mkdir()
            for src in (ROOT / "game-data").iterdir():
                if src.suffix in {".PCX", ".LVB", ".OBB"}:
                    shutil.copyfile(src, data / src.name)
            for name in ("GALLERY.LVB", "GALLERY.OBB", "OLPAL.PCX"):
                path = data / name
                original = path.read_bytes()
                path.write_bytes(original[:-1])
                result = self.check(data)
                self.assertEqual(result.returncode, 1)
                self.assertIn("Truncated", result.stderr)
                path.write_bytes(original)
            (data / "OLPAL.PCX").unlink()
            self.assertIn("Cannot open", self.check(data).stderr)


if __name__ == "__main__":
    unittest.main()
