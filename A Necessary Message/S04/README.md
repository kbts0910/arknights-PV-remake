# 彩色近景与展开画幅

全局 F1327–1715，53.08–68.64 秒，25 fps。Blender 文件为 `S04.blend`。本段视频为 `../Watch/Movement_1327_1716.mp4`。

F1327–1476 的近景按眼神、人物、前景、文字和聚焦区域分别调整，详见 [近景说明](portrait/README.md)。F1477–1715 的三个机位在同一幅画面上定位。F1584 附近包含一次快速变焦，歌词从下方进入，最后在失焦中交给下一段。

## 展开镜头

| 控制 | 脚本 |
| --- | --- |
| 长画幅坐标、人物分区与接缝 | `spread/path.py`、`board.py`、`join.py` |
| 画面层次和镜头轨迹 | `stage.py` |
| 竖向文字、逐笔曝光和上卷拖影 | `glyph.py`、`cascade.py` |
| 大字和小号压印 | `sky.py`、`micro.py` |
| 拉焦、细小运动及光晕 | `rack.py`、`drift.py`、`light.py` |
| 汇总分层和检查 | `collect.py` |

小号文字与下一段共用 `S05/standard/type` 里的字形。重做素材时保留此目录。画材已有的情况下，在项目内 `A Necessary Message` 目录运行下列命令可以重封分层并导出视频。

```bat
set "PYTHONPATH=.tools"
python -m S04.spread.collect pack
python -m Studio.encode cut 1327 1477 1716
python -m Studio.encode part 1327 1477 1716
```

## 复核位置

F1327–1356 关注睁眼和左侧纹样。F1471 白字叠上前景时有压印差别。F1584–1586 的缩放和拖影、F1644 以后的细字，以及 F1702–1716 的失焦光斑是后半段复核点。这里的运动模糊使用多次曝光，相邻字笔接近时可能显得偏厚。
