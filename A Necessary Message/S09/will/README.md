# S09 纸上海报与 THE WILL TO SURVIVE

本段使用原片的全局 0 基帧号 F3549–3667，含首尾共 119 帧。项目时间为 141.96–146.72 秒，帧率 25 fps。F3549 从上一段近景硬切，F3588 橙色字团让位给手写线条，F3661–3667 在暗场停留。原画人物随同一纸面后退，局部光斑沿左下方向掠过。镜头内没有新增人物步行动画。

## 预览和接入

* 主入口是 `layers.json`，无需另设播放脚本。使用 `Studio.layers.Scene`，设 `origin=0, h=1080, bg=0`，画幅 1920 × 1080，含上下遮幅。活动区是 y132–947。边缘的微光占 y130–131 与 y948–949，已做独立强度控制。
* 所有 PNG 均按直通透明度解释。JSON 位置以活动工程统一的 y256 为零点，脚本内部采用原片左上角坐标。关键帧按帧号、横坐标、纵坐标、等比缩放、不透明度、逆时针旋转角度排列。首尾闭区间以外隐藏。图层共 1367 轨，最高 z 为 22.288。
* `review/join.jpg` 是与前一镜的接口检查。全段对照图为 `review/both3549_*.jpg`、`review/both3588_*.jpg` 和 `review/both3628_*.jpg`，每行左侧为完整原片，右侧为完整复刻。按页首帧号排列。
* `review/frames.csv` 和 `review/summary.json` 记录原生尺寸逐帧数值。119 帧的活动区逐通道绝对误差均值为 2.166 / 255，最大帧均值 3.434 / 255，出现在 F3553 橙色拖影。遮幅区域均值为 0.113 / 255。F3565、3589、3614、3638、3663 在复刻中都与前一帧逐像素相同。F3661–3667 的活动区固定为 RGB 9。
* `S09/caravan/shared.json` 为前后镜共用的白焰和两行小字提供定位。合成清单引用其 80 条轨道所用的 `S09/caravan/art/` 资产。打包时保留此目录。

## 修改入口

| 对象 | 文件 | 可调项 |
|---|---|---|
| 镜头、色调 | `camera.csv`、`rail.py`、`tint.py` | 以 F3618 为参考的画面比例与纵向位移、明暗及调色响应 |
| 纸面、压边、墨点 | `paper.py`、`stains.py` | 纸色、渐晕、暗场、边光和六组纸面痕迹的独立轨迹 |
| 海报分件 | `cuts.py`、`painting.py` | 31 组轮廓。Pilot 是主角，Satin 是红绸，Watch 是队伍，Trail 是足下留白和墨迹 |
| 移动高光 | `specks.py` | 手、胸口、披风等位置的光点，移速与纸面推拉分开 |
| 大字 | `lettering.py`、`title.json` | THE、WILL、TO、SURVIVE 四块字组，可调整每组位置、模糊拖尾与橙红两种颜料的配比 |
| 手写线、小字 | `point.py`、`pen.py`、`phrase.py` | 四笔线迹、抖动抽帧、由暖色转白的时序，以及 FOR THE GOOD OF HER PEOPLE … 的双色拖影 |

由 `atlas.py` 从多个机位配准纸面，排除字卡、白焰和手写线的遮挡，再按轮廓分件。校准用的 `review/registered_material.png` 不参与播放。调整纸面构图时，请按 `element` 同时改动各色阶的同名部件。颜色变化以相邻印刷层淡入衔接，上一层在淡入完成时结束。F3633 后减少暖光，再过渡到青灰与深蓝。

另有逐字母编辑方案。F3557–3585 在笔画可辨时拆分为 16 个字母。其余帧因字形大幅重叠而仍按四组保存。`letters.py` 生成 `letters.json` 与 `letters/`，也会校验拆分后 39 帧大字的合成结果。要启用此方案，在 `validate.py` 的 `TRACKS` 中把 `title` 替换为 `letters` 后重组图层。两份字卡不能叠加使用。`review/glyphs.jpg` 用临时分色标出字母边界。

## 复算

工程根目录为 `D:\remake\A Necessary Message`。在这里用 Windows cmd 执行下列命令。使用本地 Python、NumPy、OpenCV、项目中的 Studio 和原片 `A Necessary Message.mp4`。

```bat
set "PYTHONPATH=.tools"
set "PYTHONUTF8=1"
python S09\will\build.py --with-letters
```

* 仅把现有分件清单重新合并时，用 `python S09\will\build.py --layout-only`。
* 修改分件轮廓或高光后，用 `python S09\will\build.py --from-step artists`。修改大字和签名时，可从 `--from-step type` 开始。需要逐字版本时加 `--with-letters`。
* `--from-step review` 只复核已有图层。完整重建会覆盖本镜脚本生成的同名资产和清单，手工移位应写入生成脚本或先单独存档。

## 待审

1. F3549–3554 与 F3586–3587 的字组相互覆盖。横向拖尾、发黄的亮边和极细字脚由两种颜料估算，边缘颗粒会有细小差异。
2. F3588–3593 手写线与小字在同色位置交叠，交叉处按手描路径补出。F3642 以后，笔触淡出和高光的衰减在深色区域可能略有偏差。
3. 原画未露出的部位只做了邻近轮廓遮边。若独立大幅挪开人物、披风或红绸，需要补画背面的隐藏区域。
