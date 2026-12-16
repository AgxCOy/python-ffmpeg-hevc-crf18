import tempfile
import unittest
from pathlib import Path

from cmps_hevc_crf18 import resolve_output


class ResolveOutputTests(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tempdir.cleanup)
        self.root = Path(self.tempdir.name)

    def files(self, source_size, output_size, separate_output=False):
        source = self.root / 'src.mp4'
        output = (
            self.root / 'out' / 'src.hevc.mp4'
            if separate_output else self.root / 'src.hevc.mp4'
        )
        output.parent.mkdir(parents=True, exist_ok=True)
        source.write_bytes(b's' * source_size)
        output.write_bytes(b'o' * output_size)
        return source, output

    def test_keeps_smaller_encoded_output_and_removes_source(self):
        source, output = self.files(12, 10, separate_output=True)

        resolve_output(source, output)

        self.assertFalse(source.exists())
        self.assertEqual((self.root / 'out' / 'src.mp4').read_bytes(), b'o' * 10)

    def test_keeps_source_when_encoded_output_is_equal_or_larger(self):
        for output_size in (12, 14):
            with self.subTest(output_size=output_size):
                source, output = self.files(12, output_size)

                resolve_output(source, output)

                self.assertEqual(source.read_bytes(), b's' * 12)
                self.assertFalse(output.exists())

    def test_keep_both_renames_source_on_path_conflict(self):
        source, output = self.files(12, 10)

        resolve_output(source, output, keep_both=True)

        self.assertEqual(
            (self.root / 'src.bak.mp4').read_bytes(), b's' * 12)
        self.assertEqual(source.read_bytes(), b'o' * 10)

    def test_rm_original_keeps_existing_force_replace_behavior(self):
        source, output = self.files(12, 14, separate_output=True)

        resolve_output(source, output, rm_original=True)

        self.assertFalse(source.exists())
        self.assertEqual((self.root / 'out' / 'src.mp4').read_bytes(), b'o' * 14)


if __name__ == '__main__':
    unittest.main()
