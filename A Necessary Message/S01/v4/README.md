# A Necessary Message · 雪原 04

本次集中修改 [官方 EP](https://www.bilibili.com/video/BV16fsf6PEBH/) 开头的剑、树与远景行者。整段预览长 20 秒，25 fps，共 500 帧，帧号从 0 算起。第 325 帧（13.00 秒）起沿用第三版的动作和画材。第三版成片、工程和图层数据保存在 `v3`。

## 看对比

- 用 Edge 打开 [Compare.html](Compare.html)。原片与复刻各占一个完整画幅，可选上下或左右排列。空格播放或暂停，方向键逐帧。首次打开停在剑柄清晰的第 87 帧。请保留上一级目录的 `A Necessary Message.mp4`。
- [Full_Comparison.mp4](Full_Comparison.mp4) 上方是原片，下方是第四版，两幅画面均为 1920 × 1080。两条标识带在画面之外。
- [Snowfield_01.mp4](Snowfield_01.mp4) 是独立预览，使用 `guide.m4a` 参考音乐。播放无需原片。
- [Snowfield.blend](Snowfield.blend) 是 Blender 5.3 分层正交工程，贴图已打包。整段预览通过 Python 和 FFmpeg 合成，Blender 读取同一份图层与关键帧数据，单独抽查渲染。两者在透明度、颜色和贴图采样上有差别。

| 对比页跳转 | 观察点 |
| --- | --- |
| 03.48 秒 · 剑柄 | 检查剑柄、护手和剑刃。前进至 3.84 秒和 3.96 秒观察风雪遮挡。 |
| 04.72 秒 · 树距 | 检查人物身前的留白，树干应与人物分离。 |
| 06.08 秒 · 树根 | 看树根落点与斜干走势，回看 5.96 秒的剑身断笔。 |
| 10.00 秒 · 行走 | 看 10.24 秒的脚尖、10.96 秒的衣摆、12.60 秒的风痕，并对照 13 秒前后。 |

另备两张两倍放大的局部检查图，均从视频解码，左到右依次为原片、第三版、第四版。查看 [剑与雪](review/Hilt_04.jpg) 或 [衣摆与落脚](review/Walk_04.jpg)。[人树间距样张](review/tree4.jpg) 列序相同，为便于定位轮廓，对淡入段提亮并转为灰度。

## 修改记录

- 旧雪坡底图的镜像延展带入了成对的折线，跟着镜头平移。第四版清掉这组折线和两笔重复风痕。剑左侧另一条细淡竖痕在原片中也可见，予以保留。
- 第三版的剑取自遮挡较重的一帧。现在用独立笔画构造剑刃、剑脊、护手、握柄和柄首。第 81 至 165 帧的换笔时刻沿剑轴每 8 像素取一段墨量，共 11 段，控制局部断笔。剑形和雪粒由程序绘制。部分瞬间的剑柄仍比原片连续。
- 保留第一镜人物横向运动，按每次换笔的树根位置和比例配准四组树干笔画。细枝与树右侧的线条独立变化。
- 第二镜在原来双腿反向运动学的基础上，按 30 个姿势分别给肩、衣摆、脚边加上干笔与雪。鞋边的墨点跟随两只脚的关键帧。人物整体最多下移 3.5 像素，到 13 秒恢复原轨迹。脚部露出的形状和原片仍有差别。

## 测量口径

[复测记录](review/measure4.txt) 依次列出原片、第三版、第四版。取 1920 × 1080 画面中人物上半身与披风的墨色重心，并将斜树干中心线折算到同一高度。gap 是各采样帧水平间距的中位数，MAE 是逐样本对照原片后绝对差的平均值，单位均为像素。采样时刻见 `spacing/getdata.py`。树未进入画面时不作估计。

| 采样范围 | 原片间距 | 第三版间距 | 第四版间距 |
| --- | ---: | ---: | ---: |
| 93 到 117 帧 | 88.49 | 61.84 | 86.64 |
| 118 到 150 帧 | 94.12 | 74.16 | 94.04 |
| 151 到 217 帧 | 99.01 | 93.37 | 97.78 |

第 93 至 218 帧采样的平均绝对误差从 15.25 降至 5.52 像素。blade、grip 和 guard 记录剑轴和护手附近暗像素的覆盖情况。figure、lower、heel 和 edge 用来观察人物区域的墨量与明暗变化。这些数值会受雪和风痕影响，只用作局部检查。

## 本机重建

保留现有画材、`v3/scene.json`、`spacing`、`edge`、`bleed` 和上一级原片。以下命令在 Windows cmd 中执行，会覆盖当前同名生成文件。手改过的 Blender 工程请先另存。

```bat
cd /d "D:\remake\A Necessary Message\S01"
set "PYTHONPATH=..\.tools"
python bleed\paint.py
python adjust4.py
python extend.py
python composite.py render
python demo.py
python check4.py > review\measure4.txt
python detail4.py
python verify.py > review\v4_verify.txt
"E:\blender\blender.exe" --background --factory-startup --python-exit-code 1 --python build_scene.py -- . 118
```

`bleed/paint.py` 复用 `bleed/study.npz` 中的局部分析样本。需重新取样时先运行 `python bleed\inspect_clips.py`。剑轴的墨量与间距测量复用 `spacing/*.npy`，由 `python spacing\getdata.py` 更新。调整剑形、树干和遮挡强度见 `adjust4.py`，调整脚下雪痕见 `bleed/paint.py`。第三版场景生成器 `assemble.py` 会覆盖 `scene.json`，第四版请使用以上命令。

原片与音乐版权归各自权利人所有。
