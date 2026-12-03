# 统一参数格式 — 1.5.11

日期：2026-12-03。按用户提出的实验名称换位置、输入框同尺寸、文字居中继续完善原生训练表单。

- 实验名称移到“训练模式”卡片顶部，与新训练、续训、微调和历史实验集中在一起。
- 四个基础参数按两列排列，高级参数沿用两列及自动换行。
- 基础参数、高级参数、数据增强、设备、优化器、实验名称共 29 个控件统一为 112×36；输入值居中，字体和圆角沿用同一套主题样式。
- 非编辑下拉框仅改变绘制时的文本对齐，保持原生键盘和弹出选择行为。长选择值和实验名称提供完整文本悬停提示。
- 路径、历史实验等长内容选择区继续随可用空间伸展。

## 验证

```bash
QT_QPA_PLATFORM=offscreen MPLCONFIGDIR=/tmp/yolo-mpl-cache PYTHONPATH=.runtime/python:. \
  /home/ljz/miniconda3/envs/isat_env/bin/python -m unittest discover -s tests -v
```

- 全套 GUI 回归：306 tests，OK，见 [tests.log](tests.log)。
- 150% 显示缩放：5 项既有训练布局检查通过，见 [scale-150.log](scale-150.log)。
- [截图脚本](capture.py) 检查中文、英文、法语、西班牙语与 980×720、1100×760、1440×1000 窗口组合，字段无重叠、无横向滚动，见 [layout-matrix.log](layout-matrix.log)。
- 逐个核对 29 个参数控件尺寸及输入对齐；用键盘切换优化器，确认移动后的实验名称、轮数和学习率可正确写入训练配置。
- 查看浅色、深色、基础、高级、训练模式、数据增强和窄窗口长标签的真实 Qt 截图。
- `git diff --check` 通过。顺序审查了原生下拉选择、主题颜色和配置绑定；个人配置由测试夹具保护，未启动训练。

沿用既有回归测试，截图脚本补充本次外观和输入行为检查。

## 截图

- [超参数和训练模式](10-parameter-and-mode.png)
- [基础参数](02-parameter-card.png)
- [高级参数](06-expanded-card.png)
- [训练模式](07-training-mode.png)
- [数据增强](09-augmentation-card.png)
- [深色模式](03-dark.png)
- [窄窗口法语](05-small-french.png)
