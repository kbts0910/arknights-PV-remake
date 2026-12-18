# A Necessary Message · 雪原 06

本版修正 18–20 秒发梢外的色块跟随问题。完整预览为 20 秒，1920 × 1080，25 fps，共 500 帧，从第 0 帧算起。第五版工程、成片及修改前的脚本保存在 `v5`。画材仍使用项目原有目录。

## 看对比

用 Edge 打开 [Compare.html](Compare.html)，起始位置为 18.00 秒。点「循环 18–20 秒」重复观看发梢，也可切换至原有的「循环 12–14 秒」。空格暂停，左右方向键逐帧。跳转到区间外或再次点击同一按钮均可退出循环。原片和复刻各占完整画幅。请保留上一级目录中的 `A Necessary Message.mp4`。

- [Full_Comparison.mp4](Full_Comparison.mp4) 为上下双画面对比，上方原片，下方复刻，标签在画面之外。
- [Snowfield_01.mp4](Snowfield_01.mp4) 是独立复刻预览，使用 Python 和 FFmpeg 合成，参考音乐来自 `guide.m4a`。
- [发梢局部](review/Fringe_06.jpg) 与 [前半段局部](review/Fringe_early_06.jpg) 为同帧裁切，左到右依次是原片、第五版、第六版。
- [Snowfield.blend](Snowfield.blend) 为 Blender 5.3 分层正交工程。贴图已打包，试渲染第 490 帧。工程的低采样预览在透明边缘比视频颗粒更重。

## 分层与时序

上版把发梢、背景纸纹、近旁的扇形干笔放在同一张披风贴图内。镜头复用画材时，附近色块随披风一起变形。18 秒所在姿势始于第 449 帧，即 17.96 秒。为让这组换画完整，从第 449 帧开始分层。

| Blender 图层 | 调整 |
| --- | --- |
| D01_Snow_clean | 雪地按原镜头独立平移，修补发梢后方的全景接缝 |
| D03_Cape | 沿肩部和衣料边界收紧遮罩，网格只驱动衣料 |
| D05_Locks | 17 组发束曲线与逐姿势墨色，发丝间透明 |
| D06_Brush | 10 组独立风痕，按各次换画切换，关闭后可单看发束 |

前两组叠化中的发丝按手工曲线绘制，避开鞋靴底色。其余发束与风痕在各自遮罩内使用项目原片的局部墨色。前两组的细线与原片仍有不同。曲线、轮廓与风痕区域在 `coat/curves.py`，画材生成在 `coat/separate.py`，生成结果在 `coat/separate/`。

## 检查结果

[逐帧数据](review/fringe6.csv) 和 [复测记录](review/measure6.txt) 包含 18–20 秒全部 50 帧。下表取发梢右下侧的小块雪地，横坐标 1281–1343，纵坐标 653–786，统计绿通道低于 160 的像素占比。这个区域用于检查下方弧形风痕的出现与消失。

| 时间 | 观察点 | 原片 | 第五版 | 第六版 |
| --- | --- | ---: | ---: | ---: |
| 19.48 秒 | 发梢露出 | 0.06% | 33.16% | 0.00% |
| 19.60 秒 | 下方风痕出现 | 26.61% | 28.73% | 29.05% |
| 19.72 秒 | 干笔转到肩上方 | 0.01% | 19.19% | 0.00% |

## 本机重建

在 Windows cmd 中执行。保留当前画材与原片，重建会覆盖生成的视频和 Blender 工程。手改的工程请另存。

```bat
cd /d "D:\remake\A Necessary Message\S01"
set "PYTHONPATH=..\.tools"
python -m coat.separate
python extend.py
python composite.py render
python demo.py
python check6.py > review\measure6.txt
python verify.py > review\v6_verify.txt
"E:\blender\blender.exe" --background --factory-startup --python-exit-code 1 --python build_scene.py -- . 490
```

`check6.py` 还会读取 `v5/Snowfield_01.mp4` 进行复测。前一版行走调整与脚边短笔的说明见 `v5/README.md`。[官方 EP](https://www.bilibili.com/video/BV16fsf6PEBH/) 与音乐版权归各自权利人所有。
