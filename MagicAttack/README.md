# 火球术 · Niagara

用 Unreal Engine 5.9 Preview 2 打开 `MagicAttack.uproject`，在默认关卡 `L_EmberboltCourt` 点击「播放」。法师会沿石铺庭院向木靶循环施法。完整实机录像见 [Emberbolt.mp4](Preview/Emberbolt.mp4)。

参考视频在 00:19–00:24 展示了火球和火焰、火星、烟雾、照明的分层。00:25 开始展示场景搭建。本工程复现前一镜头的火球。火焰和烟雾使用本工程生成的 64 帧与 16 帧循环纹理。[参考视频](https://www.youtube.com/watch?v=peHi4w1SKEA&t=19s)

## 接入角色

在手掌或杖尖的世界变换处调用蓝图节点 `Spawn Actor from Class`，选择 `/Game/Emberbolt/BP_Emberbolt`。让变换的局部 +X 指向目标，`Owner` 传入施法角色。蓝图会忽略 Owner 的移动碰撞。

`NS_Emberbolt_Cast` 在出手点点燃。0.16 秒后，投射物以 1,550 厘米/秒直线飞行。`NS_Emberbolt_Flight` 的火头和粒子灯跟随投射物，火尾 Ribbon、烟和火星在世界空间留下轨迹。半径 12 厘米的碰撞球首次遇到阻挡时，蓝图读取 Hit Result 的 Impact Point，在接触点生成 `NS_Emberbolt_Impact`，随后让飞行尾迹消散。目标需要对投射物的碰撞通道响应 Block。

## 调整效果

| 飞行系统用户参数 | 默认值 | 控制内容 |
| --- | ---: | --- |
| `User.DiameterCm` | 59 | 火头 Sprite 的尺寸，单位为厘米 |
| `User.SmokePerSecond` | 43 | 世界空间烟团每秒生成数 |
| `User.EmbersPerSecond` | 61 | 飞行火星每秒生成数 |

飞行速度由蓝图 `Travel` 组件的 `Initial Speed` 与 `Max Speed` 控制。要将技能带到相同引擎版本的其他工程，在内容浏览器中对 `BP_Emberbolt` 执行「资产操作 → 迁移」，Unreal 会一并收集三个 Niagara 系统、材质和粒子贴图。施法者与木靶复用了工作区原有的演示模型。

