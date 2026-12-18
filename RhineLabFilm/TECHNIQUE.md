# 从第 5305 帧沿代码走一遍

把时间线停在 **03:32:05**，也就是 5305 ÷ 25 秒。相机正从一排盒子旁边退出。先在[后期对照](study/Post.html#5305)里拖动分界线，再运行 `scripts/demo.py`。这个样帧无需原片，全程在本机计算。

## 一个时间点，三个不同的文件

1. [timeline.py](scripts/film/timeline.py) 的 `shot_at(5305)` 选中 `bound`。第 5176 到 5214 帧曾与 `expedition` 叠化，此时叠化已结束。`OS_LEVEL` 此时为零，不用渲染角标。
2. [render.py](scripts/film/render.py) 在当前依赖图读取快门参数，渲出 `bound/5305.png`。对白从第 5252 帧开始，文字没有变，合成时复用 `dialogue/5252.png` 的透明蒙版。它只有 1440 × 90 像素。
3. [grade.py](scripts/film/grade.py) 调用 `dossier.bound`。焦外区混入模糊版本，高光另做柔化，再加颗粒和对白。演示脚本把结果写成 `5305-after.png`。与 F12 比较时，先分清主剪辑、独立图层和最终合成图。

把 `dossier.py` 的 `bound` 函数中第二次模糊的混合权重 `fall` 临时改成 `fall * 0`，再跑样帧，就能分离后期虚焦。保留原图并用副本试验。盒子本身的几何遮挡和 Cycles 快门效果仍会存在。

## 从对白到三维动画

| 源帧 | 先观察 | 实现与可改的量 |
| --- | --- | --- |
| 330、355 | 打字时文字对象仍保存整句 | `scripts/typography.py` 给每个字符分配材质槽。几何节点比较面材质编号与可见字符数，隐藏尚未显示的面。改字符串长度时还要更新材质槽和打字时间 |
| 700、820 | 光扫过盒子，定位线仍清楚 | `porcelain.py` 在画面坐标中生成光斑和柔化层，随后叠加 HUD 和对白。前景线条绕过了背景虚焦 |
| 980、1115 | 透明盖、卷盘、回折带分处不同深度 | `dock.py` 装配解密盒与卷盘。`turntable.py` 和 `spools.py` 复用 `leader.py` 的立体路径，分别控制去程和回程高度 |
| 4100 | 看发梢、胸牌和黑底姓名条 | `profile.py` 组织卡片，`dossier.photo` 只对照片区域做小于 1 像素的通道偏移。多萝西画稿的横向比例从 1.035 改到 0.9405，纵向从 1 改到 1.024 |
| 5326–5342 | 镜头在两段路径间平稳交接 | `dolly.py` 通过平滑权重插值位置，旋转用四元数球面插值。相邻四元数点积为负时翻转符号，使关键帧方向连续 |
| 5416 | 视角不再变化，盒子继续旋转 | `helix.json` 给出 142 组测量参数。`helical.py` 从投影和切线求各自局部坐标系，基础自转每帧 −360°/250，叠加初相、倾斜和镜头校正 |
| 7175、7199 | 玻璃内旋涡变成水平拖影 | `evidence.py` 的 `remap` 改变取样坐标，横向噪声由帧号确定。`smear` 使用水平 46、垂直 0.35 的模糊参数，第 7199 帧权重为 1.01 |
| 7526 | 红蓝边缘错位，文字独立出现 | `splice.py` 先变形再按 OpenCV 的 BGR 顺序竖向滚动 +12、−10、+9 像素，混合权重 0.76。`transfer.py` 负责另一层文字 |

## 代码分工

Blender 4.5.9 的 bpy 负责建立网格、曲线、集合实例、相机、材质、几何节点和剪辑条。Cycles 负责采样、透明材质、快门和部分景深。系统 Python 运行 NumPy、OpenCV、SciPy、Pillow、fontTools 和 skia-pathops。`scripts/full.py` 通过子进程调 Blender 和后期脚本，两边的 Python 依赖分开管理。`imageio-ffmpeg` 提供编码程序。

[encode.py](scripts/film/encode.py) 按镜头分块。线程池并行计算画面，队列按原帧号送入编码器。最后用 FFmpeg 拼接视频流。原制作版直接封装原片对应的 AAC 包，学习版的 `--silent` 路径不读取原声。

## 四窗与验收

原制作版上排为原片与成片。下排用 `scripts/show/monitor.py` 取 Blender 求值后的几何和变换，借助 ModernGL 离屏绘制。简化白模会省略小零件、部分遮罩和材质。右下角的橙色机身表示主相机，观察相机可以独立运动。叠化区下排只显示主要场景。

复建这一版还需要同版原片、已渲出的 `renders/Visit-Full.mp4` 和本机字体。以下为 Windows x64、Blender 内置 Python 3.11 的制作命令。

```powershell
& $py -m pip install --only-binary=:all: --python-version 3.11 --target cache/showlibs moderngl==5.13.0 glcontext==3.2.0 Pillow==13.0.0
& $env:BLENDER_EXE -b --factory-startup Visit-Full.blend --python-exit-code 1 -P scripts/show/monitor.py -- --frames all
& $py scripts/show/letterbox.py
& $py scripts/show/export.py all
& $py scripts/show/verify_show.py
```

四窗成片用 3840 × 2160 画布，每个画面 1792 × 1008。第 7969 帧起进入全屏复刻，独立版由 1080p 放大。两段合计 15938 帧。制作版核验覆盖逐帧时间戳、9 个打字节点、86 句字幕的起止和音频包。画面仍有可见差别，尤其是人物发梢、压印反射、拉远时的间距与墨丝形态。时间对齐只说明事件落在了对应帧上。

## 早期的无声拆解样片

运行 `python tools/episode/build.py --text` 可用分镜表重新生成口播稿、时间轴和章节，输出在 `release/episode/`。需要重剪时编辑 `tools/episode/cues.tsv`，每段 8 秒，口播分两句。绘制视频还需要本机字体、独立成片和四窗投稿版，齐备后去掉 `--text`。脚本读取两条既有视频中的复刻、原片对照与监看视角，并叠加独立说明栏。监看辅助线在本期改用橙色。样片无音轨，便于另录旁白。

## 两个 Blender 实验

从工程根目录运行下面的命令。第一个脚本把 17 个部件拆开再装回，另存演示工程。第二个脚本在内存里改名、渲染两张样图，并把场景 12 的相机与档案盒变换写进 cache/essay/motion.npz。每次运行会覆盖实验输出，保留原工程。学习版的字体间距与制作版有差别。

~~~powershell
& $env:BLENDER_EXE -b --factory-startup --disable-autoexec --python-exit-code 1 -P tools/episode/explode.py
& $env:BLENDER_EXE -b --factory-startup --disable-autoexec Visit-Full.blend --python-exit-code 1 -P tools/episode/measure.py
~~~
