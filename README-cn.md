# YOLO-BACKPROP

> **YOLO-BACKPROP：基于 ISAT 的标注与神经网络训练工作台**
>
> 代码仓库：[YOLO-LAB-GUI](https://github.com/Liujingze11/YOLO-LAB-GUI)，当前原生工作台统一在唯一维护的 `main` 分支开发。本地开发目录已统一为 `YOLO-LAB-GUI`；原 GUI / Electron 开发目录保留在历史归档中。
>
> 原生 PyQt5 工作台左侧提供“数据筛选 / 数据标注 / 模型开发”导航。标注界面基于 ISAT 扩展；模型开发包含训练、推理、模型导出、日志结果、工具和设置。可从当前已保存标注生成独立 YOLO 数据集并直接用于训练。
>
> **玻璃外观**：首页、筛选、标注及模型开发统一使用灰白底色、黑灰文字、半透明面板、圆角和少量蓝色选中态。侧栏保留返回首页和三个功能入口，移除重复的“工作空间”。现有按钮区域和功能保留，模型页仍可切换深色。[界面与验证](docs/superpowers/verification/2026-11-02-neutral-glass/README.md)。
>
> **启动首页**：顶部提供“打开项目”和“新建项目”按钮，下方仅展示最近项目；卡片显示封面、项目类型、路径及最近打开时间。新建弹窗同时填写名称和保存位置，记住上次成功创建的位置，并预览最终目录。默认名“新项目”支持重名顺延，回车创建，非法或已占用名称不可提交。打开时在后台自动识别已有项目、图片、ISAT 标注和 YOLO 数据集，支持取消。图片和有效 ISAT JSON 整理到独立筛选副本；YOLO 图片与标签复制到独立数据集，保留 train/val/test、类别编号及未标注状态，同名文件自动配套改名，并生成相对路径配置接入模型开发。可识别自定义名称的 YOLO YAML；多个候选配置、无类别配置的 YOLO 标签或无效标注明确报错。原目录保持不变，重开复用工作副本与训练草稿，不覆盖副本中的修改。右键保留打开、打开文件夹、复制路径、从列表移除和删除；仅可验证由软件创建的项目可确认后移入系统回收站。后台任务、未保存内容和来源目录身份变化仍有切换守卫。[界面与验证](docs/superpowers/verification/2026-11-05-project-home/README.md)。
>
> **数据筛选与工作空间**：进入工作空间后点击“导入”，可选择单张或多张图片文件，也可选择图片文件夹（包含子目录）；仍支持拖入文件夹。图片及有效 ISAT JSON 会复制到独立项目。点击“返回首页”可切换或打开项目。项目包含 `images/`、`json/` 和隐藏回收站；JSON 在保存标注后生成，不预造空标注。图片右键提供重命名和移入回收站，顶部不再重复显示这些按钮或工作空间说明。左侧底部回收站单行展示照片，双击恢复单张，支持多选恢复。[本次布局验证](docs/superpowers/verification/2026-11-02-screening-trash-strip/README.md)。Delete 先移入可恢复的回收站；“保存筛选”成功后询问是否永久删除这些副本，选择保留则下次打开仍可恢复。原始图片和原始 JSON 不会被重命名或删除。未导入时显示居中的轻量“导入”入口及拖入提示；按钮采用透明底与淡色悬停反馈，无下拉菜单；点击直接打开统一选择窗口，可选一个文件夹或多张图片文件。导入后展开约 30/70 的缩略图与预览两栏，导入入口位于列表顶部，翻页和图片序号集中在预览底部；适应窗口改为各预览图右上角的半透明图标按钮，无文字或操作说明，点击恢复该图完整显示。空回收站折叠为一行，移除图片后自动展开，也可手动收起；恢复到零时再次折叠。加载信息直接显示在图片数量的括号内：图片 (1/总数)、图片 (2/总数) 直至图片 (总数/总数)，随后短暂显示图片 (100%)，再恢复图片 (总数)。悬停计数变为 ×，点击或键盘激活可取消；不另加进度文字或加载行。同一项目已有未保存标注时，需先保存标注。Ctrl+S 保存筛选，Ctrl+Shift+T 打开回收站。[筛选界面与验证](docs/superpowers/verification/2026-10-30-screening-workspaces/README.md)。
>
> **筛选交互**：图片区和回收站都支持从空白处框选、Ctrl+单击增减多选、Shift+单击连续选择、Ctrl+A 全选。拖动任一已选缩略图可整组移入回收站或拖回恢复；折叠的回收站标题栏也可接收拖入。对比时点击哪一侧，方向键与底部翻页／序号就控制哪一侧，另一侧保持不变，蓝色细边框标明当前侧；翻页跳过另一侧已显示图片。底部不再显示“退出对比”按钮，Esc 与右键退出仍可用。[交互验证](docs/superpowers/verification/2026-11-05-screening-interactions/README.md)。

> **浏览操作**：左侧固定三列。单图中央接收替换，左右边缘均可加入对比：拖左侧新图在左，拖右侧新图在右，原图保留在另一侧；双图等宽，各侧可独立替换。两张预览图可互拖换位，保留各自缩放和平移位置。项目预览图可直接拖入回收站，回收站单图拖入预览时自动恢复；落点提前提示对比方向、互换、替换或恢复。预览图可左键拖回左栏移出预览，缩略图不会重复或删除；中键平移、滚轮缩放。C 打开可拖入的对比区，Esc 退出，左右箭头切图、F 适应窗口、F2 重命名。右键提供常用操作；窗口底栏左侧的键盘图标在所有页面可打开快捷键设置，统一窗口按“数据筛选 / 数据标注 / 模型开发”分页。可修改、清空、恢复当前页默认，并分别保存各页；重启后保留。筛选右键菜单和标注工具栏也打开同一窗口；标注页移除重复的“帮助”菜单；“文件”菜单移除图片文件夹和上一张／下一张图片入口，翻页继续使用工具栏和快捷键。同页重复绑定会提示冲突，标注数字 0–9 保留给类别选择。
>
> 启动：`./run-yolo-backprop.sh`。如已有环境缺少少量启动依赖，先执行 `./setup-model-runtime.sh`（仅安装到本项目 `.runtime/python`）；可用 `YOLO_BACKPROP_PYTHON=/absolute/path/to/python ./run-yolo-backprop.sh` 选择解释器。模型开发需要 Python 3.10+、PyQt5、Ultralytics 和 Matplotlib；完整首次安装可使用项目的 `[yolo]` 可选依赖。模型缓存路径设置在下次启动生效。
>
> 本机 CPU 训练、推理及 ONNX / ONNX Runtime 已验证；GPU 和其他导出后端的实际支持见 [验证记录](docs/superpowers/verification/2026-10-30-isat/README.md)。
>
> Linux 应用菜单：在当前 Python 环境运行 `python -m yolo_backprop.desktop` 安装桌面入口。“显示应用”中搜索 **YOLO** 或 **BACKPROP**，点击 **YOLO-BACKPROP** 即可启动本源码版本。安装使用独立的 `yolo-backprop.desktop` 入口，替换此前 YOLO-BACKPROP 使用的 `ISAT.desktop`，旧入口备份到 `~/.local/state/yolo-backprop/launcher-backups/`；移动源码目录后需重新安装入口。

顶部标题栏仅保留窗口控制与拖动区域；快捷键入口移到窗口底栏左侧，以键盘图标显示。整个窗口右下角持续显示来自应用版本定义的版本号，首页和各功能页一致，支持明暗主题，并保留已有关闭保护。[验证记录](docs/superpowers/verification/2026-11-09-title-bar/README.md)。

数据标注的“文件 → 导入标注…”可将外部文件夹及子目录中的 ISAT JSON 按图片名匹配到当前项目。导入前显示匹配、已有、未匹配、无效及重名数量；已有标注默认保留，可明确勾选替换。导入会合并新类别名称，保留当前类别颜色与配置；标注复制到当前项目的 `json/`，保存目录保持不变，外部文件不被修改。仅匹配当前保留的图片，尺寸不符、格式无效或重名歧义不会导入。取消、文件变化或写入失败时保留原项目。

## 开发与运行

```bash
# 在 Python 3.10+ 环境中安装本地源码和模型开发依赖
python -m pip install -e '.[yolo]'
./run-yolo-backprop.sh
# 安装后的命令：yolo-backprop
```

应用名为 **YOLO-BACKPROP**，仓库为 **YOLO-LAB-GUI**，Python 主包为 `yolo_backprop`。当前版本为 **1.5.6**。

`run-isat.sh` 和 `ISAT_PYTHON` 仅保留为旧入口兼容。默认类别配置为 `yolo_backprop/categories.yaml`；个人软件设置原样保留。模型设置优先使用 `YOLO_BACKPROP_MODEL_DATA_DIR`，兼容旧变量及旧数据目录。旧标注的 ISAT JSON / isat.yaml 和已安装插件继续可用。

## 来源

本项目基于 [ISAT with Segment Anything](https://github.com/yatengLG/ISAT_with_segment_anything)，保留原作者与第三方许可。详见 [NOTICE](NOTICE)、[LICENSE](LICENSE) 和 [上游说明归档](docs/upstream/README-cn.md)。模型开发模块的移植来源记录在 [PROVENANCE.json](yolo_backprop/model_development/PROVENANCE.json)。
