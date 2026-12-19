import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class ExportTest(unittest.TestCase):
    def test_subjects_are_safe_filenames_without_changing_the_message(self):
        subjects = [
            ('日本語', '日本語'),
            ('=?UTF-8?Q?Hello=2Fworld?=', 'Helloworld'),
            ('Folded\n subject', 'Folded subject'),
            ('日' * 100, '日' * 80),
            ('Plain', 'Plain'),
        ]
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            mailbox = root / 'all_mail.mbox'
            mailbox.write_bytes(''.join(
                'From sender@example.org Mon Jan  1 00:00:00 2024\n'
                'Subject: {}\n\nBody\n\n'.format(subject)
                for subject, _ in subjects
            ).encode('utf-8'))
            subprocess.run([sys.executable, str(Path(__file__).resolve().with_name('main.py'))],
                           cwd=directory, check=True)
            for i, (subject, name) in enumerate(subjects):
                with self.subTest(index=i):
                    path = root / 'output' / f'{i:04d}_{name}.eml'
                    self.assertTrue(path.is_file())
                    self.assertIn(b'Body', path.read_bytes())
                    if subject.startswith('=?'):
                        self.assertIn(subject.encode(), path.read_bytes())
