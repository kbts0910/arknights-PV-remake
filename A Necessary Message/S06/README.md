# 挥剑与雪地脚步

F2147–2481，85.88–99.28 秒，25 fps。[连续视频](../Watch/Movement_2147_2482.mp4) 含音乐和上下边光。相邻镜头共用 22 帧画面，脚步先进入，背景随后被墨迹覆盖。

## 两份 Blender 文件

- [S06.blend](S06.blend) 是 1920 × 1080 分层摄影工程。剑柄和手、衣袖、人物、飘带、短剑、字形、纸片、雪、地面及鞋靴投影分别可见。F2147–2315 还为壁画画材建立了网格和形态键，按位移场反算顶点位置。画布颤动由网格承担，文字独立曝光。
- [Walk.blend](Walk.blend) 是 1920 × 816 的立体步态工程。两脚独立变形，四次接触地面都有定位标记。可旋转视角查看脚踝、鞋底和绑带，查看三维运动和相机轨迹。

## 调整顺序

1. [壁画说明](mural/README.md) 列出四个机位、人物分件、标题和颜料的控制。局部软焦层放在画面之上、遮幅之下。
2. [动作说明](steps/README.md) 记录落脚时序、鞋型、跟拍和冰面映射。调整姿态后需要重新生成鞋靴投影。
3. F2404–2415 将壁画单独散焦，焦点转到脚步。Blender 中这一小段使用 `02 · Background focus` 内的光学处理结果。需要调整背后的画材时先关闭这组。脚本 `focus.py` 用绘制好的壁画重新输出该组。
4. 用下列命令将画材和摄影表重新打包。命令在 `A Necessary Message` 目录执行。已有 Blender 文件如有手工修改，请先另存。

```bat
set "PYTHONPATH=.tools"
python -m S06.focus
"E:\blender\blender.exe" -b --factory-startup --python-exit-code 1 -P Studio\build.py -- S06 2176 2287 2360 2409 2444
python -m Studio.encode cut 2147 2316 2416 2482
python -m Studio.encode part 2147 2316 2416 2482
```

## 差异

桌面播放器的网点和微小扰动逐帧生成，Blender 用网格和透明绘层近似，细笔锋和色阶会有区别。F2316–2326 的白字余像、散开的纸片、脸前的高光，F2406–2415 的黑墨边界与鞋口以及 F2444 脚下雪色，建议以原尺寸审阅。散焦复核图在 [review/pullcheck.jpg](review/pullcheck.jpg)，左栏为复刻成片合成器，右栏为 Blender 试渲。原片对照请看 [完整审阅页](../Watch/Review.html)。

## 第九版的靴面与水迹

保留 `Walk.blend` 的动作与接触顺序。主摄影工程和视频选用[修订后的投影](steps/refined/README.md)。565 条轨保留原关键帧和前后次序，其中 47 张靴面与 23 张冰面水迹换成修订图。原始投影仍在 `steps/layers.json`。

F2422、2444、2463 的鞋尖和倒影已调整。F2419–2420 底边水迹稍深，F2438–2440 后靴轮廓偏差比之前稍大。F2463 靴带的轮廓还比较齐。改动步态后，先重新制作投影，再按修订说明更新 `steps/refined/layers.json`，最后执行上方导出命令。

[复刻成片与本轮 Blender 试渲](review/final_cycles.jpg) 左列为复刻视频，右列为 Cycles 试渲。两列都显示完整画幅。
