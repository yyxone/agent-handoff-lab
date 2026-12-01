from itertools import permutations
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from handoff import PEERS, acknowledge, offer, read, save_new, verify


class HandoffTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.file = Path(folder.name) / "sample.md"
        self.file.write_bytes(b"v1\n")
        self.notice = offer(self.file, "codex", "claude-code")
        self.receipt = acknowledge(self.file, self.notice, "claude-code", "Read v1")

    def test_all_six_peer_directions(self):
        for sender, recipient in permutations(PEERS, 2):
            with self.subTest(sender=sender, recipient=recipient):
                notice = offer(self.file, sender, recipient)
                verify(self.file, notice, acknowledge(self.file, notice, recipient, "Checked bytes."))

    def test_edit_rejects_prior_receipt_and_pending_ack(self):
        self.file.write_bytes(b"v2\n")
        with self.assertRaisesRegex(ValueError, "File changed"):
            verify(self.file, self.notice, self.receipt)
        with self.assertRaisesRegex(ValueError, "File changed"):
            acknowledge(self.file, self.notice, "claude-code", "Checked v2")

    def test_same_bytes_different_notice(self):
        new = offer(self.file, "codex", "claude-code")
        with self.assertRaisesRegex(ValueError, "different notice"):
            verify(self.file, new, self.receipt)

    def test_wrong_actor_and_missing_observation(self):
        for actor, note in [("antigravity", "Checked"), ("codex", "Checked"), ("claude-code", " ")]:
            with self.subTest(actor=actor), self.assertRaises(ValueError):
                acknowledge(self.file, self.notice, actor, note)

    def test_rerouted_notice_and_self_review(self):
        with self.assertRaises(ValueError):
            offer(self.file, "codex", "codex")
        with self.assertRaises(ValueError):
            verify(self.file, {**self.notice, "recipient": "antigravity"}, self.receipt)
        with self.assertRaises(ValueError):
            verify(self.file, self.notice, {**self.receipt, "actor": "codex"})

    def test_existing_output_preserved(self):
        dest = self.file.with_suffix(".json")
        save_new(dest, self.notice)
        with self.assertRaises(FileExistsError):
            save_new(dest, self.receipt)
        self.assertEqual(self.notice, read(dest))


if __name__ == "__main__":
    unittest.main()
