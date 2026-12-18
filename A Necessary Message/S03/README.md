# 墓园与斜旗

全局 F1097–1326，43.88–53.08 秒，25 fps。打开 `S03.blend` 查看拆层，`../Watch/Movement_1097_1327.mp4` 为本段成片。

F1097 起的转场有六道手动控制的斜向笔触。每一笔分别控制红色印迹、纸面露白和旧画面退出。可以在 `cross/transfer.py` 调整。过渡期间仍有上一段 `S02/verse` 的画材和绸带在动。F1222 切到近处旗布。

- [墓园分层、景深和镜头控制](graves/README.md)
- [斜旗分层、系绳和折角控制](flag/README.md)

## 导出

在项目的 `A Necessary Message` 目录执行以下命令。已有分层素材可从第三行开始，先设置第一行环境变量。调整转场后若要重做 Blender 工程，也需要执行第二行和最后一行。

```bat
set "PYTHONPATH=.tools"
python -m S03.cross.transfer
python -m Studio.encode cut 1097 1222 1327
python -m Studio.encode part 1097 1222 1327
python -m Studio.prepare brush
```

F1105–1115 的干笔透明度、F1212 至下一镜头之间的拉焦、F1265–1288 文字下的织纹，以及 F1298 左右的旗角是本段重点。雪粒和纸纤维的细部取自重新绘制的纹理。Blender 与离线视频在半透明边缘会有细小差异。

## 第九版的斜向换景

F1098–1118 已采用[分笔修订](cross/refined/README.md)。左上干笔的收锋、白纸露出的区域和红绸分别保留。F1106 从白色刮痕中露出眼形窗。[原片与成片](cross/refined/review/Full_1106.jpg)　·　[离线合成与 Blender](review/reveal_cycles.jpg)

如需重制当前笔触，请按分笔修订说明执行。上方 `cross.transfer` 和 `Studio.prepare brush` 处理的是早期基础层。F1103–1105 纸面与红绸仍稍重，F1107 左上回笔略软。Blender 采用网格和分层材质近似离线合成中的网点与墨雾，F1097–1107 的灰度差较明显。
