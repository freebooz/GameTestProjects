# 法术庭院 · Niagara

视频、发布包及制作脚本存放在本地。使用 Unreal Editor 打开工程，按下方关卡说明查看实时效果。

用 Unreal Engine 5.9 Preview 2 打开 `MagicAttack.uproject`，在默认关卡 `/Game/Spellbook/Demo/L_SpellbookCourt` 点击「播放」。法师会对三座木靶按下表顺序循环施放七招，每 3.25 秒出一招。点击游戏画面后，键盘主键区的 **1–7** 可以从下次施法起重复指定的一招，**0** 恢复轮播。七招实机录像，含章节（本地视频 `Preview/SpellbookReview.mp4`） · [七招关键帧](Preview/SpellbookReview.jpg)

| 按键 | 法术 | 画面审验要点 |
| --- | --- | --- |
| 1 | 闪电球 · Lightning Orb | 电球与掌心之间保持一道细弧，掠过石板时向地面放电，抵靶时冷光集中在主靶。 |
| 2 | 陨石术 · Meteor | 带有熔缝的断面岩核从高处落下。火尾从岩核后方展开，命中时碎岩抛出，靶脚的火痕随后熄灭。 |
| 3 | 术士法阵 · Warlock | 法阵在脚下点亮，法师升起。八枚切面红晶沿花瓣状轨迹环绕，逐枚脱离，拖着薄纱飞向三座木靶。 |
| 4 | 三重火球 · Triple Fireball | 三个独立火头同时离手，逐渐拉开成扇形。三个目标各自在火球抵达时回弹。 |
| 5 | 连锁闪电 · Chain Lightning | 首击集中在主靶，随后分两跳传至后靶、前靶。各靶在电弧传到时局部闪亮并回弹。 |
| 6 | 陨石雨 · Meteor Shower | 四次落点交错出现，前一次撞击的碎岩、余烬仍在场时，下一颗陨石已经入画。 |
| 7 | 冰冻射流 · Frost Jet | 三道半透明薄纱从掌心推到主靶，18 枚切面冰晶从靶脚长出。射流先断，地面薄雾和晶簇随后消散。 |

七个 `NS_*` 资产都在 `/Game/Spellbook/Systems`，可单独放入关卡或由角色生成。系统在施法点的局部坐标系中运行，距离单位为厘米。`User.AimOffset` 指向主目标，多目标系统还使用 `User.TargetB` 和 `User.TargetC`。对移动角色，可先用施法组件的世界变换将目标命中点转为局部位置，再设置 Niagara 参数并激活系统。

审验关卡中的 `BP_SpellbookReview` 控制跟随施法和命中位置的可移动投影点光源、三个木靶的独立回弹，以及术士施法时的悬浮。每招的时间轴可单独调整。七招演示采用预设命中点，下面的普通火球另有基于碰撞的投射物蓝图。

## 纹理、材质与光照

七张可编辑的 PNG 位于 `SourceArt/Spellbook`。引擎内的 `/Game/Spellbook/Art/Textures` 包含六张线性遮罩和一张 256×16 的 sRGB 渐变色带。日焰与雾纱分别使用一张 4×4 的连续 16 帧图集，材质会在相邻帧间插值。电浆的内外流线可独立旋转。术士法阵以石榴红和紫晶色衬托玫瑰金刻纹。玄武岩保留暗面和橙金熔缝，红晶及冰晶使用接收场景光照的半透明材质。[纹理与渐变色带](Preview/SpellbookMaterials.jpg) · [同机位逐招前后对照](Preview/SpellbookBeforeAfter.jpg)

### 地面冲击波

六招共有 13 个落点。每次命中时，Niagara 的 `SurfacePulse` 从该落点沿石面向四周扩散。半径只随时间变化，波前起步快，随后放缓。最亮处在波前，内侧的颜色和透明度沿半径逐渐衰减。波纹越过石板时，明暗随石纹和接缝变化。陨石的熔痕固定在撞击中心，波纹散去后仍会短暂发亮。三重火球、连锁闪电和陨石雨各自按命中时刻触发每一道波。六招同机位半速对照（本地视频 `Preview/GroundWaveReview.mp4`） · [雷、火、冰同帧细节](Preview/GroundWaveComparison.jpg)

修改 `M_PrismWave` 的 `EmissionGain` 可调波前亮度，`WakeToCrestWidth` 可调内侧渐变的宽度。`T_GroundWaveSpectrum` 的前三行依次用于雷电、火焰、冰霜，第四行用于术士法阵。冲击波默认使用庭院石板的颜色与粗糙度贴图，按世界 XY 每 410 厘米重复。移至其他平地时，可在材质实例中替换 `GroundAlbedoRoughness`、匹配 `GroundTileCm`，并用 `GroundResponse` 调整地纹对亮度的影响。

### 光照与运行时控制

演示中只有一盏跟随法术并投影的点光源。每招时间轴中的 `TintPhase` 控制两种光色的过渡，`Candelas` 控制亮度。飞行时可见色光扫过石板，接触目标时闪光短暂升高，再随靶身回弹衰减。

| 各系统的用户参数 | 默认值 | 在运行时的作用 |
| --- | ---: | --- |
| `User.ShapeScale` | 1.0 | 缩放光核、网格轮廓和波纹。连接两目标的电弧保留端点。 |
| `User.VeilOpacity` | 1.0 | 控制该招的雾、薄纱和适用的半透明拖尾，范围为 0 到 1。闪电球与连锁闪电的主电弧独立于此值。 |
| `User.LightGain` | 1.0 | 控制 Niagara 粒子补光。设为 0 时灯光半径归零，引擎会跳过这些补光。 |

### 性能采样

七招各施放一次，预设的总生成粒子数从 1,551 降到 1,181。其中冰冻射流从 244 降到 141，三重火球从 204 降到 135。雾纱的连续形状使用 40 个三角形的带状网格，减少了沿途叠放的半透明粒子。[逐招性能实测](Preview/SpellbookPerformance.csv)

性能采样使用 RTX 4060、D3D12、1280×720、一个施法者和三个木靶。固定 30 Hz 模拟步长，关闭逐帧截图与垂直同步。取第二轮完整轮播的 682 帧，整座庭院的 GPU 耗时中位数为 4.59 ms，P95 为 5.55 ms。七招各自持续阶段合并后的 GPU 中位数为 4.78 ms，各招结束后空场片段为 4.29 ms。每个冲击波由一个平面粒子绘制，渐变与地面明暗均在材质内计算。

## 普通火球

打开 `/Game/Emberbolt/Demo/L_EmberboltCourt` 并点击「播放」，法师会沿石铺庭院向木靶循环施放普通火球。普通火球实机录像（本地视频 `Preview/Emberbolt.mp4`） · 同机位优化前后对比，含 1/3 速命中回放（本地视频 `Preview/Emberbolt_Impact_Comparison.mp4`）

参考视频在 00:19–00:24 展示了火球和火焰、火星、烟雾、照明的分层。00:25 开始展示场景搭建。本工程复现前一镜头的火球。火焰和烟雾使用本工程生成的 64 帧与 16 帧循环纹理。[参考视频](https://www.youtube.com/watch?v=peHi4w1SKEA&t=19s)

## 接入角色

在手掌或杖尖的世界变换处调用蓝图节点 `Spawn Actor from Class`，选择 `/Game/Emberbolt/BP_Emberbolt`。让变换的局部 +X 指向目标，`Owner` 传入施法角色。蓝图会忽略 Owner 的移动碰撞。

`NS_Emberbolt_Cast` 在出手点点燃。0.16 秒后，投射物以 1,550 厘米/秒直线飞行。`NS_Emberbolt_Flight` 的火头跟随投射物，火尾 Ribbon、烟和火星在世界空间留下轨迹。半径 12 厘米的碰撞球首次遇到阻挡时，蓝图在 Hit Result 的 Impact Point 生成 `NS_Emberbolt_Impact`。系统以 Impact Normal 定向，压力环沿受击面展开，短促的火星向外反弹，随后爆燃和烟雾接上。目标需要对投射物的碰撞通道响应 Block。

## 光照与受击反馈

`BP_Emberbolt` 的 `ShadowFire` 是一盏随火球移动的暖色点光源，照亮石板并投下木靶的动态阴影。飞行亮度为 28 坎德拉，衰减半径为 490 厘米。命中时 `ContactLight` 曲线在 0.024 秒升至 105 坎德拉，随后快速衰减，在 0.39 秒归零。可以分别调节点光源的颜色、光源半径和这条强度曲线。

演示木靶 `BP_EmberboltPracticeTarget` 从自身的阻挡碰撞事件启动 `TimberRecoil`。靶脚保持锚定，上半部在约 0.046 秒达到最大后仰，轻微反向摆动后于 0.32 秒复位。回弹幅度由 `M_PracticeTargetRecoil` 的顶点形变控制。

## 调整效果

| 飞行系统用户参数 | 默认值 | 控制内容 |
| --- | ---: | --- |
| `User.DiameterCm` | 59 | 火头 Sprite 的尺寸，单位为厘米 |
| `User.SmokePerSecond` | 43 | 世界空间烟团每秒生成数 |
| `User.EmbersPerSecond` | 61 | 飞行火星每秒生成数 |

飞行速度由蓝图 `Travel` 组件的 `Initial Speed` 与 `Max Speed` 控制。要将技能带到相同引擎版本的其他工程，在内容浏览器中对 `BP_Emberbolt` 执行「资产操作 → 迁移」，Unreal 会一并收集三个 Niagara 系统、材质和粒子贴图。施法者与木靶复用了工作区原有的演示模型。
