# Photoshop Exam Ink

Photoshop Exam Ink 是一款手写答卷技能，可供支持 Agent Skills 的 AI 智能体使用。AI 根据题面规划解题步骤和笔迹，默认生成完整逐笔作答视频，并支持 Photoshop 画笔回放。草稿、辅助图和正式答案分层保存，方便在 PSD 中修改。

## 让 AI 安装

将下面这段话复制到能操作本机文件和终端的 AI 智能体会话中。

```text
请帮我安装这个技能，优先复用本机 Python，补齐依赖后用内置样卷验证视频能否生成。
https://github.com/ziksjksk/photoshop-exam-ink
```

需要 Python 3.10 或更高版本，推荐 3.12。默认复用运行安装命令的 Python（包括已激活的虚拟环境）。依赖齐全时跳过 pip，缺包或版本不足时才调用 pip，可能需要联网并调整相关依赖。画笔回放需要支持 JSX 的桌面版 Photoshop。

## 开始使用

安装后新建会话，附上无答案试卷和空白答题卡，发送以下指令。

```text
请使用 photoshop-exam-ink 技能独立完成这套试卷。解题时不联网、不用计算器。
把必要的草稿写在对应题目旁，在答题卡上写完整解答并画出辅助图，生成 Photoshop 分层回放。
```

如果客户端需要显式调用技能，请按其要求选择技能或输入命令。例如，Codex 使用 `$photoshop-exam-ink`，Claude Code 使用 `/photoshop-exam-ink`。

可在指令中指定署名或要求留空。未指定时，技能会优先采用当前会话能确认的模型名，无法确认时会先询问。

默认交付 **1080p 无声 MP4、带草稿的试卷 PDF、答题卡 PDF、分页分层 PSD 和回放工程**。仅需部分文件时直接说明。默认视频使用离线模拟界面，制作时不要求 Photoshop。Windows 真窗口录屏需单独指定并实际操作 Photoshop。

智能体负责读题、解题和规划每页笔迹，渲染器按时间表制作视频。离线渲染不需要原始示例视频或专用显卡。[制作流程和参数](scripts/video-style.md)

## 手动安装

<details>
<summary>展开查看安装命令和可选参数</summary>

在 PowerShell 中运行以下命令，或下载 [ZIP 压缩包](https://github.com/ziksjksk/photoshop-exam-ink/archive/refs/heads/main.zip) 并进入解压后的项目目录。

```powershell
git clone https://github.com/ziksjksk/photoshop-exam-ink.git
cd photoshop-exam-ink
```

以下两种客户端已验证技能加载，可按需执行一条安装命令。

| 客户端 | 安装命令 | 默认安装位置 |
| --- | --- | --- |
| Codex | `python install.py codex` | `~/.agents/skills/photoshop-exam-ink` |
| Claude Code | `python install.py claude` | `~/.claude/skills/photoshop-exam-ink` |
| 两者 | `python install.py both` | 同时安装到上述两个目录 |

- 只在指定项目使用时，追加 `--project "D:\MyProject"`，然后在该项目中启动新会话。
- 不允许修改已有依赖时，追加 `--use-current`。缺包或版本不足会停止安装。
- 需要隔离环境时，追加 `--venv`，例如 `python install.py codex --venv`。这会在仓库内创建或复用 `.venv`。请保留技能使用的解释器及其所在目录。

**其他智能体**

按客户端文档将仓库根目录作为技能目录加载，或将 `SKILL.md`、`scripts/`、`assets/` 和 `agents/` 一并复制到其技能目录下的 `photoshop-exam-ink/`，保留相对路径。在仓库根目录执行 `python install.py --repair`，检查并补齐当前 Python 环境的依赖。

其他客户端尚未逐一实测。仅支持读取指令、无法在本机执行脚本的智能体可以参考作答流程，回放仍需在安装了 Photoshop 的电脑上完成。

</details>

## 常见问题

<details>
<summary>已有同名技能，如何升级？</summary>

安装器会停止以保护现有文件。先将旧技能目录备份到技能搜索路径之外，再安装新版。需要保留个人设置时，对照备份合并修改。

</details>

<details>
<summary>如何排查字体或 Photoshop 检测问题？</summary>

在仓库目录中使用安装时的解释器。以下第一条命令只检查，第二条按需补齐依赖。两者都不会覆盖技能文件。

```powershell
python install.py --check
python install.py --repair
```

中文笔迹默认使用 Windows 楷体。缺少字体时，将环境变量 `EXAM_INK_FONT` 指向本机可用的中文字体文件。检测程序只查找常见安装位置和注册信息。若 Photoshop 安装在自定义目录，可手动打开应用，通过「文件 → 脚本 → 浏览」运行可信的 `replay.jsx`，并将 `sheet.png` 与脚本放在同一目录。

</details>

---

[技能规范](SKILL.md) · [版本记录](CHANGELOG.md) · [MIT 许可证](LICENSE)
