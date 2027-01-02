# V006 头像与转头检查

[打开验收页](../15/index.html) · [短片](../15/turn.mp4) · [正侧对比](../15/compare.png)

固定 EEVEE 灯光，沿头骨局部 Y 轴左右各 45°，第 18 帧闭眼。重开 V006 跑 turn.py，临时覆盖动作，不改盘上的主动作。73 张原始帧含末尾回位帧，输出前 72 帧，24 fps、480×720、无声 3 秒。实际检查原动作、眼口驱动、512×512 虹膜内嵌、两个眼圈各 36 条边，均通过。

面部前区平滑法线，按法线与固定光向插值着色，使用发片顶点色、窄高光和轮廓线，保留浅色皮肤。check_turn.py 抽查固定屏幕区域，刘海与鼻部相邻帧平均亮度最大变化分别为 0.77 和 3.44（满值 255），首尾帧平均绝对差约 0.000064。此项只排查明显整块跳亮，不能排除局部闪烁。

仍需美术复核：外眼角较尖，刘海高光偏宽，嘴唇偏平，侧面衣领与肩部仍有接缝。长发用头胸混合权重缓解穿肩，尚未做物理和碰撞。

在空目录放入 Bai_v005.blend、portrait.py、turn.py 与 check_turn.py 后复现，Python 检测使用 Pillow 与 NumPy。

```
blender -b Bai_v005.blend --python-exit-code 1 -P portrait.py -- publish
blender -b Bai_v006.blend --python-exit-code 1 -P turn.py
python check_turn.py
ffmpeg -framerate 24 -i cache/turn/frame_%04d.png -frames:v 72 -c:v libx264 -crf 15 -pix_fmt yuv420p -movflags +faststart review/15/turn.mp4
```
