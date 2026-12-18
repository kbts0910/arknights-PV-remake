# 群鸦画材

所有位置都以左上角为原点，正 x 向右，正 y 向下。飞鸟局部网格增加了 z 轴，朝向镜头为正。摄影门从成片 y=132 到 y=947。1 个 Blender 场景单位对应 100 像素。

## 可调项目

| 画材 | 控制文件 | 修改建议 |
| --- | --- | --- |
| 身体与飞羽 | [anatomy.py](anatomy.py) | 身体由截面放样，前缘、后缘、腕部和六个主飞羽末端各有控制量 |
| 近景动作 | [block.py](block.py)、[flap.py](flap.py)、[fit.py](fit.py)、[entrance.py](entrance.py) | 前四只从身体轨迹和左右翼尖关键姿势生成。最后两只从右缘和底部逐渐进入，按露出的尾羽、肩部和翼尖控制 |
| 远景 | [distance.py](distance.py) | 28 只远鸟各有航线和翼拍相位。设置时先看最清楚的 F3839，遮挡区间衔接前后的路径 |
| 墨色与虚焦 | [flight.py](flight.py) | `defocus` 是每组景深曲线。`reflection` 是翼背细光。飞鸟画片保存在 `birds` |
| 夕阳和云 | [horizon.py](horizon.py)、[sky.py](sky.py) | `SOL` 为太阳中心、半能量半径、边缘衰减、亮度。`DRIFT` 是云移速度。`cel` 有可单独修改的 35 组淡彩底和高频云纹 |
| 文字 | [relief](relief/) | `ChalkPlate` 与 `MadPlate` 各有 13 份独立的字模和卷纹。保持图块尺寸可直接修笔，布局见各自的 `layout.json` |
| 摄影 | [registration.json](registration.json)、[printer.py](printer.py) | 每帧的二维矩阵定义整体缩放与透视近似。局部位移、焦距层级、墨色三通道保存在 `type/controls/reg_帧号.npy`，每个网格点六个控制量 |

## 修改后更新

从本机 `A Necessary Message` 目录运行，先执行 `set "PYTHONPATH=.tools"`。原始画材已保留，手工改动后执行对应步骤即可。下列命令会重写各自的输出。

- 换字模或调整墨色后执行 `python -m S10.dawn.expose`。
- 改近景飞行轨迹后执行 `python -m S10.dawn.flight brush` 及 `python -m S10.dawn.expose collect`。导出三维模型时执行 `python -m S10.dawn.feathers`，再执行下方 Blender 命令。
- 改 `cel` 中的画材或天空曲线后执行 `python -m S10.dawn.sky` 与 `python -m S10.dawn.expose`。其中 sky 的最后一部分会使用原片做校对。

## 从头测量与制作

仅需重算运动与制版时使用，原片与 `.tools` 需放在项目内。各步骤依次执行。中间程序将原片局部读入 `Session08/cache` 临时缓存，用于对位与复测。最终摄影片无需缓存。云底的文字和鸟都经过遮除、渐变补绘与明暗分离，按运动曲线投影并混色。字形使用对齐后的两套印版，局部亮度和焦点由稀疏控制网格决定。

```bat
set "PYTHONPATH=.tools"
set "PYTHONUTF8=1"
python -m S10.dawn.exposure
python -m S10.dawn.plate
python -m S10.dawn.fit
python -m S10.dawn.distance
python -m S10.dawn.flight measure brush
python -m S10.dawn.feathers
"E:\blender\blender.exe" -b --factory-startup --python-exit-code 1 -P S10\dawn\aviary.py
python -m S10.dawn.horizon
python -m S10.dawn.sky
python -m S10.dawn.forme
python -m S10.dawn.recut
python -m S10.dawn.expose
```

摄影工程和成片的导出命令见 [上级说明](../README.md)。
