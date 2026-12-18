# 彩色近景 · F1327–1476

源为本项目的 `A Necessary Message.mp4`。全局帧号从 0 开始，25 fps，片段覆盖 53.08 秒至 59.08 秒前的 150 帧。交给总合成的文件是 `layers.json` 和 `art/`。每张贴图保留直通透明度，姿态按全局帧号记录。原始画布为 1920 × 1080，画布左上角写成 (0, −256)。

## 审看

`review/proof_*.jpg` 是常规抽帧，`review/timing_*.jpg` 补充文字扫入、扫退和初始睁眼。每行左侧为原片全景，右侧为复刻全景。文件名中的帧号指本页最后一行。单看纹样、分件轮廓和字形，可依次查看 `twig_master.jpg`、`regions.jpg` 和 `master_overlay.jpg`。

## 分层与修改

| 层名前缀 | 画面 | 修改位置 |
| --- | --- | --- |
| P00–P06 | 冷色底、暖纸、远景、红绸、蓝线与垂发 | `pigments.py`、`forms.py`、`body.py` |
| P07–P18 | 双角、衣领、胸针、手、脸、睫毛、两侧头发与亮边 | `forms.py` 的曲线、`art.py` 的进镜焦距、`body.py` 的分件位移和眼睑 |
| P19 | 斜向暖光、心形花瓣、右袖下方小光片 | `shine.py`、`front.py` |
| P20–P22 | 左右白色纹样、压暗的冷色反射 | `twig.py`、`inscription.py` |
| P23 | ONE、BLADE、THE、EARTH 四组大字 | `vector.py` 的字形曲线、`typeset.py` 的横向位移、`inscription.py` 的扫墨、散焦、颗粒 |
| P26、P30 | 小字、上下黑边辉光 | `caption.py`、`front.py` |

镜头以 F1412 为配准参考，分别测量眼、手、衣饰和发丝的偏移。大部分主体细节与整体拉镜保持同步，因此局部偏移保留在测得的亚像素范围。F1343、1368、1392、1417、1441、1465 保留源片的重复曝光。正文入场按各字实际时序处理，EARTH 最早在 F1429 扫过脸侧。

`review/clean.png` 是去除文字、飞花和局部亮斑后的绘制底稿。底稿以 F1412 的 (−96, 64) 为起点，大小 2112 × 1024，供分件和邻镜标定。所有成片图层均取自 `art/`，可单独调整位置、缩放、透明度和时间。改动脚本再重建会重写相应的 PNG 和 JSON，请先保留手调版本。

## 重建与核验

在 Windows 的 cmd 下执行，生成时使用项目内的 Python 依赖和本地源片。

```bat
cd /d "D:\remake" && cd "A Necessary Message"
set "PYTHONPATH=.tools"
set "PYTHONUTF8=1"
python S04\portrait\build.py --check --full
```

只需用现有分组数据重新组装并输出对照图时运行 `python S04\portrait\build.py --resume check --check`。从字形开始修改时，可用 `--resume vector`，保留此前的测量。逐帧误差记录在 `review/audit.csv`，以活动画幅的 BGR 平均绝对误差和指定局部统计为主。上下黑边另计。文件校验值在 `review/art.sha256`。

## 待审细节

- F1327–1329 的睁眼包含短时散焦。原画隐藏处和发丝边缘依靠多帧补色，细部可能稍软。
- F1354–1358、F1429–1434 留意深色文字扫入时的冷色压暗、细小反光与发梢交叠。
- F1385–1405、F1459–1476 的颗粒消退和左右纹样采用固定种子的重新布点。单颗粒位置、局部软焦过渡和红绸上的反光会与源片有差异。

## 分批计算

长连接不稳定时可将逐帧检查分为四段，每段结束会保存前段统计和最后一帧的运动参考。以下命令按顺序在同一项目目录下运行。图层或素材变更后需从第一条重算。

```bat
python S04\portrait\audit.py --full --end 1357
python S04\portrait\audit.py --full --continue --end 1397
python S04\portrait\audit.py --full --continue --end 1435
python S04\portrait\audit.py --full --continue --end 1476
```

## 本次核验记录

共 533 条图层、4553 个关键帧，`art/` 的 533 张贴图均已校验。对照图共 12 页，覆盖 36 个不同帧。用本目录的预览合成器逐帧比对，150 帧活动画幅 BGR 平均绝对误差为 4.80 个灰阶，最高单帧为 F1471 的 6.53。脸部矩形区域平均值为 3.14，左侧纹样区域为 10.34。误差以 0 至 255 的通道数值计。景物、文字及其重叠区域均计入。最终视频的颜色变换和压缩可能改变这些数值。
