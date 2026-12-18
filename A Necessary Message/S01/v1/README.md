# A Necessary Message · 01 雪原

本机学习工程。对应 [官方 EP](https://www.bilibili.com/video/BV16fsf6PEBH/) 的 0 至 20 秒，25 fps，帧号从 0 到 499。原始素材、标志与音乐归原权利人所有。

## 查看

- Snowfield_01.mp4 是 Python 分层合成预览，1920 × 1080，画心 1920 × 560。guide.m4a 来自原片开头的参考音轨。
- Compare.html 在 Edge 本地打开，拖动红线对照两边。按左右键逐帧查看，空格播放。保留上一级目录的 A Necessary Message.mp4。
- Snowfield.blend 用 Blender 5.3 打开。默认在第 288 帧，回到 0 是设计中的黑场。采用正交相机，92 张图像已打包。网格和相机之间有深度，侧面和背面没有建模。声音只在预览内。

## 镜头和控制

| 零基帧 | 画面 | 主要控制 |
| --- | --- | --- |
| 0–221 | 黑场、雪原标题和远景行者 | A01 山坡的平移和缩放，A05 光晕，A06 标题，Fade 淡入 |
| 222–351 | 闪白、树枝、缎带、行者、岩石和剑 | B02 至 B06 独立视差，Gust 破墨笔触 |
| 352–407 | 靴子踏雪 | C03 分脚姿势和旋转，C02 脚印，C04 雪粉 |
| 408–499 | 踏雪叠化到风中披风 | D03 披风网格的 Wind 形态键，D04 纸面提亮 |

每个姿势一般保持 3 至 4 帧。改 Blender 时可以在大纲里按前缀搜索对象。需在该姿势的显示范围中编辑。动画曲线控制了显示、变换、材质透明度和形态键。请将手改版本另存，运行生成器会覆盖同名文件。

## 复现

脚本使用本机 E 盘的 Python 和 Blender。在 cmd 中从下面的命令开始。已有贴图时可跳过准备步骤。

```bat
cd /d "D:\remake\A Necessary Message\S01"
set "PYTHONPATH=..\.tools"
python prepare.py
python steps\prepare.py
python coat\prepare.py
```

prepare 脚本从少量原片关键帧取材，按区域生成透明贴图并还原镜头运动。重建预览无需再解析原片。

```bat
python composite.py render
python verify.py
```

生成 Blender 工程之前运行 extend.py，将鞋靴与披风轨道加进前两镜的数据。

```bat
python extend.py
"E:\blender\blender.exe" -b --factory-startup --python-exit-code 1 -P build_scene.py
```

Python 预览和 Blender 由同一批贴图与时间数据构建，但预览不会自动反映对 .blend 的手动编辑。两种渲染的图层混合、边缘和披风网格插值有差异。Blender 仅抽查关键帧，未渲染完整动画。

## 首轮检查

FFmpeg 解码验证了 500 帧和 AAC 音轨。去掉上下黑边后，全段平均 SSIM 为 0.7605，最低是第 429 帧。该指标受纸纹与轻微位置偏差影响，不等同于还原百分比。重点检查 408–455 帧脚步与披风的叠化、风痕、远景行者姿势和第一镜的雪坡光照。全片其余时段尚未制作。
