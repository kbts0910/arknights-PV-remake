# 城墙与歌声

这一镜从 F4811 开始，最后一帧是 F4894，全长 3.36 秒。画面中间 1920 × 816 像素为取景范围。摄影表 `layers.json` 以全局帧号记录，已包含上下遮幅和两行边光。复刻播放只用这些图层。

## 分层

| 部位 | 文件 | 调整方法 |
| --- | --- | --- |
| 夜云与落日 | `sky.py`、`clouds.json` | 八个光照时刻的云层固定在天际。18 只远鸟各有飞行速度、翅膀姿态和远近。位置、翼尖与颗粒按可辨轮廓估计 |
| 城墙与灯 | `wall.json`、`masonry.py` | 从 13 个小灯的轨迹拟合相机。F4855 为墙体坐标基准。墙砖、西塔、东塔、门框和灯芯均可错开。移动人物后露出的局部墙面是补绘 |
| 人物 | `figure.py`、`coat.py` 和 `traveller.py` | 头顶与左右发卷跟踪位置。衣领、袖口、裙边、绑带和腿各有轮廓。最后抬升时两侧衣摆的收束由 `wind` 调节，头发沿用单独的剪影组。F4878 之后头顶移出画面，重心位置根据衣领估计 |
| 遮挡与光线 | `traveller.py`、`light.py` | `curtain` 调节 F4869–4884 的遮挡高度。该遮挡在人物前方，暖光与字饰后方。`lamp.npz` 保留 120 × 51 的光照测量值 |
| 文字与花饰 | `print.json`、`press.py` 和 `gold.py` | 各组参数依次为横向位移、纵向位移、缩放、不透明度、逆时针角度。上下花饰各分三组。字面、局部失焦、暖色反光分别控制。`sheen` 为失焦部分的增益 |
| 取景与检查 | `assemble.py` | 加入上下黑边和边光。全景对照在 `study/comparison1.jpg` 至 `study/comparison4.jpg`，完整尺寸见 `study/pair_*.jpg`。左边原片，右边复刻 |

## 从本机画材重做

在 `A Necessary Message` 用 Windows 命令提示符逐行执行。脚本会刷新派生图和清单，需保留的手工修改请先另存。若只改文字，直接从两条 `press` 命令开始。只检查现有合成用 `python -m S13.gate.assemble audit`。

```bat
set "PYTHONPATH=.tools"
set "PYTHONUTF8=1"
python -m S13.gate.track
python -m S13.gate.lamps
python -m S13.gate.crown
python -m S13.gate.coat
python -m S13.gate.traveller
python -m S13.gate.masonry
python -m S13.gate.sky
python -m S13.gate.light
python -m S13.gate.press 4811 4858
python -m S13.gate.press 4858 4886
python -m S13.gate.gold
python -m S13.gate.assemble
python -m Studio.encode cut 4811 4895
```

## 复核

- F4811、4815、4819、4827 四个字组依次由朱红转白，检查边缘有没有吃进灯点。F4834 的停顿与素材相同。
- F4845–4857 人物从墙后显出，发丝和细小远鸟的关系可逐帧看。上方云层不会随头部移动。
- F4858 的红花纹与 F4861 的白花纹在明暗过渡时相互接替。F4867 的平均偏差最高，主要在失焦字脚、肩部与暖光交叠处。
- F4875–4881 人物迅速向上移。手臂轮廓有遮挡，部分转折由前后画格插值。F4884–4885 的细红网点偏暗，F4886 起花纹完全消失，暖光继续衰减。

逐帧复核在 `study/proof.csv`。84 帧全幅平均绝对通道差约为 0.845 / 255，开口区域为 1.110 / 255。这里统计的是编码前的合成与本机原片。
