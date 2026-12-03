# 精简超参数 — 1.5.10

日期：2026-12-03。按用户提出的“参数合并成一排，精致精简”继续调整原生训练表单。

- 常用中文窗口下，训练轮数、图像尺寸、批次大小合并为第一排，计算设备和实验名称合并为第二排。
- 高级参数使用两列，名称与数值保持左右并排；优化器和余弦退火并排显示。
- 统一列宽及间距，按可用宽度和翻译后的标签宽度自动换行；卡片和展开内容随换行增加高度。
- 数值框仍使用原范围、精度、步进箭头和键盘编辑。控件宽度同时考虑原生最小尺寸，避免截断最大数值。
- 1100×760 窗口下，基础超参数卡片由上一版的 506×319 缩至 506×187。

## 验证

```bash
QT_QPA_PLATFORM=offscreen MPLCONFIGDIR=/tmp/yolo-mpl-cache PYTHONPATH=.runtime/python:. \
  /home/ljz/miniconda3/envs/isat_env/bin/python -m unittest discover -s tests -v
```

- 全套 GUI 回归：306 tests，OK，见 [tests.log](tests.log)。
- 150% 显示缩放：5 项既有训练布局检查通过，见 [scale-150.log](scale-150.log)。
- [截图脚本](capture.py) 检查中文、英文、法语、西班牙语，分别使用 980×720、1100×760、1440×1000 窗口。基础和高级字段不重叠、不超出卡片、无横向滚动，见 [layout-matrix.log](layout-matrix.log)。
- 检查浅色、深色、折叠和展开后的真实 Qt 截图；确认编辑轮数及学习率后训练配置保留正确值。
- `git diff --check` 通过，顺序审查了布局高度传播、原生数值控件范围及配置绑定。个人配置由测试夹具保护，未启动训练。

本次沿用既有回归测试，截图脚本额外检查自动换行后的边界和重叠。

## 截图

- [基础参数](01-basic.png)
- [精简卡片](02-parameter-card.png)
- [深色模式](03-dark.png)
- [高级参数](04-advanced.png)
- [窄窗口法语长标签](05-small-french.png)
- [完整展开卡片](06-expanded-card.png)
