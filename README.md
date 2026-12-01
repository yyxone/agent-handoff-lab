# Agent Handoff Lab

[简体中文](README.zh-CN.md)

If another agent reviewed your file yesterday, does its receipt still apply after today's edit? This small local experiment ties a recipient's observation to one notice and one SHA-256 digest of the file. The three example participants are Claude Code, Codex and Antigravity. Python 3.11+ is the only dependency.

## See a stale receipt

~~~sh
python demo.py
~~~

The demo creates a temporary note about four samples. Claude Code's role acknowledges it, the count changes to five, and verification rejects the old receipt. Antigravity and Codex then review the revised file in sequence. The roles are simulated locally. Running the experiment does not require accounts or invoke any agent.

## Try your own file

Place a disposable text file named `note.md` in the checkout. Run the commands on a filesystem that supports hard links, such as NTFS, APFS or ext4.

~~~sh
python handoff.py offer note.md --sender codex --recipient claude-code --out notice.json
python handoff.py ack note.md notice.json --actor claude-code --observation "Checked the sample count." --out receipt.json
python handoff.py verify note.md notice.json receipt.json
~~~

Edit `note.md` and repeat the last command. It exits with status 1 and reports the file changed. Issue a new notice and receipt using new output filenames. Every notice has its own random ID, so a receipt from another review of identical bytes is also rejected. Compare test cases with `python -m unittest -v`.

## What a match establishes

The file currently matches the offered bytes, and the receipt refers to that notice and names its intended recipient. Actor names and observations are self-reported. Anyone with write access can create or replace records. Authentication, delivery, orchestration and the quality of a review are outside this experiment. Content that changes and later returns to exactly the same bytes will match again.

To report a counterexample, include the smallest fictional file, the commands and the output you expected.
