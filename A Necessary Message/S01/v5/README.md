# A Necessary Message · 雪原 05

本版重点为 12 至 14 秒的远景行走。20 秒预览，1920 × 1080，25 fps，500 帧，帧号从 0 算起。第四版的脚本、工程和视频保存在 `v4`。

## 查看动作

在 Edge 打开 [Compare.html](Compare.html)，初始位置为 12.00 秒。点「循环 12–14 秒」重复观看第 300 至 349 帧。空格暂停，左右键逐帧。再点一次关闭循环，跳到区间外也会退出循环。原片与复刻均显示完整画幅。请保留上一级目录中的 `A Necessary Message.mp4`。

- [Full_Comparison.mp4](Full_Comparison.mp4) 为上下双画面。上方是原片，下方是第五版，标题位于各自画幅之外。
- [Snowfield_01.mp4](Snowfield_01.mp4) 为单独预览，画面用 Python 和 FFmpeg 合成，音乐使用 `guide.m4a`。
- [Walk_05.jpg](review/Walk_05.jpg) 将原片、第四版和第五版的同帧局部放大两倍。建议对照 12.96、13.08、13.48、13.60 和 13.96 秒。
- [Snowfield.blend](Snowfield.blend) 为 Blender 5.3 多层正交工程，贴图已打包。抽查渲染了第 337 帧。与独立预览使用同一份图层和时间数据，透明度采样、颗粒和色彩存在差别。

## 本次修正

第四版从第 325 帧撤掉了脚边遮挡，原来每个姿势停留数帧的节奏也切回了逐帧插值。小腿、踝关节和鞋底可以被一路追踪，尤其在 13.32 至 13.84 秒。

- 从第 299 帧的完整姿势开始，按原片的换画时刻同步切换上身、衣摆、雪痕与脚边断笔。第 324 至 326 帧共用一个姿势，跨过 13 秒时不再切换驱动方式。
- 远景中不再绘出连续的腿和靴底。用 `B04_Footbrush` 的短笔、浅灰积雪和留白表现落脚，每次换画分别调整露出的方向、长度、墨量和断笔。第 349 至 351 帧加入两组弧形风痕。
- 这些图层延续至第 361 帧，随原有叠化退场。保留了后续鞋靴特写的动作和时间。第 299 帧以前的分层保持第四版设置。

## 如何核对

[复测记录](review/measure5.txt) 与 [逐帧数据](review/changes5.csv) 按原片、第四版、第五版排列，取导出后视频在同一屏幕位置的相邻帧绿通道绝对差，范围 0 至 255。第 325 至 349 帧中，原片持续保持同一姿势的 17 个帧间隔内，脚边区域的平均变化量分别为 0.265、6.722、0.233。这个数值用于检查停顿时是否还有滑动。换画瞬间，第五版脚边的墨色变化仍比原片弱，尤其部分斜笔更碎、更淡。

## 本机重建

在 Windows cmd 执行。先保留上一级原片、`v4/scene.json`、第四版视频及原有全部画材。以下操作会覆盖同名生成文件，手工改过的工程请先另存。

```bat
cd /d "D:\remake\A Necessary Message\S01"
set "PYTHONPATH=..\.tools"
python adjust5.py
python extend.py
python composite.py render
python demo.py
python check5.py > review\measure5.txt
python verify.py > review\v5_verify.txt
"E:\blender\blender.exe" --background --factory-startup --python-exit-code 1 --python build_scene.py -- . 337
```

在 `adjust5.py` 中，`glimpses` 控制脚边短笔和时序，`winter` 控制衣摆与肩部的干笔，`gust()` 绘制最后一组风雪。前两版的调整说明分别保存在 `v3/README.md` 与 `v4/README.md`。如需更新对照取样，在 `check5.py` 前运行 `python study5.py`。该脚本只为检查读取原片与第四版局部，重建动画不依赖对照取样文件。

[官方 EP](https://www.bilibili.com/video/BV16fsf6PEBH/) 与音乐版权归各自权利人所有。
