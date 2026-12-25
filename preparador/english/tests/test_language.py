import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("p4_language", ROOT / "p4_language.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class LanguageTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.sd = self.root / "sd"
        self.dest = self.sd / "3ds" / "Persona4Port"
        self.dest.mkdir(parents=True)
        self.pack = self.root / "pack"
        self.pack.mkdir()
        self.contents = {}
        for name in m.NAMES["en"]:
            data = m.MAGIC[name] + b"english"
            (self.pack / name).write_bytes(data)
            self.contents[name] = data
        self.hashes = patch.dict(m.EN_HASHES, {n: m.digest(self.pack / n) for n in self.contents})
        self.hashes.start()
        self.addCleanup(self.hashes.stop)
        (self.dest / "Persona4Port.3dsx").write_bytes(b"old program")
        (self.dest / "DATA.CVM").write_bytes(b"private data")

    def test_install_restore_preserves_saves_and_cvm(self):
        backup = m.install("en", self.pack, self.sd)
        for n, data in self.contents.items():
            self.assertEqual((self.dest / n).read_bytes(), data)
        self.assertEqual((self.dest / "DATA.CVM").read_bytes(), b"private data")
        self.assertEqual(m.restore(self.sd), backup)
        self.assertEqual((self.dest / "Persona4Port.3dsx").read_bytes(), b"old program")
        self.assertFalse((self.dest / "wiki.bin").exists())
        with self.assertRaises(ValueError):
            m.restore(self.sd, backup)

    def test_bad_pack_changes_nothing(self):
        (self.pack / "wiki.bin").write_bytes(b"WIK3bad")
        with self.assertRaises(ValueError):
            m.install("en", self.pack, self.sd)
        self.assertEqual((self.dest / "Persona4Port.3dsx").read_bytes(), b"old program")

    def test_zip_and_tampered_backup(self):
        z = self.root / "pack.zip"
        with zipfile.ZipFile(z, "w") as f:
            for n in self.contents:
                f.write(self.pack / n, "3ds/Persona4Port/" + n)
        backup = m.install("en", z, self.sd / "3ds")
        (backup / "Persona4Port.3dsx").write_bytes(b"tampered")
        with self.assertRaisesRegex(ValueError, "checksum"):
            m.restore(self.sd)

    def test_rollback_on_write_failure(self):
        real = m.replace_file
        def fail(src, dest):
            if dest.name == "wiki.bin":
                raise OSError("disk full")
            return real(src, dest)
        with patch.object(m, "replace_file", side_effect=fail):
            with self.assertRaises(OSError):
                m.install("en", self.pack, self.sd)
        self.assertEqual((self.dest / "Persona4Port.3dsx").read_bytes(), b"old program")
        self.assertFalse((self.dest / "abajo.bin").exists())

    def test_modified_file_is_protected(self):
        m.install("en", self.pack, self.sd)
        (self.dest / "wiki.bin").write_bytes(b"user edit")
        with self.assertRaisesRegex(ValueError, "changed"):
            m.restore(self.sd)
        m.restore(self.sd, force=True)

    def test_missing_spanish_pack_rejected(self):
        with self.assertRaises(ValueError):
            m.install("es", self.pack, self.sd)


if __name__ == "__main__":
    unittest.main()
