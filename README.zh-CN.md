# Agent Handoff Lab · AI 助手文件交接实验

[English](README.md)

Agent Handoff Lab 是一个可以在本机运行的 Python 实验。它演示多人或多个 AI 助手轮流改文件时，怎样回答一个容易弄错的问题。**同伴说“我检查过了”，检查的是我手里这一版吗？**

假设 Codex 写了一份记录，说实验有 **4 个样本**。Claude Code 检查后留下回执。后来有人把样本数改成了 **5**，原先那句“检查过了”还留在对话里。这个实验会拿旧回执核对新文件，指出内容已经变化，再让下一位参与者检查新版。

## 跑一遍，看看旧回执怎么失效

需要 Git 和 Python 3.11 或更新版本。三个助手的角色都由本地脚本模拟，运行时无需模型、账号或 API 密钥。

```sh
git clone https://github.com/yyxone/agent-handoff-lab.git
cd agent-handoff-lab
python demo.py
```

终端会显示四行交接记录。

```text
1. codex -> claude-code: receipt matches revision 1
2. Revision 1 receipt rejected: File changed since the notice was issued
   claude-code -> antigravity: receipt matches revision 2
   antigravity -> codex: receipt matches revision 2
```

这里有两份小文件。一份**通知**写着谁发给谁，以及待检查文件的内容指纹。另一份**回执**写着接收方检查了什么，并指向那一次通知。即使文件内容一样，两次交接也各有自己的通知和回执。

## 用自己的文件走一次交接

在仓库目录下新建 `note.md`，写下「4 个样本」。然后用下面三条命令发出文件、记录核验结果、检查回执。

```sh
python handoff.py offer note.md --sender codex --recipient claude-code --out notice.json
python handoff.py ack note.md notice.json --actor claude-code --observation "已核对样本数为 4" --out receipt.json
python handoff.py verify note.md notice.json receipt.json
```

第三行会报告匹配成功。现在把文件改为「5 个样本」，只重跑第三行，它会报告文件已变化并返回退出码 1。重新交接时，用新的文件名保存通知和回执。保存位置需支持硬链接，例如 NTFS、APFS 或 ext4。

**这个实验能验证文件版本。** 填写者的身份和“已核对”的判断由参与者自行声明。校验只比较当前文件的字节，改动后若逐字节恢复原样，原回执会再次匹配。欢迎把你遇过的交接难题简化成一个虚构案例，发到 [GitHub Issues](https://github.com/yyxone/agent-handoff-lab/issues)。[MIT 许可证](LICENSE)。
