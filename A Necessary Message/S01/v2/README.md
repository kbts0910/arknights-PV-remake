# A Necessary Message · 雪原 02

对应 [官方 EP](https://www.bilibili.com/video/BV16fsf6PEBH/) 的开头 20 秒。时间轴从第 0 帧到第 499 帧，25 fps。图像纹理与对照音乐来自本机原片。

## 查看与演示

- Full_Comparison.mp4 为按帧合成的上下双画面。原片在上，复刻在下，两个 1920 × 1080 画幅完整保留，标识条放在画幅外。输出分辨率 1920 × 2304。
- Compare.html 由 Edge 本地打开，可选上下或左右排列，可按方向键逐帧检查，空格播放。保留上一级目录中的 A Necessary Message.mp4。双播放器在实时播放时可能有解码时差，固定演示建议使用上面的双画面视频。
- Snowfield_01.mp4 为 1080P 复刻预览，使用 Python 图层合成和原片参考音轨。v1 目录保留了首版预览、工程和部分旧脚本供比较。
- Snowfield.blend 为 Blender 5.3 可编辑工程。已打包 123 张图片，时间轴上有分层关键帧。采用正交相机和局部网格，人物没有完整的三维身体。已抽查渲染，尚未通过 Blender 逐帧输出整段。手改 .blend 时请另存，重新生成脚本会覆盖同名文件。

## 动作与调整

| 帧号 | 镜头 | 控制位置 |
| --- | --- | --- |
| 0–221 | 淡入、雪坡、标题、行者 | ridge 贴图，A04 上坡步态，A05 光晕 |
| 222–351 | 枯树与断剑旁的行走 | B04 领口、两条腿、接触阴影与雪粉 |
| 352–407 | 靴子落雪 | steps/shot.py 的 CUES 曝光表和足部旋转 |
| 408–499 | 靴子叠化到披风 | coat/shot.py 的风、发丝和姿势参数，Blender 的 Wind 形态键 |

stride.py 中 path 负责躯干路线，anchors 指定领口的对位点。每条腿分别记录最近一次接地时间。支撑期锁定地面落点，摆动期沿平滑轨迹抬起、前摆、落下。solve 按髋和踝的位置解算膝关节，再作投影。腿和披风的动画通道相互独立，结果写入 scene.json 和两份步态 CSV。动作以关键帧写入 Blender 中的分层对象。

## 在本机重新生成

已保留画材与校准数据。以下命令在 Windows cmd 中依次执行。只改动画时无需重取原片贴图。

```bat
cd /d "D:\remake\A Necessary Message\S01"
set "PYTHONPATH=..\.tools"
python stride.py
python extend.py
python composite.py render
python demo.py
python verify.py
python evaluate.py
"E:\blender\blender.exe" -b --factory-startup --python-exit-code 1 -P build_scene.py
```

stride.py 读取 v1/scene.json 作为其余镜头的基准，使用 stride 目录的纹理定位资料和 ridge/layers.json。重新提取近景鞋靴时依次执行 steps/prepare.py、steps/prepare_contact.py。Blender 预览和 Python 成片共用贴图及时间参数，透明度混合、采样和网格变形有差异。手改 Blender 后须在 Blender 内单独渲染。

## 已知偏差与检查

- 第 231–350 帧，在领口附近小窗口测量暗部中心，逆行超过 1 像素的帧间变化从 7 次降至 0 次。该测量只反映局部稳定性。地面支撑坐标的检查见 review/gait.log。
- 第 359–405 帧的 15 个靴子关键姿势中，灰度小于 135 的暗部轮廓平均交并比从 79.61% 提高到 92.74%。检查脚本为 steps/check_footfalls.py。
- 全段有效画面平均 SSIM 从 0.7605 变为 0.7629。第一镜局部纹理仍有误差，脚步到披风的过渡仍偏差最大，尤其第 429 帧。参见 review/verification.txt。SSIM 不是还原百分比。
