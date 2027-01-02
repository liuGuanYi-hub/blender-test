# 白凝冰 · 白蓝交领试装 01

[Blender 工程](Snowfall.blend) · [8 秒动作检查](Snowfall.mp4) · [抽帧](frames.png)

| 正面 | 侧面 | 抬手 |
|---|---|---|
| ![](front.png) | ![](side.png) | ![](move.png) |

| 头像 | 斜侧 |
|---|---|
| ![](head.png) | ![](angle.png) |

维琳娜只作为体态和气质参考。工程由 [BaiFit](../fit/README.md) 的 CC0 Victoria Rubin 底模改造、项目银发与用户白凝冰定稿发展而来。保留 [SnowStep](../fit/SnowStep.vmd) 的原地手势舞，未导入维琳娜模型、贴图或骨架。CC0 只描述基础模型。

移除蓬裙，重建白色交领上衣、腰封、雪花扣、玉坠、斜襟、侧后摆与靴筒。袖口和裤袜是身体网格的材质分区。新建服饰集合含 92 个绑定对象，包括几何刺绣和滚边。目前仅用骨骼驱动，尚未展开衣装 UV 或模拟布料。

Blender 4.5.17 复现时把 Bai/costume.py 和 fit/BaiFit.blend 放在独立目录，保留相对位置。脚本输出新工程与静帧，已有 Snowfall.blend 时请改用空白副本。
```
blender -b fit/BaiFit.blend -t 6 --python-exit-code 1 -P Bai/costume.py
blender -b Bai/Snowfall.blend --python-exit-code 1 -P fit/verify.py
blender -b Bai/Snowfall.blend -t 6 -a
```

已验证 41 个非基础表情键、30 个手指权重组、手脚首尾回位，双脚踝各轴范围小于 1 mm。输出 816×1080，30 fps，240 帧。静态和动作检查发现肩袖连接生硬、腰扣侧看略悬空、靴筒局部过近。当前脸部仍偏柔和，未验收。下一步按正面定稿比对眼唇与脸型，修复肩袖、靴口和腰封间隙，再做独立换装和布料测试。
