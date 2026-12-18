# 冰原逆光　F4895–5113

[整段预览](../../Watch/Movement_4895_5375.mp4)　·　[第一帧](../../Watch/Review.html#F4895)　·　[分层摄影](../S14a.blend)　·　[立体场景](../Valley.blend)

这 219 帧由跟踪相机、积雪地面、山体、静立人物、风中的肩带和升高的光照组成。人物双脚在冰面同一位置承重。前景掠过画面由相机和地面之间的相对运动产生。

## 用哪个场景

- 在 `S14a.blend` 看正式画面。上方的光、遮幅、空气透视和局部纸纹分开控制。近处冰面越过镜头时，限制投影深度，以免面片在镜头前后翻转。
- 在 `Valley.blend` 的 **XIV · From the ground** 看场景关系。相机沿标定轨迹运动，地面和山脊有纵深。人物有十个分别闭合的浮雕式体块，按立领、衣装、肢体、剑和下摆等轮廓确定厚度。肩带单独扭转。取景器以外的侧面和背面是估计值。
- 选择 **XIV · Relief inspection** 可以检查侧面灰模和剪影转折。该场景与主相机共享几何。展示照明和材质另设，避免正面的明暗掩盖结构。
- [原机位 F4911](../review/relief_4911.png)　·　[标定帧 F4968](../review/relief_4968.png)　·　[临近逆光 F5103](../review/relief_5103.png)　·　[侧面](../review/relief_detail.png)　·　[灰模](../review/relief_clay5045.png)

## 校准与编辑

| 位置 | 用途 |
| --- | --- |
| `optic.py`、`stance.py`、`ranges.py`、`calibration.py`、`bundle.py` | 在 F4968 约束取景。跟踪约 3491 条轨迹。以人物约 1.70 米假定实际尺度，透视焦距以画幅像素计约 2211。单目画面允许多种深度解释 |
| `camera.py`、`ice.py`、`track.py`、`contact.py` | 整理镜头位移、冰面纹理、近处视差和落足点 |
| `rig.py`、`silhouette.py`、`paint.py`、`floor.py`、`traveller.py` | 地面投影和人物蒙版。相机改变以后检查鞋底接触和下摆边缘 |
| `thread.py`、`panoply.py`、`forms.py`、`ribbons.py` | 人物分件、透视轮廓、肩带的摆动和衣摆的破边 |
| `far.py`、`lamps.py`、`develop.py`、`irradiance.py` | 远山、光源、空气透视和光照推移。`intensity.npz` 记录低分辨率的光照分布 |
| `assemble.py`、`player.py` | 写出分层清单，按相机和画材合成。成片使用这些数据，无需在播放时解码片源 |
| `sculpt.py`、`stage.py` | 将轮廓制成带有封边的曲面体，建立有透视关系的摄影机和灰模观察场景 |

在项目的 `A Necessary Message` 目录重建立体场景。命令会覆盖 `Valley.blend`，手工调整请另存。

```bat
set "PYTHONPATH=.tools"
set "PYTHONUTF8=1"
python -m S14.sun.sculpt
"E:\blender\blender.exe" -b --factory-startup --threads 6 --python-exit-code 1 -P S14\sun\stage.py -- 4911 4968 5103 detail clay5045
```

## 建议对照

[早段](study/plate_4911.jpg)　·　[标定帧](study/plate_4968.jpg)　·　[中段](study/plate_5034.jpg)　·　[转入金色长卷](study/plate_5113.jpg)　·　[逐帧测量](study/accuracy.csv)

重点看 F4915–4933 的冰粒、F5077 的暖色鞋缘、F5113 过曝前的山脊。对照图保留了完整画幅。侧视场景只用于检查厚度和遮挡。
