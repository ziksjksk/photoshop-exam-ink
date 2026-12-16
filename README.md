# Photoshop Exam Ink

**用 Photoshop 画笔逐笔写出解题过程。** 草稿、辅助图和正式答案各自分层，方便回放、修改和另存为 PSD。

[安装](#安装) · [8 秒演示](assets/demo.mp4) · [版本记录](CHANGELOG.md) · [MIT 许可](LICENSE)

![原创练习示例，绘制绝对值函数](assets/preview.png)

预览和 MP4 由同一组轨迹离线绘制。想在 Photoshop 中看实际效果，可运行下面的五笔示例。项目面向模拟考试和教学演示，不包含真题、参考答案、字体或 Photoshop。

## 安装

准备 Python 3.10+ 和支持 JSX 的桌面版 Photoshop。推荐使用 Python 3.12。在 PowerShell 中获取项目，也可以直接下载 [v1.0.0 源码包](https://github.com/ziksjksk/photoshop-exam-ink/releases/tag/v1.0.0) 并解压。

~~~powershell
git clone https://github.com/ziksjksk/photoshop-exam-ink.git
cd photoshop-exam-ink
~~~

按需选择 **一条** 命令。默认在源码目录下创建或复用 .venv，联网安装依赖，检测环境，然后复制技能。保留该目录，安装器会记录本机解释器位置。试题作答阶段无需联网。

| 客户端 | 安装命令 | 个人目录 | 新会话调用 |
| --- | --- | --- | --- |
| [Codex](https://developers.openai.com/codex/skills/) | `python install.py codex` | `~/.agents/skills/photoshop-exam-ink` | `$photoshop-exam-ink` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `python install.py claude` | `~/.claude/skills/photoshop-exam-ink` | `/photoshop-exam-ink` |
| 两者 | `python install.py both` | 同时安装两份 | 分别调用 |

- 只给一个项目使用时，在命令后追加 `--project "D:\MyProject"`，在该项目中开启新会话。
- 已经装好全部依赖时追加 `--use-current`，使用当前 Python，跳过虚拟环境和 pip。下文命令相应换成当前解释器。
- 安装器遇同名目标会停止。升级前将旧目录备份到技能目录之外，确认无同名个人版后再安装。卸载时仅移走此次安装的目录。项目级的 python-path.txt 是本机路径，请勿提交。
- 手动安装可复制 SKILL.md、scripts、agents、assets、LICENSE、requirements.txt 到表中对应目录，再用 `python -m pip install -r requirements.txt` 安装依赖。
- 独立第三方技能。两种客户端均需本地执行权限。具体调用方式以表中链接的官方文档为准。

### Codex

> $photoshop-exam-ink 使用我提供的无答案题面和空白答题卡。先预览一题，保留关键词、必要演算和坐标系。

### Claude Code

> /photoshop-exam-ink 先检测本机环境，用示例生成分层画笔回放，确认可以运行后再处理试卷。

## 先试一题

~~~powershell
.\.venv\Scripts\python.exe scripts/doctor.py
.\.venv\Scripts\python.exe scripts/demo.py
~~~

环境检测只检查依赖、字体、命令和常见安装位置，不启动 Photoshop。若未检测到应用，可手动确认自定义安装位置。macOS 的虚拟环境解释器使用 .venv/bin/python。

1. 在 Photoshop 中选硬圆画笔，设为正常模式、不透明度 100%。
2. 通过「文件 → 脚本 → 浏览」运行生成的 **demo/replay.jsx**。请保持它和 sheet.png 在同一文件夹。
3. 在底图副本上观察五笔回放。坐标轴与 V 形函数图像分别位于两个图层。需要保存时另存为 PSD。

示例只需 Pillow 10.1+。重复运行前请先重命名 demo 文件夹，脚本会拒绝覆盖。画笔直径与硬度会改变，建议先保存自用预设。

[SKILL.md](SKILL.md) 规定了核题、独立作答、复查、规范书写及分项验收的流程。解题、笔迹规划和录屏由使用者或代理完成。Python 构建器读取已经规划好的轨迹，不能单独把 PDF 自动变成解题视频。

## 姓名栏写什么？

以下 python 命令请在已激活的虚拟环境中执行，或替换为上文的解释器路径。

用户指定的名字、昵称或留空要求优先。未指定时，Skill 优先采用当前会话明确提供的模型名。如果无法确认，会在作答前询问一次。无人应答时留空。模型识别由对话环境负责，独立 Python 脚本只使用传入的名字。

~~~powershell
# 将 My Model 2.1 换成实际署名，坐标按底图调整
python scripts/astra.py demo 1 100 20 240 20 --name "My Model 2.1"
python scripts/build.py demo
~~~

署名需要完整依赖和可用字体。带矩形时必须传入名字，会替换原有“姓名”图层笔迹。只运行 python scripts/astra.py demo 1 会更新画笔并保留已有笔迹。旧版调用者请补上 --name 参数。

## 自定义一页

在独立目录中放置 RGB 底图 sheet.png 及 UTF-8 格式的 ink.json。坐标原点在左上角，单位为底图像素。数组按书写时间排序，每笔由图层名和至少两个点组成。

~~~json
[
  ["审题", [[100, 86], [180, 86]]],
  ["辅助图", [[120, 240], [200, 160], [280, 240]]]
]
~~~

可选的 pen.json 示例为 `{"color":"143973","diameter":3}`。使用虚拟环境中的 Python 运行 `python scripts/build.py 你的目录`。同名 replay.jsx 会被重新生成。调整生成文件中的 speedMs 可以改变笔间暂停时间，单笔由 Photoshop 一次描边。

| 模块 | 用途 |
| --- | --- |
| [demo.py](scripts/demo.py) | 生成一张原创练习底图和最小回放 |
| [build.py](scripts/build.py) | 检查坐标和笔刷参数，生成 JSX |
| [regular.py](scripts/regular.py) | hanzi 提取汉字中心线，guard 检查笔迹是否越过指定矩形 |
| [astra.py](scripts/astra.py) | 自定义署名及深蓝画笔参数，运行前备份 ink.json 与 pen.json |

汉字功能默认读取 Windows 的 simkai.ttf，也可将环境变量 EXAM_INK_FONT 指向本地有权使用的中文字体。中心线提取无法保证真实笔顺。每道题的可写区域需单独指定，边界检测无法自动识别题号或印刷文字。

## 制作建议

先预览最密的一题，核对分数、上下标、图形和题号，再处理整卷。每页用独立目录，原稿和订正分开保存。发布录屏时检查个人信息，说明是窗口实录还是离线模拟。

## 验证与限制

运行 `python -m unittest discover -s tests -v`。测试覆盖首次安装、重复安装保护、示例构建、越界输入和空姓名。使用安装依赖时的解释器。GitHub Actions 仅运行无需桌面软件的测试。

Windows 本地验证覆盖 Codex CLI 技能发现、Claude Code 项目技能加载和 Photoshop 2027 的五笔 JSX 实际回放。Claude Code 测试未调用在线模型。其他操作系统及整卷自动化未作同等验证。请仅运行可信 JSX，使用有权处理的题面并遵守考试规则。
