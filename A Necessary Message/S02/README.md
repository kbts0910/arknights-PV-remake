# 风、鸦群与卷轴

全局 F500–1096，对应 20.00–43.88 秒，25 fps。打开 `S02.blend` 后用时间线标记跳转。连续成片在 `../Watch/Movement_0500_1097.mp4`。前一镜见 `../S01/README.md`。

| 全局范围 | 内容 | 调整位置 |
| --- | --- | --- |
| F500–604 | 风痕、头发、披风和上方墨迹 | [披风说明](cape/README.md) |
| F605–745 | 纸张、活动遮幅、鸟群和双层片名 | [渡鸦说明](raven/README.md)、`raven/register.py` |
| F746–844 | 右下点火，片名随纸张烧开 | `verse/fire.py`、`verse/player.py`、`raven/register.py` |
| F845–1096 | 红绸、行列、印痕和歌词上卷 | `verse/knots.py`、`verse/relax.py`、`verse/typeset.py` |

## 改动方法

Blender 的相机正交投影，1 个单位对应 100 像素。画材已经打包。每层的透明度在该材质的 Opacity 节点，显示时段由对象的可见性关键帧控制。绸带用网格形态键控制。纸张烧蚀的边界由点火时刻图和进度节点共同控制。

离线成片按 `Studio/edit.py` 切换镜头。点火层使用一个连续的燃烧时序场，火边与焦痕可以分别修改。卷轴的底图、绸带形变、印字、飞灰和雾分别合成。渲染成片时读取各段已生成的画材。改动 Blender 中的物件会影响该文件的渲染，离线视频需要改相应脚本或画材再导出。两个渲染器的半透明边缘、飞灰及曲面插值有差别。

从磁盘上的分层素材导出本段，工作位置为项目内的 `A Necessary Message` 文件夹。

```bat
set "PYTHONPATH=.tools"
python -m Studio.encode cut 500 605 746 845 1097
python -m Studio.encode part 500 605 746 845 1097
```

重新制作卷轴画材时，依赖顺序为 atlas、fire、knots、dye、relax、paint、letters、typeset、print、grain、mist。模块名加前缀 `S02.verse.` 后通过 Python 的 `-m` 执行。重烘 Blender 辅助贴图可运行 `python -m Studio.prepare burn cloth`。前后两段共用了一小部分画材，保留 `S03` 里的干笔遮罩和 `Studio` 即可。

## 复核位置

- F499–502，观察发梢与右上方墨迹的间距。F524、543 发丝跨过树干的部分按相邻轮廓补齐。
- F627–710，留意鸟群数量、前后景虚焦和字边飞白。暗部纸纹的位置与原片有差别。
- F746–845，核对火边宽度和最后一片纸消失的时机。火星轨迹为重绘。
- F996–1096，检查红绸折角遮挡歌词及墨雾变化。下一段的干笔换景会继续使用本段末尾的印版。

## 第九版的衔接和焦边

- 末帧的发束、独立天空层和右侧衣片在 F500–501 维持上一姿势，F502 换画。若修改 S01 收尾，在完成 S02 的披风分层后运行 `python -m S02.cape.handoff`，再重出两段。
- F746–844 的点火时序仍由 `ignition.npy` 决定。在 [ember/trace.py](verse/ember/trace.py) 中，沿移动焦边把黑炭、火星和局部校正的作用范围拆成三个标量。95 张半分辨率控制图仅保留靠近焦边的数值。F757、782、806 和 831 与各自上一帧共用曝光。
- 如要重新量取火边，先执行 `python -m S02.verse.ember.trace measure`，再执行 `python -m Studio.prepare burn` 生成 Blender 的透明画材。离线合成器读取 `traces` 和独立的片名、印花、光照、红绸及纸面素材。重出本段用 `python -m Studio.master section 2`。
- [F810](verse/ember/plate_810.jpg)、[F822](verse/ember/plate_822.jpg)、[F829](verse/ember/plate_829.jpg) 自上而下放原片、调整前和调整后。F822 的画心平均通道差由 23.76 降到 18.03，F829 由 19.66 降到 13.65。两侧纹样比原片浅，火星的数量和落点仍有区别。

[复刻成片与本轮 Blender 试渲](review/final_cycles.jpg) 左列为复刻视频，右列为 Cycles 试渲。两列都显示完整画幅。

## 第十一版的片名对位和纸色

- F625–844 的纹样、剑和两行字标仍使用 `raven/layers.json` 的画材、关键帧和停格。`python -m S02.raven.register field` 逐帧比较原片与复刻的墨线和白字，求出平滑位移场：纹样与剑一组，字标一组，每 8 像素一个采样，限幅 14 像素，写入 `raven/register.npz`。第十版的整体风场 `raven/wind.py` 已移除，原文件见提交 `6e543eb`。第十二版起字标不再使用位移场，纹样的位移改为慢速起伏，见下节。
- `python -m S02.raven.register paper` 在去掉剑、字和焦边后的未烧底纸上，按 12 像素网格量取原片和复刻的纸色，写入 `raven/exposure.npz`。合成时只把接近纸色的像素移向原片纸色，暗于墨色的笔画不动。原片点火后底纸从约 177 级提亮到 220 级，第十版停在 197 级左右。
- 原片火线前方的纹样随燃烧变深。点火前同一区域两版相差不到 3 级，F795–828 时距火线 100 像素内原片深约 25%，400 像素外基本一致。`verse/player.py` 的 `ignite()` 按到火线的距离压暗笔画，自 F765 起在 24 帧内加满，纸面和白字不受影响。
- 两份 npz 都不进仓库，重出前先运行 `python -m S02.raven.register`。

## 第十二版的字标和纹样起伏

- 两行字标 R21 按 `raven/layers.json` 原样绘制，只有推镜缩放和虚实变化，不再经过位移场。第十一版的字标随逐帧量得的位移场变形，整体逐帧抖动约 0.4 像素，G 的横笔和尾部会时多时少。第十二版为 0.10 像素，原片为 0.12。
- 纹样 R06 和剑 R07 的每张点画画材都带一份随机弯曲。`python -m S02.raven.register field` 先求每张画材回到 `raven/review/density.jpg` 静止形状的位移，再求原片纹样相对同一静止形状的位移。后者在时间上按 2 帧高斯合并，只留慢速起伏。两者合成后写入 `raven/register.npz`，每 8 像素一个采样，限幅 14 像素，F625 起 15 帧内渐入。量测原片时去掉字、鸟、焦边及其周围的区域。
- 纸色 `raven/exposure.npz` 和火线前纹样的加深与第十一版相同。
