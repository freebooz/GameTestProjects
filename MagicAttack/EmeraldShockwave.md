# 魔法冲击波

用 Unreal Engine 5.9 Preview 2 打开 `MagicAttack.uproject`。在内容浏览器中打开 `/Game/EmeraldShockwave/Demo/L_EmeraldShockwave`，点击「播放」。固定相机会依次展示强辉光、清晰光丝和弱辉光三个版本，14 秒循环一次。预览片底部标有当前版本和特效帧号。实机预览（本地视频 `Preview/EmeraldShockwave.mp4`）

## 在游戏中施放

在蓝图中调用 `Spawn System at Location`，位置设为地面爆发中心，局部 +Z 朝上。参考相机位于特效局部 −X 方向。三个系统都可独立单次施放，每次可见动画持续 82 帧，约 3.42 秒。

| 外观 | Niagara 系统 | 原片可见帧，帧号从 0 起 |
| --- | --- | --- |
| 强辉光，带地面反光和色散 | `/Game/EmeraldShockwave/Systems/NS_EmeraldShockwave` | 113–194 |
| 清晰光丝，突出翻卷的波壁和裂纹 | `/Game/EmeraldShockwave/Systems/NS_EmeraldShockwave_Filaments` | 229–310 |
| 弱辉光，后段以零星余烬为主 | `/Game/EmeraldShockwave/Systems/NS_EmeraldShockwave_Afterglow` | 347–428 |

三个版本使用作者开放用于作品合成的视觉素材。工程把逐帧图集投到地面、空中波壁和前景火星三层网格上。波壁的褶皱、裂纹的分叉和火星轨迹保留了原镜头的形状。相机绕行时会看到分层投影的深度。[The VFX Wizard 的原视频与素材使用说明](https://www.youtube.com/watch?v=J2k45CeJYsU)

在 `/Game/EmeraldShockwave/Art` 中打开对应的 `MI_ES_*` 材质实例。`Tint` 对着色结果的 RGB 通道分别作乘法调整，`Intensity` 调整整体亮度。`LayerGains` 的红、绿、蓝通道分别调整地面、波壁和火星的亮度。参考机位使用 16∶9 画幅和 52° 水平视场角。演示序列 `LS_EmeraldShockwave` 使用每个组件的「自定义图元数据」第 0 项指定显示帧，可在 Sequencer 中逐帧查看。普通施放按粒子年龄播放。

## 红色火焰与实例调色

打开 `/Game/EmeraldShockwave/Demo/L_RedFlameShockwave` 并点击「播放」。爆心和最热的细丝有白色高光，周围是明黄色发光带，再经橙红过渡到翻卷的红色焰身。火势衰减时，白色高光先收缩，只剩裂纹和零星火星仍然发亮。演示每 4 秒循环一次。红色火焰实机预览（本地视频 `Preview/RedFlameShockwave.mp4`） · [爆发阶段截图](Preview/RedFlameShockwave.jpg)

独立施放使用 `/Game/EmeraldShockwave/Systems/NS_EmeraldShockwave_RedFlame`。选中关卡中的 `RedFlame`，可在 Niagara 组件的「用户参数」里分别调整三层颜色。下表按画面从亮到暗排列，数值为线性 RGBA。

| 画面区域 | Niagara 参数 | 红色火焰默认值 |
| --- | --- | --- |
| 白色高光，位于爆心、最热的焰丝和火星中心 | `User.HighlightColor` | `(1, 1, 1, 1)` |
| 明黄色光带、发亮的裂纹以及投向附近表面的火光 | `User.FirelightColor` | `(1, 0.88, 0.008, 1)` |
| 红色焰身、翻卷外缘和余烬 | `User.ShockwaveColor` | `(1, 0.012, 0.002, 1)` |

材质实例 `MI_ES_RedFlame` 继承自 `MI_ES_Radiance`，复用强辉光版本的 7 张图集。材质根据每帧的亮度和颜色细节，连续混合这三层颜色。红色系统还有一盏 Niagara 点光，使用逆平方衰减，随冲击波升亮、扩大并熄灭。三个绿色系统也公开了 `User.ShockwaveColor`，其原色为 `(0, 1, 0, 1)`。

在蓝图中调用 `Spawn System at Location` 时，可关闭 `Auto Activate`，将返回的组件接到 `Set Niagara Variable (LinearColor)`，按上表填写变量名和颜色，再调用 `Activate`。播放中也可以对同一个组件单独改一层的颜色。材质编辑器预览使用材质实例中的同名参数，Niagara 播放时由组件提供对应值。

## 画面对照

将 Unreal 固定机位渲染的 1920 × 1080 PNG 与原片同分辨率的解码帧按 24 fps 对齐。下表统计三次施放的全部 246 帧。亮度 SSIM 按 8 × 8 像素块计算，1 表示完全一致。RGB 误差按每通道 0–255 计。

| 版本 | 对照帧数 | 平均亮度 SSIM | 全画面平均 RGB 绝对误差 |
| --- | ---: | ---: | ---: |
| 强辉光 | 82 | 0.99824 | 0.303 |
| 清晰光丝 | 82 | 0.99912 | 0.243 |
| 弱辉光 | 82 | 0.99935 | 0.074 |

三套系统均已通过 Niagara 编译。在常规 Play 测试中，三个独立生成的组件均能施放并自行结束。

后续制作冰霜、电弧或其他元素冲击波时，可以替换模板中的色彩、半径、时长和观看方式。[冲击波制作提示词](SourceArt/EmeraldShockwave/制作提示词.md)
