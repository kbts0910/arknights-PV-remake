# 第十二段　回望、攻城与歌声

[分段视频](../Watch/Movement_4118_4521.mp4)　·　[全景审片](../Watch/Review.html#F4118)　·　[Blender 工程](S12.blend)

全局 F4118–4520，164.72–180.84 秒，共 403 帧。画幅 1920 × 1080，25 fps。工程打包 5440 张图像。按时间线上的英文标记定位，画材、镜头、文字和光效的调节说明分列如下。

| 帧号 | 镜头 | 操作说明 |
| --- | --- | --- |
| 4118–4327 | 暖白、握剑、回望、虹膜、城门、拉远 | [fire](fire/README.md) |
| 4328–4520 | 伸手、交叠、双人远景、银字和炭墨 | [song](song/README.md) |

前后景由局部画材重建。F4327 的 10 层引入画面已归入前一镜，F4328 起交给下一镜。连续播放时留意 F4376–4378 袖口叠化及白字颗粒、F4417–4422 失焦和转动纹样、F4503 和 F4505 的两次闪字。F4518–4520 原片末端炭墨散开的幅度更大。

[合成器与 Cycles 抽帧对照](review/compositor_cycles.jpg) 左列为离线合成，右列为 Blender。8 帧中 F4378 差异最大。正式视频采用离线合成，Blender 的纹理过滤与半透明采样会引入差别。

重出视频用 `python -m Studio.master section 12`。重新打包用 `"E:\blender\blender.exe" -b --factory-startup --python-exit-code 1 -P Studio\build.py -- S12`。工作位置和环境参阅[总说明](../README.md)。
