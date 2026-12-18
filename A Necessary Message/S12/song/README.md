# S12 · 双人全景与歌词

本目录负责 **F4328–4520**，共 193 帧。项目用 25 fps，帧号从 0 起计。这一段从 173.12 秒开始，180.84 秒切入 S13。画幅是完整的 1920 × 1080。

## 先看哪里

- `review/handoff.jpg` 放在一起展示 F4326–4329。左侧是原片全景，右侧是工程全景。F4327 仍属于前一段 `S12/fire`，其中的 10 个字形、墨线与细字层来自这里的 `lead.json`。
- `review/proof*.jpg` 系列用同样的左右顺序展示双全景。文件名取每页第一帧的帧号，每张图下方标有实际帧号。例子见 `review/proof4328.jpg`。
- `review/proof.csv` 记录逐帧检查。MAE 和 RMSE 按整幅 8 位 BGR 像素计算。tile 列为缩到 120 × 68 后的绝对误差分位数，borders 列为上下各 12 行的平均绝对误差。末两列分别是原片、复刻相对各自上一帧的平均绝对变化量。数值只辅助定位差异。
- `review` 里另有制作时的局部取样、遮罩、旧方案和误差图。这些工作图只供定位，用 `handoff` 和 `proof` 复核正式图层。

## 正式合成

`Studio/edit.py` 在 `4328 <= n < 4521` 读取 `S12/song/layers.json` 及其引用的 `art` 透明图层。清单含 3115 条轨道，每一帧有 28–131 条处于时间范围内。图层按 z 从小到大混合。关键帧依次记录全局帧号、x、y、等比缩放、不透明度、角度。路径脚本按原生画面坐标绘制，`art.py` 写出清单时从 y 减去 256，`Studio.layers` 在全画幅合成时加回 256。

这是基于用户提供视频和已有绘画素材的分层重建。制作阶段从多帧可见区域配准、拼接和修补底画，拟合镜头、局部颜色、焦距变化与字形墨量。正式播放只需要成品清单、图层和 Studio 合成代码。场景采用平面分层，遮挡处根据邻近时刻和手绘轮廓补足，未建立可自由转动视角的三维场景。

| 全局帧段 | 内容 | 调整入口 |
| --- | --- | --- |
| 4328–4375 | 近景横移、举手、飞灰、竖排黑字 | `sweep.json`、`glints.json`、`strife_first.json`、`strife_last.json` |
| 4376–4378 | 两个取景叠化，黑字退场、白字进入 | `strife_bridge.json`、`march.json`、`veil.json`、`peace.json` |
| 4379–4416 | 侧身人物、白色大字、细字与刃光 | `march.json`、`peace.json`、`snow.json` |
| 4417–4501 | 快速拉远、双人远景、左右网点花纹、橙色歌词 | `wide.json`、`snow.json`、`tide.json`、`chorus_1.json` 至 `chorus_4.json` |
| 4502–4517 | 中央剑饰、橙字和两次银白闪字 | `chorus_5.json`、`spine.json` |
| 4518–4520 | 焦外变化与炭墨飞散 | `disperse.json`、`wide.json`、`tide.json` |

## 修改工程

- `rig.py` 与 `camera.csv` 对应三个取景。A 使用 3136 × 1264 的近景底画，B 和 C 共用 3144 × 2112 的远景底画。人物和背景的轮廓主要在 `pan_art.py`、`twin.py`。部分校准脚本依赖 `review` 中的中间图和测量结果。
- `snow.py` 单独重画肩膀折边，把亮片从衣纹中分开。`tide.py` 控制蓝布、下摆反光、云层和飘雪。`gust(n)` 在 `dust.py` 中定义。`snow.json` 和 `tide.json` 已包含沿用的旧轨道，重新合成时无需叠加 `air.json` 或 `wind.json`。
- `ink.py`、`engrave.py` 控制歌词、闪字和两侧刻纹。`spine.py` 把中央剑饰拆成六组。`disperse.py` 在末三帧接管字、剑和边饰，`validate.py` 会跳过对应的旧版清晰刻纹。
- `diffuse.py` 测量文字下方的低频照明，按 120 × 68 网格估计温度和亮度，结果分在 `window.json`、`middle.json`、`first.json` 和 `sun.json`。这四份清单位于字形与人物之间，z 值为 12.96。
- `lens.py` 的 HOLD 指定七个停格，分别是 F4346、4371、4395、4419、4444、4468 和 4493。合并清单时让所有活动层的状态与前一帧一致。
- 正式轨道来源见 `validate.py` 的 FINAL。修改相应的分组清单或素材后再合并。直接编辑 `layers.json` 的改动会在合并时被覆盖。F4327 的 `lead.json` 另由前段使用，合并本目录不会改动前段。

在 Windows 的 cmd 中运行以下命令。第一条 Python 命令用已有分组清单重新合并，随后快速检查每条轨道、有效帧范围和停格。

```bat
cd /d "D:\remake\A Necessary Message"
set "PYTHONPATH=.tools"
set "PYTHONUTF8=1"
python -B -u S12\song\validate.py build
python -B -u S12\song\check.py inspect
```

逐帧比对会读取项目根目录的 `A Necessary Message.mp4`，同时检查和上一段的衔接，并重新生成 `review/proof.csv` 和双全景图。

```bat
python -B -u S12\song\check.py proof
```

## 保留给审阅的差异

- F4376–4378 的明暗叠化很短，袖口高光、白边与背景交叠的厚度仍有差异。
- F4417–4422 是快速变焦。网点边缘的旋转模糊和布料的失焦程度只能近似。
- F4440–4502 上沿亮云、肩侧碎雪和下摆光带已独立运动，局部形状与颜色仍会偏离原片。
- F4503、4505 为银色闪字。细小墨点、剑饰与橙字的互相遮挡值得逐帧看。
- F4518–4520 改用分区炭墨印版。散墨密度、轮廓和局部柔焦与原片有差异。
