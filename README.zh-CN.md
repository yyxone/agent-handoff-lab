# 三方 Agent 交接实验

[English](README.md)

昨天有人检查过一个文件，今天改完后，还能继续用昨天的回执吗？这个离线实验把接收方写下的核验结果，绑定到一条通知和一份文件的 SHA-256。Claude Code、Codex 和 Antigravity 是三个平级角色，演示在本机模拟它们的操作。只需 Python 3.11 或更新版本。

## 看一次旧回执失效

~~~sh
python demo.py
~~~

示例先写下“四个样本”，由 Claude Code 角色核验。样本数改为五后，再检查同一回执会得到拒绝。随后由 Antigravity 和 Codex 依次核验新版。示例文件在临时目录中，运行结束后清理。

## 换成自己的文件

在仓库根目录新建一份虚构的 `note.md`。存放回执的文件系统需要支持硬链接，例如 NTFS、APFS 或 ext4。

~~~sh
python handoff.py offer note.md --sender codex --recipient claude-code --out notice.json
python handoff.py ack note.md notice.json --actor claude-code --observation "已核对样本数量" --out receipt.json
python handoff.py verify note.md notice.json receipt.json
~~~

现在修改文件，再运行最后一行。程序会报告文件已变化，退出码为 1。用新的输出文件名发起下一次核验。每条通知还有独立 ID，即使文件内容相同，两次核验的回执也不能互换。六个方向和失败用例可用 `python -m unittest -v` 检查。

结果能说明当前文件与通知指定的字节一致，以及回执填写了指定接收方。角色和观察结果均由参与者自行填写，持有写权限的人可以重建记录。此版未接入账号认证、消息投递或三个客户端。若文件改动后恢复到逐字节相同，校验也会再次通过。欢迎用虚构文件、命令和预期结果提交能复现的反例。
