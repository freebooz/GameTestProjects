# 奥术飞弹 · 星鳞游龙

视频、发布包及制作脚本存放在本地。使用 Unreal Editor 打开工程，按下方关卡说明查看实时效果。

游龙实机演示（本地视频 `Preview/Dragon/AstralDrakes.mp4`） · 双版本同屏对比（本地视频 `Preview/Dragon/Crystal_and_Dragon.mp4`） · [六龙全景](Preview/Dragon/Flight.png) · [龙首细节](Preview/Dragon/Detail.png) · [斜后视角](Preview/Dragon/Approach.png)

## 打开关卡

使用 Unreal Engine 5.9 Preview 2 打开 ArcaneMissiles.uproject。等待着色器完成编译，点击编辑器的播放按钮。演示会循环，0–4 秒为侧面全景，4–8 秒为掌前近景，8–12 秒为斜后方视角。近景刻意让远端目标位于画面外。可在 LS_AstralDrakes 中定位第 45 帧，查看六条游龙展开的瞬间。序列时间基准为 30 fps，成片按 60 fps 输出。

| 版本 | 演示关卡 | Niagara 系统 |
| --- | --- | --- |
| 星鳞游龙 | /Game/ArcaneMissiles/Dragon/Demo/L_AstralDrakes | /Game/ArcaneMissiles/Dragon/Systems/NS_AstralDrakes |
| 月夜晶箭 | /Game/ArcaneMissiles/Demo/L_MoonGlade | /Game/ArcaneMissiles/Systems/NS_ArcaneMissiles |

原工作区的默认关卡仍为月夜晶箭。双版本压缩包单独将启动关卡设为星鳞游龙。两个关卡共用原有法师、木靶与森林环境。特效系统可分别迁移。原晶箭的使用说明在 [README.md](README.md)。

## 视觉与动作

游龙沿三路空间曲线错时飞行，每次引导五波、每波三条。蓝紫鳞片、金色腹缘和散开的流焰都沿实际飞行曲线实时变化。龙首由带透明通道的侧面原画制作，速度对齐的 Sprite 呈现龙角、金纹、鬃毛和亮眼。每条龙的鳞身采用 67 个 Ribbon 采样点，尾焰采用 53 个采样点。近距离绕看或沿飞行轴线观察时，龙首会保留侧面造型。此实现适合展示法术，未制作完整骨骼龙模型、角色动作、伤害或音效。

## 调用与调整

在掌心位置创建系统实例，关闭自动激活，以局部 +X 指向目标。把目标位置转换到特效组件的局部空间后写入 User.AimOffset，再激活系统。演示为固定木靶，动态改变目标会同时更新在途轨迹。重大距离变化时应根据镜头调整散开幅度与龙身大小。

| 参数 | 默认值 | 作用 |
| --- | --- | --- |
| User.AimOffset | (1450, 0, −9) cm | 掌心至木靶的局部偏移 |
| User.ArcSpread | 247 cm | 分路幅度 |
| User.FlightSeconds | 1.084 s | 飞行时间基准，另有分路差异 |
| User.DragonScale | 1.0 | 龙首、鳞身、尾迹及符纹的大小 |
| User.Radiance | 1.0 | 发光和粒子灯强度 |

迁移时在内容浏览器右键 NS_AstralDrakes，选择资产操作中的迁移，保留依赖的 11 个模块、6 个材质和 1 张纹理。直接使用已保存的特效和关卡只需兼容的 UE 环境及 Niagara。SourceArt/Dragon 包含贴图原稿与可选生成脚本。重建使用本机 Monolith、PythonScriptPlugin、GeometryScripting 和 MovieRenderPipeline，默认端口 9364，可用 DRAGON_UE_PORT 指定。按 texture.py、shaders.py、create.py、stage.py 的顺序构建。在 UE 内执行贴图、着色和布景脚本，在外部 Python 中执行 create.py 和 check.py。重新生成前备份手动改动。修改自定义 HLSL 后，制作脚本要求用新的模块名替换旧绑定。

## 视觉核验记录

[侧面起手至收尾的六帧](Preview/Dragon/CastReview.png) · [近景与斜后方的六帧](Preview/Dragon/AnglesReview.png) · [检测数据](Preview/Dragon/Verification.json)

对三机位成片逐张查看了 12 个关键帧。全景第 90 个输出帧可辨认六条龙首。可见掌心符环、移动的鳞片高光和命中闪光，尾迹在重播前消散。部分时刻相邻路径在投影上交叠。自动核验检查了解码后画面的亮紫像素变化、命中区域及片尾，未检测到持续停帧或片尾残光。虚幻编辑器重新加载后，地图检查通过，11 个发射器的 22 段粒子脚本均有效。
