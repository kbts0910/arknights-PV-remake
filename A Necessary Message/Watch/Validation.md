# 交付核对　09

本页记录可播放性、时间同步和工程引用。具体美术偏差见[待审清单](Review.md)。

- 原片、复刻、双全景视频分别逐帧解码，共用 F0–5820 时间线。每份均为 5,821 帧，25 fps，视频显示时长 232.84 秒。逐帧显示时间与预期时间的最大差值为 0 秒。
- [章节核对](checks/movement_check.csv) 将 15 份分段视频与复刻成片逐帧对照。缩至 256 × 144 的亮度平面校验值全部一致。该检查用于查找错位或遗漏。
- [对照视频核对](checks/frame_audit.csv) 对上、下两个画幅分别取出 1,920 × 1,080 区域并缩小到 256 × 144。上方与原片、下方与复刻各自的单帧平均亮度绝对差最大均低于 0.46 灰阶。该指标衡量对照视频的二次编码差异。
- [全分辨率抽样](checks/native.csv) 在 20 个位置检查双全景视频。下方的 PNG 从原片与复刻成片分别解码，保留每幅 1920 × 1080 的画面和黑边，不经过对照视频的再次压制。
- 音乐在[七个时点](checks/audit.json)和[全部 32 个内部剪辑点](checks/music_at_cuts.csv)进行 12 kHz 单声道互相关检查。两份输出在这些窗口测得的相对偏移均为 0 ms。AAC 解码尾部含约 13 毫秒填充。
- Edge 的全片与开场页面均已用独立配置测试，覆盖定位、逐帧、循环、上下与左右布局以及片尾。
- [Blender 总剪辑](Timeline.blend) 读取 15 个相对路径的视频和一条 48 kHz 双声道音轨。另验证了[九次抽帧](checks/timeline/proof.csv)。请保留分段视频和 `Score.wav`。

## 20 张全分辨率对照

左边为原片，右边为复刻。点击帧号后可放大到原尺寸。

[F0096](checks/stills/F0096.png)　[F0309](checks/stills/F0309.png)　[F0362](checks/stills/F0362.png)　[F0487](checks/stills/F0487.png)　[F0490](checks/stills/F0490.png)

[F0500](checks/stills/F0500.png)　[F0822](checks/stills/F0822.png)　[F1106](checks/stills/F1106.png)　[F1588](checks/stills/F1588.png)　[F1963](checks/stills/F1963.png)

[F2444](checks/stills/F2444.png)　[F2855](checks/stills/F2855.png)　[F3044](checks/stills/F3044.png)　[F3502](checks/stills/F3502.png)　[F3881](checks/stills/F3881.png)

[F4085](checks/stills/F4085.png)　[F4518](checks/stills/F4518.png)　[F4875](checks/stills/F4875.png)　[F5077](checks/stills/F5077.png)　[F5472](checks/stills/F5472.png)

## 分层和立体工程

已用本机 Blender 5.3 独立重开以下 21 份文件。17 份主工程逐帧覆盖全片，另有 4 份三维研究场景。共计 58,047 个已打包图像数据块，跨工程重复使用的画材按文件分别计数。检查未发现缺失的图像引用。程序化材质可以没有图像。该检查不覆盖所有帧的渲染结果。

| 工程 | 首末帧 | 打包图像 | 摄影机、对象与时间线记录 |
| --- | ---: | ---: | --- |
| [Snowfield.blend](../S01/Snowfield.blend) | 0–499 | 1832 | [检查记录](checks/scenes/Snowfield.json) |
| [S02.blend](../S02/S02.blend) | 500–1096 | 1192 | [检查记录](checks/scenes/S02.json) |
| [S03.blend](../S03/S03.blend) | 1097–1326 | 1272 | [检查记录](checks/scenes/S03.json) |
| [S04.blend](../S04/S04.blend) | 1327–1715 | 1032 | [检查记录](checks/scenes/S04.json) |
| [S05.blend](../S05/S05.blend) | 1716–2146 | 3754 | [检查记录](checks/scenes/S05.json) |
| [S06.blend](../S06/S06.blend) | 2147–2481 | 1159 | [检查记录](checks/scenes/S06.json) |
| [Walk.blend](../S06/Walk.blend) | 2394–2481 | 0 | [检查记录](checks/scenes/Walk.json) |
| [Cord.blend](../S07/Cord.blend) | 2690–2869 | 449 | [检查记录](checks/scenes/Cord.json) |
| [S07.blend](../S07/S07.blend) | 2482–2868 | 5068 | [检查记录](checks/scenes/S07.json) |
| [S08.blend](../S08/S08.blend) | 2869–3282 | 3494 | [检查记录](checks/scenes/S08.json) |
| [S09.blend](../S09/S09.blend) | 3283–3667 | 3532 | [检查记录](checks/scenes/S09.json) |
| [Flock.blend](../S10/Flock.blend) | 3726–3911 | 0 | [检查记录](checks/scenes/Flock.json) |
| [S10.blend](../S10/S10.blend) | 3668–3911 | 4949 | [检查记录](checks/scenes/S10.json) |
| [S11.blend](../S11/S11.blend) | 3912–4117 | 5628 | [检查记录](checks/scenes/S11.json) |
| [S12.blend](../S12/S12.blend) | 4118–4520 | 5440 | [检查记录](checks/scenes/S12.json) |
| [S13a.blend](../S13/S13a.blend) | 4521–4713 | 6094 | [检查记录](checks/scenes/S13a.json) |
| [S13b.blend](../S13/S13b.blend) | 4714–4894 | 4240 | [检查记录](checks/scenes/S13b.json) |
| [S14a.blend](../S14/S14a.blend) | 4895–5113 | 1603 | [检查记录](checks/scenes/S14a.json) |
| [S14b.blend](../S14/S14b.blend) | 5114–5374 | 4699 | [检查记录](checks/scenes/S14b.json) |
| [Valley.blend](../S14/Valley.blend) | 4895–5113 | 23 | [检查记录](checks/scenes/Valley.json) |
| [S15.blend](../S15/S15.blend) | 5375–5820 | 2587 | [检查记录](checks/scenes/S15.json) |
