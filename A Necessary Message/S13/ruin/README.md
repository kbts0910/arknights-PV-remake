# 废墟和青铜像

画材取自本机项目内的 `A Necessary Message.mp4`。本段从全片第 4521 帧到第 4810 帧，含首尾，按 25 帧/秒计算共 11.60 秒。画幅 1920 × 1080。第 4811 帧切到城墙，日轮和大字均在本段内结束。

## 查看和加载

| 文件 | 帧段 | 图层数量 | 画材大小 |
| --- | --- | --- | --- |
| [collapse.json](collapse.json) | 4521–4713 | 6094 | 493.245 MiB |
| [overhead.json](overhead.json) | 4714–4810 | 2658 | 217.713 MiB |
| [layers.json](layers.json) | 4521–4810 | 8752 | 710.957 MiB |

合成可选统一清单，或依次使用上、下册。三份清单引用同一批画材。时间均为全片帧号，从零开始计数。图层画材路径以项目文件夹 “A Necessary Message” 为基准。

成片核对图的左右两列都保留完整画幅。左面是原片，右面是分层合成。可点开看大图。

| 起帧 | 秒数 | 内容 | 全景对照 |
| --- | --- | --- | --- |
| 4521 | 180.84 | 铜像与掠火 | [Gilt](review/Gilt.jpg) |
| 4572 | 182.88 | 横锷与落石 | [Shift](review/Shift.jpg) |
| 4582 | 183.28 | 灼红肩甲 | [Red](review/Red.jpg) |
| 4595 | 183.80 | 崩裂石像 | [Cold](review/Cold.jpg) |
| 4619 | 184.76 | 悬空碎片 | [Particles](review/Particles.jpg) |
| 4671 | 186.84 | 落地剑柄 | [Falling](review/Falling.jpg) |
| 4681 | 187.24 | 卷纹残件 | [Iris](review/Iris.jpg) |
| 4693 | 187.72 | 光斑与日轮 | [Eclipse](review/Eclipse.jpg) |
| 4714 | 188.56 | 俯视废墟 | [Rubble](review/Rubble.jpg) |
| 4762 | 190.48 | 同一俯视镜头浮出大字 | [Promise](review/Promise.jpg) |

## 画材与动作

- 上册以本机视频中的局部笔触为画材。先跟踪字形和前后景，再沿铜像眉弓、胡须、铠甲鳞片、举臂、剑锷和悬空石块分别定轮廓。按局部色差恢复透明颜料，单独控制铜面高光、空中飞灰、暖光和冷色光带。[铜像分层](review/Brass.jpg) 和 [第 4550 帧轮廓](review/Forms4550.jpg) 可查看细节。
- 近处旋转的石块分为亮面和暗面。上方小块、下方暖色碎片、背景石阶各有自己的路径。第 4595 帧整场转红，第 4596 帧切入冷青色。见 [石像轮廓](review/Forms4607.jpg)、[碎片分层](review/Suspended.jpg) 和 [近景运动](review/Flights.jpg)。
- THE、EARTH、RIVERS 各自运动。DYNASTIES、FALL、UNDER 随重复行滚动，按可见行独立记录入画和离画位置。SUN 和右侧墨圈分别换色。大字、小字、斜划线分层。可看 [日轮拆分](review/Orbit.jpg) 和 [日轮细部](review/Circle.jpg)。
- 俯视镜头以第 4754 帧为测量基准。对每次曝光采集最多 1500 个表面点，按 18 组表面分别拟合屏幕位移。地面、背后墙体、头部残片和羽片的速度分开计算。以相邻时刻露出的纹理补字下和前景暗石之后的局部区域，再叠加蓝色光带。[地面与轮廓](review/Terrain.jpg)、[运动曲线](review/FlightPaths.jpg)、[分层](review/Buried.jpg) 和 [暗石遮挡前后](review/Passage.jpg) 可用于复核。
- 第 4590、4615、4712、4737、4761、4786、4810 帧完全停格。第 4542、4566、4639、4664、4688 帧维持前一张形体和字形，环境光继续变化。

## 可修改入口

| 控制文件 | 用途 |
| --- | --- |
| [adjustments.json](adjustments.json) | 按镜头、图层名前缀和深度范围微调位置、比例、透明度和角度 |
| [projection.json](projection.json) | 各镜头的二维跟踪矩阵，用于分件定位 |
| [typography.json](typography.json) 与 [type](type) | 每帧各行字形的纵向原点和多个清晰时刻合并的笔画模板 |
| [depth.json](depth.json) | 俯视镜头的时间曲线和每组表面随位置变化的位移参数 |
| [crown.py](crown.py)、[shards.py](shards.py)、[storm.py](storm.py)、[fragments.py](fragments.py) | 上册各分件轮廓、焦外宽度和飞石位置 |
| [depth.py](depth.py)、[bed.py](bed.py)、[fallen.py](fallen.py) | 下册表面划分、投影地面、近景路径、亮片和遮挡次序 |
| [press.py](press.py)、[matter.py](matter.py) | 笔画范围、半透明光层和细碎亮点 |

调整文件每个关键帧依次为全片帧号、水平位移、竖直位移、倍率、透明度倍率、角度。原点在画幅左上，向右和向下为正，角度沿用 OpenCV 约定。中心由 pivot 指定。清单文件中的纵坐标按项目的统一基准减去 256。调整文件使用完整画幅坐标，可直接填屏幕上的位置。

在 “A Necessary Message” 目录运行下列命令。默认只核对文件完整性和停格。末尾加 `--reel collapse` 或 `--reel overhead` 可单独处理某一册。修改一册后，如需同步统一清单，用 `python -B S13\ruin\assembly.py --join`。

| 操作 | 命令 |
| --- | --- |
| 检查当前清单及画材 | `python -B S13\ruin\rebuild.py --check` |
| 从既有清单生成核对图 | `python -B S13\ruin\rebuild.py --review` |
| 应用调整文件并更新清单与核对图 | `python -B S13\ruin\rebuild.py --mix` |
| 从本机素材重新测量并生成全部画材 | `python -B S13\ruin\rebuild.py --all` |

运行脚本会从原有项目目录读取 Studio 和 .tools。全量重建会更新分件画材及测得的投影和字形数据。手工改动这些测量文件时，请保留副本，或仅调用对应分件脚本和混合步骤。调整文件会保留。

## 核对结果

[逐帧数据](review/quality.csv) 以未编码、全画幅 BGR 三通道的平均绝对差衡量明暗与颜色。上册平均为 0.415，下册为 0.660，全段为 0.497，范围为 0–255。平均值最高的是第 4566 帧，数值 0.798。运动项记录绿色通道前后帧绝对差的变化。另附 [短镜运动](review/parallax.csv)、[俯视表面视差](review/depth.csv) 和 [五个测点轨迹](review/motion.csv)。这些数据用于核对当前合成，编码后及 Blender 内插值结果可能略有差异。

## 留待审阅

- 第 4572 帧旧白字与新红字短暂重叠，第 4595 帧闪红。二者按原片时间保留。
- 第 4638–4639 帧观察石块遮过字样时的边缘。第 4689–4691 帧字形和日轮的换色错开，N 附近有交叠。字与铜面重叠处的底色依靠邻近像素和邻帧估计，单独大幅移动字层时可能出现软边或露出局部补色。部分石块只保留入镜时看得到的轮廓，完全移走近景后可见未绘制的遮挡区。
- 第 4762–4764 帧注意字下暗石遮挡和蓝光进入。第 4809 帧底景几乎停住，文字整体向下跳约 29 像素，第 4810 帧保持。第 4738、4762、4787 帧的实测运镜距离接近平常的两倍。背景边缘细纹、焦外碎片和深阴影中的压缩颗粒可能有轻微差异。
