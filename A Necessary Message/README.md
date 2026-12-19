# A Necessary Message　复刻工作版 10

[修订版全片](Watch/Remake_10.mp4)　·　[五处修改对照，39 秒](Watch/Changes_10.mp4)

对照片从左至右为原片、复刻 09、修订 10。上排显示画面，下排放大局部。时间标签对应原片时间。

| 对照片起点 | 原片时间 | 检查内容 |
| --- | --- | --- |
| 0 秒 | 2–9 秒 | 字标两端的雪地残影与淡出 |
| 7 秒 | 25–31 秒 | 标题花纹的横向传波与中央剑的位置 |
| 13 秒 | 31–38 秒 | 燃烧转场、红绸转折与光影变化 |
| 20 秒 | 38–43 秒 | 暗底上的红绸边缘和白色雪点 |
| 25 秒 | 95–100 秒 | 靴底接触及两侧雪地的横向移动 |
| 30 秒 | 106–115 秒 | 绸结、褶皱与高光移动 |

在本目录中运行以下命令可重新生成 10 版。需要本机的原片、09 版成片、分层素材和 `Watch/cuts` 下的未改动分段。第一步从原片计算两段红绸的低分辨率光照数据。新分段放在 `Session08/cache/revision10` 下。

```powershell
python -m Studio.silklight
python -m Studio.revision render
python -m Studio.revision join
python -m Studio.revision compare
```

## 09 版交付与审片

以下双全景审片、原分段和 Blender 总剪辑仍对应 09 版。

[全分辨率对照图与交付核对](Watch/Validation.md)

[双全景审片](Watch/Review.html)　·　[复刻成片](Watch/Remake.mp4)　·　[上下对照视频](Watch/Full_Comparison.mp4)　·　[审阅清单](Watch/Review.md)　·　[Blender 总剪辑](Watch/Timeline.blend)

25 fps，1920 × 1080，首帧 F0，末帧 F5820，视频长 232.84 秒。F5625 起为黑场及片源尾卡。全景对照将原片放在上方，复刻放在下方。两个 72 像素的标签栏均在画面外。

## 审片

用本机 Edge 打开 `Watch/Review.html`，默认停在 18 秒。空格播放或暂停，左右键逐帧，G 输入帧号后回车，L 循环当前镜头，N 看下一处待审帧。两幅全景使用同一个视频时钟。顶部可跳转到剑与飞墨、右上水墨、发梢与转场等位置。时间码为分、秒、帧。

## 章节

| 分层说明 | 全局帧 | 完整分段 | 定位到原片与复刻 |
| --- | --- | --- | --- |
| [S01](./S01/README.md) | 0–499 | [雪原、剑与行走](Watch/../S01/Snowfield_01.mp4) | [F0](Watch/Review.html#F0) |
| [S02](./S02/README.md) | 500–1096 | [风、鸦群与卷轴](Watch/Movement_0500_1097.mp4) | [F500](Watch/Review.html#F500) |
| [S03](./S03/README.md) | 1097–1326 | [墓园与斜旗](Watch/Movement_1097_1327.mp4) | [F1097](Watch/Review.html#F1097) |
| [S04](./S04/README.md) | 1327–1715 | [彩色近景与展开画幅](Watch/Movement_1327_1716.mp4) | [F1327](Watch/Review.html#F1327) |
| [S05](./S05/README.md) | 1716–2146 | [军旗与棋局](Watch/Movement_1716_2147.mp4) | [F1716](Watch/Review.html#F1716) |
| [S06](./S06/README.md) | 2147–2481 | [挥剑与雪地脚步](Watch/Movement_2147_2482.mp4) | [F2147](Watch/Review.html#F2147) |
| [S07](./S07/README.md) | 2482–2868 | [回望、旗阵与红绸](Watch/Movement_2482_2869.mp4) | [F2482](Watch/Review.html#F2482) |
| [S08](./S08/README.md) | 2869–3282 | [营地来信](Watch/Movement_2869_3283.mp4) | [F2869](Watch/Review.html#F2869) |
| [S09](./S09/README.md) | 3283–3667 | [雨滴、行军与誓言](Watch/Movement_3283_3668.mp4) | [F3283](Watch/Review.html#F3283) |
| [S10](./S10/README.md) | 3668–3911 | [云海与群鸦](Watch/Movement_3668_3912.mp4) | [F3668](Watch/Review.html#F3668) |
| [S11](./S11/README.md) | 3912–4117 | [举火铜像与城墙](Watch/Movement_3912_4118.mp4) | [F3912](Watch/Review.html#F3912) |
| [S12](./S12/README.md) | 4118–4520 | [回望、攻城与歌声](Watch/Movement_4118_4521.mp4) | [F4118](Watch/Review.html#F4118) |
| [S13](./S13/README.md) | 4521–4894 | [废墟、城门与渡鸦](Watch/Movement_4521_4895.mp4) | [F4521](Watch/Review.html#F4521) |
| [S14](./S14/README.md) | 4895–5374 | [冰原、金色长卷与面部](Watch/Movement_4895_5375.mp4) | [F4895](Watch/Review.html#F4895) |
| [S15](./S15/README.md) | 5375–5820 | [落日与片尾](Watch/Movement_5375_5821.mp4) | [F5375](Watch/Review.html#F5375) |

## 工程结构

总剪辑按相对路径引用第一章预览、后续 14 份 Movement 视频和 Score.wav。音乐从本地片源解码，48 kHz 双声道。移动项目时保留目录结构。需要改动单层画材，请进入对应章节。第十三、十四章各拆成两份主工程。

- [步态和鞋靴](S06/Walk.blend)、[红绸](S07/Cord.blend)、[鸟群](S10/Flock.blend)、[冰原空间](S14/Valley.blend) 是可单独检查的立体场景。
- 画面结合三维投影、分层画材和程序化笔触。部分轮廓、贴图、颜色及曝光时序取自本地原片。人物主要采用分层造型，冰原场景背面及厚度为单视角估计。
- 正式复刻视频用离线脚本合成，直接调整 Blender 对象不会同步到脚本。Cycles 渲染透明叠层、火边、颗粒、网格和景深时会有差异。总剪辑引用已合成的分段，适合检查节奏和接缝。

## 本机重出

在 Windows cmd 中使用当前画材。命令会覆盖同名输出，手工修改的文件请提前另存。例子重出第二章并刷新整片和审阅视频。

```bat
cd /d "D:\remake\A Necessary Message"
set "PYTHONPATH=.tools"
set "PYTHONUTF8=1"
python -m Studio.master section 2
python -m Studio.delivery
```

重出分层工程的方法在各章说明内。前 20 秒可用 [Compare.html](S01/Compare.html) 单独循环。视频检查数据见 [逐帧统计](Watch/checks/frame_audit.csv) 和 [音画核对](Watch/checks/audit.json)。[总剪辑抽查](Watch/checks/timeline/proof.jpg) 的左列为成片，右列为总剪辑输出。原片与音乐归各自权利人所有，本工程用于本地复刻研究。

## 本地备份核对

[主要交付文件的 SHA-256 清单](Watch/checks/inventory.csv) 覆盖复刻视频、原片、分段、工程入口、说明和全尺寸抽帧。清单不包括分层脚本和全部分件，移动或备份时请保留整个项目文件夹。在项目目录执行 `python -m Studio.inventory` 核对现有清单。
