import tempfile
import unittest
import zipfile
from pathlib import Path

from worldzip import check, create


class TestBackup(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.out = self.root / "save.zip"
        self.w = self.root / "world"
        self.w.mkdir()
        (self.w / "level.dat").write_bytes(b"fixture")

    def test_restore(self):
        other = self.root / "world_nether"
        other.mkdir()
        (other / "level.dat").write_bytes(b"nether")
        (self.w / "session.lock").touch()
        (self.w / "region").mkdir()
        (self.w / "region/r.0.0.mca").write_bytes(b"region")
        self.assertEqual(create(self.out, [self.w, other]), ["world", "world_nether"])
        dest = self.root / "restore"
        with zipfile.ZipFile(self.out) as z:
            z.extractall(dest)
        self.assertEqual((dest / "world/region/r.0.0.mca").read_bytes(), b"region")
        self.assertFalse((dest / "world/session.lock").exists())

    def test_no_overwrite(self):
        self.out.write_bytes(b"old")
        with self.assertRaises(FileExistsError):
            create(self.out, [self.w])
        self.assertEqual(self.out.read_bytes(), b"old")

    def test_bad_crc(self):
        with zipfile.ZipFile(self.out, "w") as z:
            z.writestr("world/level.dat", b"fixture")
        self.out.write_bytes(self.out.read_bytes().replace(b"fixture", b"changed"))
        with self.assertRaises(ValueError):
            check(self.out)

    def test_nested(self):
        with self.assertRaises(ValueError):
            create(self.w / "x.zip", [self.w])

    def test_invalid(self):
        for name in ["world/empty", "world/../level.dat"]:
            with zipfile.ZipFile(self.out, "w") as z:
                z.writestr(name, b"x")
            with self.assertRaises(ValueError):
                check(self.out)
