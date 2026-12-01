"""Run three peer handoffs and a stale-receipt check in a temporary directory."""
from pathlib import Path
from tempfile import TemporaryDirectory

from handoff import acknowledge, offer, verify


def main():
    with TemporaryDirectory() as directory:
        note = Path(directory) / "notes.md"
        note.write_text("# Experiment\nResult: four samples.\n", encoding="utf-8")
        first = offer(note, "codex", "claude-code")
        receipt = acknowledge(note, first, "claude-code", "Counted four samples.")
        verify(note, first, receipt)
        print("1. codex -> claude-code: receipt matches revision 1")
        note.write_text("# Experiment\nResult: five samples.\n", encoding="utf-8")
        try:
            verify(note, first, receipt)
        except ValueError as exc:
            print(f"2. Revision 1 receipt rejected: {exc}")
        else:
            raise AssertionError("Stale receipt was accepted")
        for sender, recipient in [("claude-code", "antigravity"), ("antigravity", "codex")]:
            notice = offer(note, sender, recipient)
            reply = acknowledge(note, notice, recipient, "Checked the revised count of five.")
            verify(note, notice, reply)
            print(f"   {sender} -> {recipient}: receipt matches revision 2")


if __name__ == "__main__":
    main()
