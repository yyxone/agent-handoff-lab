"""Version-bound peer review receipts for local files. Python 3.11+, standard library."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys
from tempfile import NamedTemporaryFile
from uuid import uuid4

PEERS = ("claude-code", "codex", "antigravity")


def file_digest(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def notice_digest(notice):
    encoded = json.dumps(notice, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def check_notice(notice):
    if not isinstance(notice, dict) or set(notice) != {"format", "id", "sender", "recipient", "artifact_sha256"}:
        raise ValueError("Unsupported notice fields")
    if notice["format"] != "handoff-notice/1" or not isinstance(notice["id"], str) or not re.fullmatch("[0-9a-f]{32}", notice["id"]):
        raise ValueError("Invalid notice format or identifier")
    if notice["sender"] not in PEERS or notice["recipient"] not in PEERS or notice["sender"] == notice["recipient"]:
        raise ValueError("Choose two distinct participants")
    if not isinstance(notice["artifact_sha256"], str) or not re.fullmatch("[0-9a-f]{64}", notice["artifact_sha256"]):
        raise ValueError("Invalid artifact digest")


def offer(path, sender, recipient):
    notice = {"format": "handoff-notice/1", "id": uuid4().hex, "sender": sender,
              "recipient": recipient, "artifact_sha256": file_digest(path)}
    check_notice(notice)
    return notice


def acknowledge(path, notice, actor, observation):
    check_notice(notice)
    if actor != notice["recipient"]:
        raise ValueError("Only the named recipient can acknowledge this notice")
    if not isinstance(observation, str) or not observation.strip():
        raise ValueError("Record what the recipient checked")
    if file_digest(path) != notice["artifact_sha256"]:
        raise ValueError("File changed since the notice was issued")
    return {"format": "handoff-receipt/1", "notice_sha256": notice_digest(notice),
            "actor": actor, "observation": observation.strip()}


def verify(path, notice, receipt):
    check_notice(notice)
    if not isinstance(receipt, dict) or set(receipt) != {"format", "notice_sha256", "actor", "observation"}:
        raise ValueError("Unsupported receipt fields")
    if receipt["format"] != "handoff-receipt/1" or receipt["notice_sha256"] != notice_digest(notice):
        raise ValueError("Receipt belongs to a different notice")
    acknowledge(path, notice, receipt["actor"], receipt["observation"])


def save_new(path, data):
    destination = Path(path)
    with NamedTemporaryFile(dir=destination.parent, delete=False) as stream:
        temporary = Path(stream.name)
        try:
            stream.write((json.dumps(data, indent=2, ensure_ascii=False) + "\n").encode())
        except BaseException:
            stream.close()
            temporary.unlink(missing_ok=True)
            raise
    try:
        os.link(temporary, destination)  # Atomic create-if-absent, including concurrent writers.
    finally:
        temporary.unlink()


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    send = commands.add_parser("offer", help="record the current file digest and intended reviewer")
    send.add_argument("file", type=Path)
    send.add_argument("--sender", choices=PEERS, required=True)
    send.add_argument("--recipient", choices=PEERS, required=True)
    send.add_argument("--out", required=True)
    ack = commands.add_parser("ack", help="record an observation against the offered version")
    ack.add_argument("file", type=Path)
    ack.add_argument("notice")
    ack.add_argument("--actor", choices=PEERS, required=True)
    ack.add_argument("--observation", required=True)
    ack.add_argument("--out", required=True)
    check = commands.add_parser("verify", help="compare a receipt with the notice and current file")
    check.add_argument("file", type=Path)
    check.add_argument("notice")
    check.add_argument("receipt")
    args = parser.parse_args()
    try:
        if args.command == "offer":
            save_new(args.out, offer(args.file, args.sender, args.recipient))
        elif args.command == "ack":
            save_new(args.out, acknowledge(args.file, read(args.notice), args.actor, args.observation))
        else:
            verify(args.file, read(args.notice), read(args.receipt))
            print("Receipt matches the notice and current file.")
    except (OSError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
