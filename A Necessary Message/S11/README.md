# 举火铜像与城墙

[独立视频](../Watch/Movement_3912_4118.mp4) 为 02:36.480 至 02:44.720 的 206 帧。铜像在近景与远景之间保持仰视角，末尾画面从墙体横移到举火迎光的剪影。

- [S11.blend](S11.blend) 保留 1920 × 1080 的相机和 F3912–4117 的图层动画。切换到相机后可拖动时间线检查。
- [beacon](beacon/README.md) 说明如何修改近景、远景、城楼、人物、云和反光。微调视差在 `beacon/camera.json` 完成，两次叠化的时序可在 `beacon/dissolve.json` 单独修改。
- [审阅页](../Watch/Review.html) 支持左右或上下全景显示及逐帧回看。两段叠化分别在 F4008–4017 和 F4081–4087，入场时上一镜仍在运动。
- 请留意 F4067–4080 手指与墙顶相接的暗边、F4085–4087 右侧失焦红灯、F4091–4096 人群的快速横移和 F4115–4118 火纹退场。部分墙角由后续露出的细节反推，密集剪影按小组运动。

## 叠化灯光修订

F4081–4087 还会读取 [lamp/layers.json](beacon/lamp/layers.json) 中的 17 个灯光分件。修正了 F4083–4084 灯芯偏绿、F4085–4087 边缘过软和右侧塔底反光偏暗的问题。[灯芯对照](beacon/lamp/Windows.jpg)与[塔底对照](beacon/lamp/Shaft.jpg)从左至右为原片、初版、修订版。复算灯光使用 `python S11\beacon\lamp.py`。两套清单保持分开，视频和 Blender 工程按深度合成。

## 从已有分件导出

在 `A Necessary Message` 目录执行。下面的命令会更新同名分段和打包工程。手工修改过的 Blender 文件请另存。

```bat
set "PYTHONPATH=.tools"
set "PYTHONUTF8=1"
python -m Studio.encode cut 3912 4118
python -m Studio.encode part 3912 4118
"E:\blender\blender.exe" -b --factory-startup --python-exit-code 1 -P Studio\build.py -- S11
```
