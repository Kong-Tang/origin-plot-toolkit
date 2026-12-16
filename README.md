# Origin Plot Toolkit

在 Origin 2024 内置 Python 环境中绘制可编辑的紫外标准曲线，计算线性回归和未知样浓度，导出 PNG 及 OPJU。

将 Origin2024_replot.py 与 standard_curve.csv 放在同一目录。在空白项目中使用 Code Builder 打开脚本并按 F5。若环境未提供 __file__，先将当前工作目录切换到脚本目录。结果写入 Origin_Output。

示例 CSV 和 sample_A = 0.355 都是合成值。使用时替换浓度、吸光度和样品读数，按需调整坐标范围与波长标签。可另提供两列的 spectrum_full.csv（波长 nm、吸光度，含表头）生成全谱图。未提供时跳过全谱。

## 阶梯能量图

用 Python 和 Matplotlib 运行 python energy_demo.py 输出两条假设路径的对比图。示例仅演示排版，所有能量均为假设值。Windows 上安装 Origin 和 pywin32 后可加 --origin 导出可编辑工程。运行前请保存并关闭现有 Origin 项目。
