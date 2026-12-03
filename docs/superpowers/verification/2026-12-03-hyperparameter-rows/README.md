# 超参数横向排版 — 1.5.9

日期：2026-12-03。按用户提出的“左侧文字、右侧数字调节”直接调整现有训练表单。

## 改动

- 基础参数和高级参数使用同一种横向行：左侧标签可换行，右侧控件等宽 152px，行内间距 16px。
- 数字右对齐，沿用原数值范围、精度、键盘输入和上下步进按钮。
- 实验名称、设备和优化器控件与数字框对齐；高级参数按学习率/优化器、正则化/策略分组纵向排列。
- 中文基础标签为训练轮数、图像尺寸、批次大小、计算设备。
- 沿用原独立配置滚动区、训练监控和底部操作栏。保留所有参数值及训练逻辑。

## 验证

使用项目解释器及 `.runtime/python` 依赖运行：

```bash
QT_QPA_PLATFORM=offscreen MPLCONFIGDIR=/tmp/yolo-mpl-cache PYTHONPATH=.runtime/python:. \
  /home/ljz/miniconda3/envs/isat_env/bin/python -m unittest discover -s tests -v
```

- 全套 GUI 回归：306 tests，OK，见 [tests.log](tests.log)。
- 150% 显示缩放：5 项既有训练布局检查通过，覆盖小窗口和四种语言，见 [scale-150.log](scale-150.log)。
- 查看真实 Qt 截图：浅色、深色、基础参数、高级参数和 980×720 法语长标签；配置区无横向滚动。
- 截图脚本编辑轮数和学习率并读取训练配置，确认值正确保留；未启动训练任务。
- `git diff --check` 通过，单代理顺序审查改动。个人配置由测试夹具保护。

这是可逆的外观调整，复用已有布局和配置回归，没有新增镜像实现的测试。

## 截图

- [基础参数全窗口](01-basic.png)
- [超参数卡片](02-parameter-card.png)
- [深色模式](03-dark.png)
- [高级参数](04-advanced.png)
- [小窗口法语参数](05-small-french.png)

[capture.py](capture.py) 可重新生成截图。
