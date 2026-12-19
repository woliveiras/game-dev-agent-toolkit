"""Rehearse release migration without requiring any Git history or remote."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import rehearse_distribution as rehearsal


class Rehearsal(unittest.TestCase):
    def test_preview_mutation_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            game = Path(temp)
            def unexpected_write(*args):
                (game / "unplanned").touch()
            with patch.object(rehearsal, "setup", side_effect=unexpected_write):
                with self.assertRaisesRegex(ValueError, "preview"):
                    rehearsal.preview(game, game, "update")

    def test_recovery_detects_wrong_launcher_permissions(self):
        with tempfile.TemporaryDirectory() as temp:
            game = Path(temp)
            file = game / "game-dev"
            file.write_text("same bytes")
            file.chmod(0o755)
            before = rehearsal.snapshot(game)
            file.chmod(0o644)
            self.assertNotEqual(before, rehearsal.snapshot(game))
