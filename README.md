# Photoshop Exam Ink

用 Photoshop 画笔逐笔回放解题过程。将读题标记、草稿、坐标系和正式解答放在不同图层，方便在 PSD 中单独修改。附中文 Codex Skill 和一个无需试卷即可运行的示例。

**适用场景**　模拟考试、教学演示、解题视频制作。请使用有权处理的材料。项目不包含真题、参考答案、商业字体、Photoshop 或录屏素材。

## 快速体验

准备 Python 3.10+ 和支持 JSX 的桌面版 Photoshop。以下命令在 Windows PowerShell 中运行。

~~~powershell
git clone https://github.com/ziksjksk/photoshop-exam-ink.git
cd photoshop-exam-ink
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts/demo.py
~~~

1. 在 Photoshop 中选硬圆画笔，设为正常模式、不透明度 100%。
2. 通过「文件 → 脚本 → 浏览」运行生成的 **demo/replay.jsx**。请保持它和 sheet.png 在同一文件夹。
3. 在底图副本上观察五笔回放。坐标轴与 V 形函数图像分别位于两个图层。需要保存时另存为 PSD。

示例只需 Pillow 10.1+。重复运行前请先重命名 demo 文件夹，脚本会拒绝覆盖。画笔直径与硬度会改变，建议先保存自用预设。

## 作为 Codex Skill 使用

复制仓库里的 SKILL.md 和 scripts 到个人技能目录下的 photoshop-exam-ink 文件夹。若已有同名技能，请先备份并比较本地设置。新会话中可这样提出任务：

> 使用 $photoshop-exam-ink，基于我提供的无答案题面和空白答题卡模拟作答。闭卷手推，圈出关键词，多选题留一两步判断依据，答题卡上画出必要的坐标系。先给我一题的分层回放。

[SKILL.md](SKILL.md) 规定了核题、独立作答、复查、规范书写及分项验收的流程。解题、笔迹规划和录屏由使用者或代理完成。Python 构建器读取已经规划好的轨迹，不能单独把 PDF 自动变成解题视频。

## 姓名栏写什么？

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
