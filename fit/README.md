# 路线 A · 素体筛选与动作复用

[改造版](BaiFit.blend) · [同动作双人对照](compare.mp4) · [自制动作](SnowStep.vmd)

| 原模型 | 银发蓝眸试改 | 斜侧 |
|---|---|---|
| ![](head.png) | ![](face.png) | ![](angled.png) |

[模型来源](https://github.com/madjin/vrm-samples/tree/master/vroid/beta) 的五个样本均检查文件内 CC0 声明。用 measure.py 按发顶、脸部最低点与鞋底估算头身比，发饰和鞋跟影响结果。五个文件均有 41 个脸部形态键与 30 个手指映射。以下为静态文件初筛，仅 Victoria 和 Vita 做了动态验证。

| 样本 | 粗估头身比 | 判断 |
|---|---:|---|
| Victoria Rubin | 6.39 | 五份中最接近定稿，先试改 |
| Sendagaya Shino | 6.28 | 上下装有不同材质，可做拆衣备选 |
| Vita | 6.12 | 动作对照 |
| HairSample Female | 5.97 | 头部占比高 |
| Vivi | 5.68 | 偏离目标 |

Victoria 按材质拆出 Body 7732 面、Dress 2122 面、Shoes 760 面。均有 UV、骨架和顶点组，不能据此断定衣下皮肤纹理完整。替换为 V006 银发、修改虹膜与眼型、调腰胯及衣服配色。裙子仍偏蓬，脸偏甜，暂不作为正式素体。V006 不动。

| Workbench 单色 | EEVEE 材质 |
|---|---|
| ![](gray76.png) | ![](BaiFit76.png) |

同机位第 76 帧。单色视图会丢失贴图及透明裁切效果，包括眼睛和裙边。参考 [MarkC412 教程](https://www.bilibili.com/video/BV1za4s6rEZ2/) 的公开预览，后续优先看现成 PMX 的灰模、材质、表情和动作，再尝试单独布料缓存。尚未完成 MD 布料模拟。

## 验证

SnowStep 为自主编排的 8 秒无声原地舞，49 条骨骼通道、4 条表情通道、30 fps，241 个采样点含回位。动作 SHA256 为 58714d4e154d8656222f0c221efd57fd4a3865c3c7e300a3e41f4ba8ef0552e2。两模型共用，按 VRM T 姿和固定比例读取，落脚使用本地双腿求解。修复前脚踝横移范围约 14 cm，修复后两副骨架各轴范围均低于 1 mm。未覆盖外部 A 姿 VMD、走步、足 IK 轨、镜头轨、动态裙摆和碰撞。两副骨架都是 VRoid 系。

在仓库副本使用 Blender 4.5.17 与路线 A 的项目缓存。按文件名把样本放到 cache/fit，Vita 和 MMD Tools 解析器沿用 cache/routeA。渲染会写同名输出。先运行 import_base.py（空场景），再以 cache/fit/base.blend 运行 adapt.py。前者需要启用项目缓存中的 VRM 插件。

```
blender -b cache/fit/adapt.blend --python-exit-code 1 -P fit/dance.py -- build
blender -b routeA/Vita.blend --python-exit-code 1 -P fit/dance.py -- vita
blender -b fit/BaiFit.blend --python-exit-code 1 -P fit/verify.py
blender -b fit/Vita.blend --python-exit-code 1 -P fit/verify.py
blender -b fit/BaiFit.blend -a
blender -b fit/Vita.blend -a
```
