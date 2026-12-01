# Agent Handoff Lab

[简体中文](README.zh-CN.md)

Agent Handoff Lab is a small Python experiment for people who share files between coding agents. After a handoff, **when another agent says “I checked it,” did it check the version in front of you?**

Say Codex writes a note reporting **four samples**. Claude Code checks the count and leaves a receipt. Someone edits the note to say **five**. The old “checked” message is still in the conversation. The lab checks that receipt against the edited file, spots the change, and lets the next participant review the new version.

## See what happens after an edit

You need Git and Python 3.11 or newer. The three roles are simulated by a local script. Running it requires no models, accounts, or API keys.

```sh
git clone https://github.com/yyxone/agent-handoff-lab.git
cd agent-handoff-lab
python demo.py
```

The demo prints four lines.

```text
1. codex -> claude-code: receipt matches revision 1
2. Revision 1 receipt rejected: File changed since the notice was issued
   claude-code -> antigravity: receipt matches revision 2
   antigravity -> codex: receipt matches revision 2
```

Two small records travel with the work. A **notice** names the sender and recipient and records a fingerprint of the file to review. A **receipt** records what the reviewer checked and identifies that particular notice. Two reviews of identical bytes still have distinct notices.

## Try a handoff with your own file

Create `note.md` in the repository directory and write “four samples” in it. The following commands offer the file, record the review, and verify the receipt.

```sh
python handoff.py offer note.md --sender codex --recipient claude-code --out notice.json
python handoff.py ack note.md notice.json --actor claude-code --observation "Checked the count of four." --out receipt.json
python handoff.py verify note.md notice.json receipt.json
```

The last command confirms a match. Edit the note to say “five samples” and rerun just the last line. It reports the change and exits with status 1. For another handoff, give the new notice and receipt fresh filenames. Store them on a filesystem that supports hard links, such as NTFS, APFS or ext4.

**A match verifies the current file version.** Reviewer names and observations are self-reported. If the file is edited and then restored byte for byte, the original receipt will match again. Have a handoff this misses? A small fictional example makes a useful [issue](https://github.com/yyxone/agent-handoff-lab/issues). [MIT license](LICENSE).
