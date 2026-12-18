# 莱茵生命 · 访问　｜　Blender 镜头研究

一部 5 分 18.76 秒的非官方动画复刻，25 fps，1920 × 1080。你可以打开工程查看 142 个档案盒怎样组成双环，改一行字，或者亲手把第 5305 帧从 Cycles 渲染到后期合成。

**[下载学习版](https://github.com/LBEILC/RhineLabFilm/releases/latest)** · 原创代码采用 [MIT 许可](LICENSE)。作品名称、标志、角色、台词、图像、对话和工程另见[来源与使用范围](MATERIALS.md)。完整的原片、原声和外部字体文件未随包提供。

[技术拆解](TECHNIQUE.md) · [可搜索的制作对话](conversation/index.html) · [图文对话](conversation/README.md) · [8 组后期对照](study/Post.html) · [镜头表](study/shots.csv) · [文件清单](inventory.csv)

![第 5305 帧的后期合成效果](study/post/5305.png)

*第 5305 帧，主相机正在拉远。下载后打开 study/Post.html 可拖动对比合成前后。*

### 三处修改如何判断

每张图从左到右分别为原片、调整前、调整后。看[断笔](study/Focus.png)时注意“入”和“商”的接点。看[多萝西](study/Dorothy.png)时先对齐卡片边框，再比脸部宽度。看[卷盘](study/Coupling.png)时沿大环外缘追踪透明带，观察它如何接上小环。

## 先看一个镜头

用 Blender 4.5.9 LTS 打开 [Visit-Full.blend](Visit-Full.blend)。场景 00 是总剪辑。切到场景 12，输入帧号 5305，再拖到 5416。此时主相机停稳，盒子继续转动。对照页的分界线可以左右拖动，静态图来自制作版。下载后在本机浏览器打开 HTML 即可。

只看开头可打开 [Visit.blend](Visit.blend)，它保留源帧号 169–1024。总工程包含后来改过的卷盘和连接带，最终效果以总工程为准。

学习版保留图像贴图、动画、文字对象和相机。内置字体缺少中文字形，部分字符会显示方框，英文宽度也会变。下面的字体步骤可以解决缺字。F12 可以检查镜头，最终的柔光、色差、扫描和部分字幕效果在 Python 合成阶段完成。

## 渲染第一帧样图

实测环境为 Windows x64、Python 3.13 和 Blender 4.5.9。命令从解压目录执行。使用 PowerShell 时可直接调用虚拟环境中的 Python，无需修改执行策略。

```powershell
python -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -r requirements.txt
$env:BLENDER_EXE = "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe"
& $py -X utf8 scripts/full.py --list
& $py -X utf8 scripts/demo.py
```

按实际安装位置设置 `BLENDER_EXE`。最后一条会后台渲染第 5305 帧和当前对白，再调用 `grade.combine`，将两张 1080p 图片写入 `renders/demo/`。只读工程，不需要原片。没有可用的 OptiX 设备时使用 CPU。也可给 demo 加 `--cpu`。样帧使用独立的 `cache/demo`。

| 要做的事 | 从项目根目录运行 |
| --- | --- |
| 检查全片时间轴和资源 | `& $py -X utf8 scripts/full.py --audit-only` |
| 检查总剪辑的 F12 结果 | `& $py -X utf8 scripts/full.py --audit-only --audit 330,5305,7526` |
| 用学习版生成无声全片 | `& $py -X utf8 scripts/full.py --render-only --silent` |
| 只在相同参数的渲染中断后续跑 | 在上一条命令后加 `--resume` |

无声全片输出到 `renders/Visit-Silent.mp4`。整片会生成数千张中间图，先留足空间。制作过程的缓存峰值超过 100 GiB，其中也包含试错版本。只有所有其他镜头的缓存齐全时才用 `--shots`。换工程、字体或采样参数后请重渲，不要沿用旧帧。

## 换上本地字体

先用一款你有权使用的中文字体试跑。替换字体会改变排版。下面的命令保留学习版，另存一个带本地字体的副本。已有同名副本时会停止。

```powershell
& $env:BLENDER_EXE -b --factory-startup --disable-autoexec Visit-Full.blend --python-exit-code 1 -P scripts/study_fonts.py -- "C:\Windows\Fonts\msyh.ttc"
& $py -X utf8 scripts/demo.py --master Visit-Full-Local.blend
```

每条文字曲线的 `study_font` 属性保存了原来的文件名。脚本优先查找 `assets/private/`，缺少的字体才用命令行给出的文件替代。也可在 Blender 里逐项修改。整片命令和审计同样接受 `--master Visit-Full-Local.blend`。本地副本会打包字体，保留在自己电脑上。

## 从脚本重新建立场景

另复制一份项目再试。`--build-only` 和 `--rebuild` 都会覆盖 `Visit-Full.blend`，并写入本机字体和音频。保留手工改动时用 `--render-only`。

1. 准备自己有权使用的同版素材，按[依赖清单](MATERIALS.md)配置。缺少原版字体时，优先使用上面的现成学习工程。
2. 把同版视频放在 `reference/source.mp4`。程序从第一条音轨取声，核验和四窗对照另会读取画面。
3. 运行 `& $py -X utf8 scripts/full.py --build-only`。随后 `& $py -X utf8 scripts/full.py --render-only` 导出带声版。`--rebuild` 会连续执行这两步。
4. `--review-only` 核验本地制作版及原片，结果在 `review/full`。换台词、改时长或替换片源后，原有核验目标也要随之修改。

## 阅读路线

- 想看相机，先读 [dolly.py](scripts/film/dolly.py)，再看 [helical.py](scripts/film/helical.py)。
- 想看字体，先读 [typography.py](scripts/typography.py)，再看 [prepare.py](scripts/prepare.py)。
- 想看后期，从 [grade.py](scripts/film/grade.py) 的 `combine` 跟到 [dossier.py](scripts/film/dossier.py)、[evidence.py](scripts/film/evidence.py) 和 [splice.py](scripts/film/splice.py)。
- 想复盘制作过程，在对话页搜“断笔”“拉远”或“连接带”。[早期 4 分 48 秒样片的分章与口播稿](EPISODE.md)按实际展示顺序列出文件和帧号。

下载包中的 `SHA256SUMS` 可用 `python check_files.py` 验证。修改过的文件会显示差异。首次解压后先验证，再开始编辑。
