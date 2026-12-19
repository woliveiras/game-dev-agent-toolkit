"""Release identity and damage controls in a disposable local repository."""
import subprocess
import tempfile
import unittest
from pathlib import Path

from scripts import distribution as release


class Distribution(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.repo = self.root / "source"
        self.repo.mkdir()
        self.git("init", "-q")
        (self.repo / "VERSION").write_text("1.2.3\n")
        (self.repo / "CHANGELOG.md").write_text("# Changes\n\n## 1.2.3\n\n- Test.\n")
        for path in release.LAUNCHERS:
            launcher = self.repo / path
            launcher.parent.mkdir(exist_ok=True)
            launcher.write_text("#!/bin/sh\necho 1.2.3\n")
            launcher.chmod(0o755)
        self.commit()
        self.sha = self.git("rev-parse", "HEAD")
        self.git("tag", "-a", "v1.2.3", "-m", "fixture")

    def git(self, *args):
        return subprocess.check_output(["git", "-c", "user.name=Fixture", "-c", "user.email=test@example.invalid",
                                        "-c", "commit.gpgSign=false", "-c", "tag.gpgSign=false", *args],
                                       cwd=self.repo, text=True).strip()

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-qm", "test")

    def test_extract_committed_files_and_reject_damage(self):
        (self.repo / "VERSION").write_text("uncommitted")
        archive = release.package(self.repo, "v1.2.3", self.sha, self.root)
        game = release.extract(archive, self.root / "first", self.sha)
        self.assertEqual((game / "VERSION").read_text(), "1.2.3\n")
        self.assertTrue((game / "bin/setup-game").stat().st_mode & 0o100)
        with self.assertRaisesRegex(ValueError, "source commit"):
            release.extract(archive, self.root / "wrong", "0" * 40)
        archive.write_bytes(archive.read_bytes()[:-1])
        with self.assertRaisesRegex(ValueError, "checksum"):
            release.extract(archive, self.root / "bad", self.sha)
        self.assertFalse((self.root / "bad").exists())

    def test_reject_wrong_tag_lightweight_and_wrong_commit(self):
        self.git("tag", "-a", "v1.2.4", "-m", "wrong")
        with self.assertRaisesRegex(ValueError, "VERSION"):
            release.package(self.repo, "v1.2.4", self.sha, self.root)
        with self.assertRaisesRegex(ValueError, "commit"):
            release.package(self.repo, "v1.2.3", "0" * 40, self.root)
        self.git("tag", "-f", "v1.2.3")
        with self.assertRaisesRegex(ValueError, "annotated"):
            release.package(self.repo, "v1.2.3", self.sha, self.root)

    def test_reject_stale_changelog_and_lost_mode(self):
        change = self.repo / "CHANGELOG.md"
        change.write_text("## 2.0.0\n## 1.2.3\n")
        self.commit()
        self.git("tag", "-fa", "v1.2.3", "-m", "wrong")
        with self.assertRaisesRegex(ValueError, "changelog"):
            release.package(self.repo, "v1.2.3", self.git("rev-parse", "HEAD"), self.root)
        change.write_text("## 1.2.3\n")
        (self.repo / "template/game-dev").chmod(0o644)
        self.commit()
        self.git("tag", "-fa", "v1.2.3", "-m", "wrong")
        with self.assertRaisesRegex(ValueError, "executable"):
            release.package(self.repo, "v1.2.3", self.git("rev-parse", "HEAD"), self.root)
