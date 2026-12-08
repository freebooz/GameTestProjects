# 奥术飞弹 · 月夜林地版

视频、发布包及制作脚本存放在本地。使用 Unreal Editor 打开工程，按下方关卡说明查看实时效果。

新版按第二张参考图调整了侧面构图。紫白晶箭由掌前星环发出，锥形亮边围出深紫晶芯，后半段逐渐透明。蓝紫光丝与四芒星沿四条弧线散开，在木靶处汇合。夜林内加入蕨叶、苔石和近地反光，方便观察飞弹照亮路面的时机。

新旧动态对比，左侧星辉版、右侧月夜林地版，按镜头类型对齐（本地视频 `Preview/BeforeAfter.mp4`）

用本机 Unreal Engine 5.9 Preview 2 打开 `ArcaneMissiles.uproject`，首次着色器编译完成后点击「播放」。默认关卡为 `/Game/ArcaneMissiles/Demo/L_MoonGlade`。演示会自动循环，三个固定机位各重放一次同一套技能。角色与木靶沿用工作区已有的演示模型，场景和法术独立保存在此工程。

播放 1080p 60 fps 实机预览（本地视频 `Preview/ArcaneMissiles.mp4`） · [近景原帧](Preview/ArcaneMissiles.png) · [全景原帧](Preview/FullChannel.png)

| 预览时间 | 镜头 | 观察重点 |
| --- | --- | --- |
| 0–4 秒 | 侧面全景 | 对照参考图。约 1.4 秒时，两波晶箭在四条弧线上展开。 |
| 4–8 秒 | 掌前近景 | 观察星环、深紫切面和交织的蓝紫光丝。远端木靶在画面外。 |
| 8–12 秒 | 斜后方 | 同一组飞弹的纵深、相互遮挡和尾迹衰减。 |

## 调研依据和制作选择

[暴雪 7.3 战斗动画开发回顾](https://news.blizzard.com/en-us/article/20946579/patch-7-3-new-combat-animations-its-magic)中，特效师 Sarah Carmody 说明重制时保留了五波、每波四枚的结构。本次沿用五波四路节奏。造型、色调和镜头以最新的月夜森林参考图为准。参考图定格时可数到七枚飞弹，实时演示里同时可见的枚数会随发射和命中变化。

[《熊猫人之谜》版本技能 5143](https://www.wowhead.com/mop-classic/spell=5143/arcane-missiles)记载两秒引导、间隔 400 毫秒。[经典旧世技能 5145](https://www.wowhead.com/classic/spell=5145/arcane-missiles)则是五秒、每秒一次。项目选用前者。引导开始后约 0.205 秒发出第一波，波内错开 0–59 毫秒。基础飞行时间 0.88 秒、各路速度差异、弧高、尺寸和命中闪光为匹配画面所做的设计估计。最后一波离手后仍继续飞行。

制作顺序为核对波次和参考轮廓，建立局部空间曲线，分层制作弹体、尾迹、粒子灯和命中，再用三个机位及独立游戏模式检查。最终演示用 Movie Render Queue 每帧四次空间采样，实时预览的抗锯齿效果可能略有差异。运动由 Niagara 实时计算，着色器生成菱晶切面。没有提取暴雪游戏资源。单帧无法校准原作的逐帧轨迹、相机参数和命中细节。

## 给角色接入法术

1. 在内容浏览器选择 `/Game/ArcaneMissiles/Systems/NS_ArcaneMissiles`，使用「资产操作 → 迁移」到目标工程的 Content。目标工程应使用兼容的 UE 版本并启用 Niagara。法术自身只引用该效果目录中的 9 个模块和 4 个材质。演示关卡、人物、木靶及制作脚本均可省略。
2. 在掌心附近用 Spawn System at Location 生成该系统，关闭 Auto Activate，缩放设为 1。以施法点为原点，局部 +X 朝向目标。用 Inverse Transform Location 把目标胸口的世界位置变换到 Niagara 组件局部空间。
3. 用 Set Niagara Variable (Vector3) 写入 `User.AimOffset`，按需设置下表浮点参数，再调用 Activate。一次激活播放完整五波。默认演示从世界坐标 (0, 0, 119) 厘米飞往 (1450, 0, 110) 厘米。
4. 动态目标可在外部刷新局部偏移。当前方案会随之重算整条曲线及在途尾迹。需要独立追踪每枚飞弹时，须由玩法层分别保存发射状态。当前演示使用固定目标，仅包含视觉反馈，没有伤害、碰撞判定、角色骨骼施法动画和音频。

| 参数 | 默认值 | 用途 |
| --- | --- | --- |
| `User.AimOffset` | (1450, 0, −9) cm | 相对施法点的局部目标坐标 |
| `User.ArcSpread` | 253 cm | 四路散开的幅度，短距离自动缩小 |
| `User.FlightSeconds` | 0.88 s | 单枚基础飞行时间，限制在 0.25–1.25 秒 |
| `User.CrystalScale` | 1.0 | 整体缩放菱晶、光晕、闪点及拖尾宽度 |
| `User.Radiance` | 1.0 | 发光强度，跨场景时配合曝光调节 |

## 修改和验证

- 在 `LS_ArcaneStudy` 中可逐帧查看三段演示。每个机位对应独立的 Niagara 组件和生命周期轨道。序列时间基准为 30 fps，Movie Render Queue 以 60 fps 输出。
- `CutCrystals` 使用朝速度方向对齐的 Sprite 和半透明材质。晶心用深色切面衬托星芒，`VioletHalos` 单独添加光晕。`WovenTrails` 为每枚飞弹分配 43 个采样点，在一条带状几何上绘出七条明暗不同的细丝，用零宽透明端点隔开相邻路径。可参考 [Epic 渲染器说明](https://dev.epicgames.com/documentation/en-us/unreal-engine/render-module-reference-for-niagara-effects-in-unreal-engine)和 [Ribbon 粒子属性](https://dev.epicgames.com/documentation/en-us/unreal-engine/particle-update-group-reference-for-niagara-effects-in-unreal-engine)。
- `SourceArt/create.py` 生成 `NM_Glade_*` 模块和系统。若修改运动代码，请给改动的模块使用新的资产名并替换对应发射器的旧模块，防止重载时丢失 Niagara 参数绑定。`SourceArt/motion.py` 保存各发射器的共享曲线和 HLSL，`shaders.py` 保存四种材质，`meadow.py` 与 `stage.py` 用于构建演示场地及镜头。直接使用已保存的资产无需这些脚本。重新生成时需要本机的 Monolith 编辑器接口（端口 9364）、PythonScriptPlugin 和 GeometryScripting，录制还需 MovieRenderPipeline。重建脚本会改写同名资产，手动改动后请先备份。
- `Preview/Verification.json` 记录九个发射器的编译状态及视频检测结果。本版在重新打开编辑器后复查了 18 段 Niagara 脚本。视频检测基于解码后的紫色像素变化，不能作为和原版逐像素相同的证明。未进行打包平台、多人并发和低端显卡性能测试。
