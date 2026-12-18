# A Necessary Message · 雪原 07

第七版补回 18–20 秒右上方逐次变化的灰蓝墨迹，发梢和附近的干笔继续独立换画。为了让鞋靴和发梢交接顺畅，调整从 17.84 秒开始。第六版的工程、成片及改动前的脚本见 [v6](v6/)。

## 看对比

在 Edge 中打开 [Compare.html](Compare.html)，默认停在 18.00 秒。点「循环 18–20 秒」连续看，点「右上水墨」定位 19.48 秒，点「风痕」定位 19.60 秒。空格暂停，左右方向键逐帧。上下和左右布局均显示完整画幅。请保留上一级文件夹中的 `A Necessary Message.mp4`。

- [Snowfield_01.mp4](Snowfield_01.mp4) 是 1920 × 1080 的独立预览，共 500 帧，25 fps，参考音乐来自 `guide.m4a`。
- [Full_Comparison.mp4](Full_Comparison.mp4) 上方原片、下方复刻，两张完整画面之外另设标签。
- [右上天空](review/SkyInk_07.jpg)、[发梢与风痕](review/Fringe_07.jpg) 和 [鞋靴交接](review/Transition_07.jpg) 均按原片、第六版、第七版排成三列。[纹理检查](review/SkyInk_07_detail.jpg) 对三列统一增强对比度，便于查看浅色墨迹。
- [Snowfield.blend](Snowfield.blend) 是可编辑的 Blender 5.3 正交分层工程，已打包 650 张贴图。[第 487 帧试渲染](check.png) 使用 Cycles，每像素 4 个采样。视频由 Python 与 FFmpeg 直接合成图层，透明边缘与工程渲染略有差异。

## 图层

`D01_Snow_clean` 只负责纸纹和镜头移动。新建的 `D07_SkyInk` 位于纸纹上方，树、衣料、发梢和风痕下方。从第 446 帧起共 18 组墨迹，换画间隔为 3 或 4 帧，最后一组在第 499 帧开始。每组用手工划定的天空区域测量现有画材中的浓淡和色偏，在另制的纸纤维纹理上重建透明墨层。它们不跟随发束弯折，也不把墨块留在发梢后方。

`D03_Cape` 只让衣料网格随风变形。`D05_Locks` 的发束和 `D06_Brush` 的短风痕保留各自的遮罩。第 446、449、452 帧三次换画另外校准了鞋靴的扣带、边缘和褪色，让后方墨迹露出。

## 检查与待审

[逐帧数据](review/wash7.csv) 来自解码后的三份视频，帧号从 0 起算。[复测记录](review/measure7.txt) 含图层检查和换画前后数值。

| 区域 | 原片 | 第六版 | 第七版 |
| --- | ---: | ---: | ---: |
| 18–20 秒右上暗笔平均覆盖 | 8.72% | 2.93% | 8.80% |
| 19.48 秒发梢下方 | 0.06% | 0.00% | 0.00% |
| 19.60 秒弧形风痕出现 | 26.61% | 29.05% | 28.52% |
| 19.72 秒风痕离开 | 0.01% | 0.00% | 0.00% |

右上取画面 x 1370–1839、y 256–515，统计绿通道低于 205 的像素。下方取 x 1281–1343、y 653–786，阈值为 160。该指标只反映指定区域的深浅与出现时机。

- 17.84–18.20 秒的鞋靴边缘仍偏平滑，细扣带与原片的浓淡有差异。
- 19.08 秒最右侧的一点红痕、19.48 秒画幅底部的碎笔尚未补齐。右上淡墨的蓝色比原片弱一些。

## 本机重建

下列 Windows cmd 命令会覆盖同名生成文件。保留画材、原片和用于复测的 `v6/Snowfield_01.mp4`。

```bat
cd /d "D:\remake\A Necessary Message\S01"
set "PYTHONPATH=..\.tools"
set "PYTHONUTF8=1"
python -m coat.separate
python -m coat.wash
python extend.py
python composite.py render
python demo.py
python check7.py > review\measure7.txt
python verify.py > review\v7_verify.txt
"E:\blender\blender.exe" --background --factory-startup --threads 6 --python-exit-code 1 --python build_scene.py -- . 487
```

上一版说明见 [v6/README.md](v6/README.md)。[官方 EP](https://www.bilibili.com/video/BV16fsf6PEBH/) 与音乐版权归各自权利人所有。
