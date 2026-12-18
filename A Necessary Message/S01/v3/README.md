# A Necessary Message · 雪原 03

本版细化 [官方 EP](https://www.bilibili.com/video/BV16fsf6PEBH/) 开头 0 至 13 秒。成片保持首段 20 秒，25 fps，共 500 帧。帧号从 0 开始，第 325 帧起沿用上一版动画参数。第二版工程、预览及图层数据保存在 v2 目录中。

## 演示

- Full_Comparison.mp4 按相同帧号合成上下双画面，原片在上，新版在下。保留完整的两幅 1920 × 1080 图像，两条标识带在画幅之外。
- Compare.html 由 Edge 本地打开，支持左右或上下排列。按方向键逐帧查看。保留上一级目录的 A Necessary Message.mp4。
- Snowfield_01.mp4 是单独的复刻预览。原片参考音乐来自 guide.m4a。图像使用分层素材合成，播放时无需原片。
- Snowfield.blend 为 Blender 5.3 工程，贴图已打包。使用多层正交摄影与局部网格。Python 预览与 Blender 使用同一批分层数据，透明度、贴图采样、色彩和风动插值有差别。仅抽查 Blender 渲染，整段预览由 Python 和 FFmpeg 输出。手改 Blender 工程请另存，生成器会覆盖同名文件。

## 这次的调整

原片的纸纹、干笔和染色通常连续显示三帧，少数停留两帧或四帧。ink 与 stone 镜头的画材按对应的时间表变换。

- 第一镜从 10 份去掉标题和行者的静态局部笔触样本中分离细纹和中等大小的色块。用原片每次换笔时的 96 × 28 低分辨率颜色分布引导晕染。不同区域分别改变笔触、方向、墨量与干湿程度，底层仍保留山坡全景。pigment.py 中 BODY、PRESSURE、GRAIN、DRIFT 控制底色、墨量、颗粒和笔触位移。已保存色调导引、笔触库以及重建后的颜料层。
- gust.py 单独绘制快速掠过的弧形干笔，以及枯枝和剑刃不规则的墨边。重点查看第 106、172 和 218 帧。
- 第二镜的岩石、石柱与断剑分别改变局部笔触。纸面、树枝和飘带分轨换形，飞白独立于人物移动。重点查看第 259、271 和 277 帧。
- 人物使用 gait3/wind.json 的逐姿势注册结果。领口跟随躯干路径，缩小脚踝抬升和双膝弯曲量，保留接地位置与衣摆变化。

## 本机重建

在 Windows cmd 中执行。已有画材时直接使用下列命令。请保留 v2/scene.json，它保存了未改变的镜头与关键帧。

```bat
cd /d "D:\remake\A Necessary Message\S01"
set "PYTHONPATH=..\.tools"
python assemble.py
python extend.py
python composite.py render
python demo.py
python verify.py
python motion_check.py
python gait3\verify_final.py
"E:\blender\blender.exe" -b --factory-startup --python-exit-code 1 -P build_scene.py
```

如需调整画材，可在 assemble.py 之前执行相应命令。修改第一镜的笔触参数可执行 python pigment.py paint 复用样本，重新测量用 python pigment.py。弧形风痕用 python gust.py，岩石与剑面罩染用 python patina.py，躯干和衣摆用 python gait3\wind.py。直接运行旧版的 prepare.py 或 stride.py 会把工程数据切回旧版。

## 对照检查

review/motion_result.txt 记录视频取样结果。每组三个数字依次代表原片、第二版、第三版。active 是相邻换笔画面的平均绿通道绝对差，motion compensated 先消除估计的镜头移动，blurred 进一步弱化颗粒以检查较大色块的变化。hold 表示同一姿势保持期间相邻帧的差值。第一镜取样左侧雪坡，第二镜取样右侧石柱和剑柄。这些局部统计描述运动强度，不能证明每一笔形状相同。

review/gait3.log 记录归一化后相邻姿势的横向墨色重心跳动，单位为像素。第一镜躯干从 1.36 减到 0.34，衣摆从 1.70 减到 0.67。第二镜躯干从 0.78 减到 0.41，衣摆从 1.91 减到 1.14。

水墨纹理的位置与原片仍有差别。后续可重点校准飞白的起落边缘和石柱暗部的换色。原片与音乐版权归各自权利人所有。
