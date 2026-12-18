# 素材和使用范围

本项目是围绕《明日方舟》特别映像「莱茵生命：访问」制作的非官方技术研究。原作《明日方舟》相关内容归鹰角网络及相应权利人所有。本项目与官方无隶属关系。下表说明文件从哪里来、在哪一步用到，以及包内实际提供了什么。项目作者没有替第三方授予使用权。

## 许可边界

[MIT](LICENSE) 仅适用于 LBEILC 有权许可的原创程序代码，包括 scripts/、tools/ 和 check_files.py 中的原创实现。工程、模型、贴图、截图、台词、文字记录、字形数据和脚本内嵌的第三方图形、内容均不随代码授予 MIT 许可。请在使用或再分发相关内容前另行核对来源和授权。

## 文件来源

| 内容 | 来源与用途 | 学习版 |
| --- | --- | --- |
| 主工程、开头小样 | Blender 脚本建立的分场景、摄影机、几何、材质、动画和剪辑 | 两份可编辑静音副本。已删除外部字体数据块和音频，保留字形映射 |
| 档案盒与早期参数 | 旧版 RhineLabUI 的部分盒体、品牌矢量、标点、启动和解密参数 | `assets/archive.blend`、`assets/*.json` 等本地化数据。重建可直接读取，只有重新导入曲线才用到旧版源码 |
| 立绘 | 参考所提供的原片，AI 辅助重绘多萝西、缪尔赛思等四张静态画稿 | `assets/film/portraits`，需单独核对角色及画稿的展示和分发范围 |
| 材质 | 纸张、金属、颗粒、磨砂、插图和档案贴图等静态素材 | `assets/film/surfaces` 共 40 张及 `assets` 根目录图像。逐项列在清单内，部分图形复现了原片设计 |
| 分镜与台词 | 参照片源测量和调整的曲线、部门标记、时间点、对白和版面参数 | `assets/film/*.json`、`subtitles.tsv`、`assets/captions.json`、脚本常量。字幕和标志等内容另行核对 |
| 制作过程 | 主会话、字体分支、英文校准的可见文本及反馈截图 | `conversation/`。含 7 张用户提供的局部反馈图，可能含原片局部或复刻画面。删除了本地路径、账号操作及工具记录 |
| 样帧 | 制作版的 Blender 图层、编码前合成图及原片局部比较 | `study/` 内有 8 对渲染图，以及字体、立绘与卷盘三组修改对照。三组对照含原片裁切与旧版画面，分发前需单独核对。相机动画不读取这些图 |
| 片源和声音 | 用户提供的原片及其第一条音轨 | 不附视频、独立音轨、带声工程或四窗成片。使用者自行提供对应素材 |
| 字体 | Novecento Sans Wide、Noto Sans SC、Windows 本机字体及本地生成的变体 | 不附字体二进制文件。局部图形、字形坐标、字标和已经渲染的文字仍可能涉及原设计 |
| 封面与演示 | 旧版网页录屏、MiSans Bold 和本次成片 | 提供封面脚本与布局。旧版录屏和字体不附带 |

## 制作版输入

- 片源位于 `reference/source.mp4`。画面 1920 × 1080，25 fps，7969 帧。第一条 AAC 立体声音轨用于独立视频，工程使用 48 kHz PCM。没有这份输入仍可打开学习工程和运行样帧。
- 设置 `NOVECENTO_DIR`，包含 `Novecentosanswide-Normal.otf`、`-Medium.otf`、`-DemiBold.otf`、`-Bold.otf` 四个字重。`NOTO_SC_VF` 指向 `NotoSansSC-VF.ttf`。字形轮廓校正依赖相同的字形和点序。仅文件名相同不能保证结果相同。
- Windows 制作环境还读取 `arial.ttf`、`arialbd.ttf`、`ariblk.ttf`、`times.ttf`、`georgia.ttf`、`segoeui.ttf`、`msyh.ttc`、`impact.ttf`。四窗说明另使用 `consola.ttf` 与 `consolab.ttf`。`assets/private/` 中的 Visit 与 Section 系列由制作脚本生成。
- 如需重做上一期封面，`RHINE_UI` 指向旧工程。`scripts/show/cover-assets.mjs` 读取 `video/update-film/public/footage/current-boot.mp4` 和 `fonts/MiSans-Bold.woff2`。此步骤不属于主片渲染。
- Python 依赖列于 `requirements.txt`。Blender 有独立的 Python，四窗扩展另装。各依赖、运行时、字体和工具均保留各自的使用条件。

## 分发前的检查

一旦重新打包本地字体、载入参考视频或从脚本重建，工程内容就与学习版不同。请勿把制作工作目录、带有历史的旧仓库、未审阅会话或本地副本直接公开。
