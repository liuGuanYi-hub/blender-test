# 路线 A · 现成角色实测

[三秒样片](Vita.mp4) · [Blender 工程](Vita.blend) · [正面](front.png) · [侧面](side.png) · [全身](full.png) · [手部](hand.png) · [动作文件验证](vmd.png)

![关键帧](frames.png)

## 结论

本机足以跑单人角色的基础工作流。Vita 用于管线验证，暂不定为白凝冰的身体。它的头身比、脸型和服饰与定稿不同，衣服、鞋和身体在同一 Body 网格内。换装前需要检查遮挡区、缺面及材质分区。手腕、肘部转动仍可见折痕。V006 保留作美术及动作对照。

- [x] 找到 [Vita](https://github.com/madjin/vrm-samples/blob/master/vroid/beta/Vita.vrm)，检查文件长度、VRM 元数据与 CC0 标识。[VRoid 样例说明](https://vroid.pixiv.help/hc/en-us/articles/4402614652569-Do-VRoid-Studio-s-sample-models-come-with-conditions-of-use-) 提醒不同样例有不同条件。
- [x] 在 E 盘隔离运行 [VRM Add-on for Blender](https://vrm-addon-for-blender.info/en-us/installation/) 4.10.8。导入 Vita，得到 3 个网格、26130 个基础面、155 根骨骼、41 个非 Basis 面部键。三个网格都有 UV。V006 主脸没有 UV，非 Basis 面部键为 2 个。
- [x] 重开后检查 27 张内嵌图片。导入曾报告重复骨骼，重新读取的人形映射共 54 个，名称和目标唯一，全部指向现存骨骼。导出 VRM 结构复核仍有 54 项和 15 组表情。未验证其他应用的还原效果。
- [x] 自制关键帧验证转头、闭眼、微笑、A 口型、抬手和手指张开。EEVEE 8 采样，1080×1920，60 fps、180 帧、无声。含启动与编码约 62.7 秒。102 次采样中整卡显存最高 1945 MiB，Blender 工作集最高 1522 MiB，系统最低可用 1336 MiB。仅代表这个场景。
- [x] [MMD Tools 的 VMD 模块](https://github.com/MMD-Blender/blender_mmd_tools/blob/main/mmd_tools/core/vmd/__init__.py) 读写自制 [gesture.vmd](gesture.vmd)，仅映射双上臂与头部旋转。帧 1、31、61 左手腕高度约为 0.948、1.178、0.948 米。与样片为两项独立测试。
- [ ] 对比适合改造的七头身素体，检查手指权重、身体完整性、可换装性和授权。将脸型、衣服与白凝冰定稿并排后再决定是否更换底模。
- [ ] 完整舞蹈重定向、手指全映射、足部 IK、头发和衣摆物理仍未验收。

## 复现

在独立副本中执行，输出会写到本目录。直接查看样片或渲染现有 Vita.blend 无须安装插件。工程预留原始 FPS 与输出路径，重复渲染时指定新文件名。

在仓库根目录将 BLENDER_USER_RESOURCES 指向本地 cache。重建时将官方插件包的 manifest 所在目录放入 cache/extensions/user_default/vrm，模型放在 cache/routeA/vita_cdn.vrm，另行验证 VMD 时把上游解析器放入 cache/routeA/vmd.py。均不修改全局设置。

```
blender -b --factory-startup --python-exit-code 1 -P routeA/test.py
blender -b cache/routeA/Vita_test.blend --python-exit-code 1 -P routeA/gesture.py
blender -b routeA/Vita.blend --python-exit-code 1 -P routeA/check.py
blender -b routeA/Vita.blend --python-exit-code 1 -P routeA/motion.py
blender -b routeA/Vita.blend -o //Vita_repeat.mp4 -a
```

模型 SHA256 为 F2BF78F28A24E2F75F5CA0B6C3B646654C394E4B03592DFAA0D0633EF0972B4D。VRM 插件包 SHA256 为 79FAC6E19B618A53636E2A1C9B29C7BA4CB2F23FD0E1A12E7D3CE76226056F45。
