# VFX 工程

仓库包含 9 个独立的 Unreal 工程。每个工程从下表的 `.uproject` 启动，在内容浏览器中按关卡路径打开并播放。

- [VFX 命名与目录规范](Docs/VFX命名与目录规范.md)
- [VFX 系统索引和旧路径对照](Docs/VFX系统索引.md)

| 效果 | 工程入口 | 默认演示关卡 | 其他演示关卡 |
| --- | --- | --- | --- |
| 寒冰箭 | [FrostboltStudio](FrostboltStudio.uproject) | `/Game/Frostbolt/Demo/L_FrostboltRange` | 见[寒冰箭使用说明](使用说明.md) |
| 奥术飞弹 | [ArcaneMissiles](ArcaneMissiles/ArcaneMissiles.uproject) | `/Game/ArcaneMissiles/Demo/L_MoonGlade` | 龙头版 `/Game/ArcaneMissiles/Dragon/Demo/L_AstralDrakes` 和星潮版 `/Game/ArcaneMissiles/Starwake/Demo/L_Starwake` |
| 星盘与陨星 | [Celestial](Celestial/Celestial.uproject) | `/Game/Celestial/Demo/L_Celestial` | 星盘陨落 `/Game/Celestial/Demo/L_Starfall` |
| 入水水花 | [DiveSplash](DiveSplash/DiveSplash.uproject) | `/Game/DiveSplash/Demo/L_DiveSplash` | |
| 审判之光 | [JudgementLight](JudgementLight/JudgementLight.uproject) | `/Game/Judgement/Demo/L_Judgement` | |
| 法术集、火球与冲击波 | [MagicAttack](MagicAttack/MagicAttack.uproject) | `/Game/Spellbook/Demo/L_SpellbookCourt` | `/Game/Emberbolt/Demo/L_EmberboltCourt`、`/Game/EmeraldShockwave/Demo/L_EmeraldShockwave` 和 `/Game/EmeraldShockwave/Demo/L_RedFlameShockwave` |
| 幻影魔法 | [PhantomMagic](PhantomMagic/PhantomMagic.uproject) | `/Game/PhantomMagic/Demo/L_PhantomMagic` | |
| 水法师 | [WaterMage](WaterMage/WaterMage.uproject) | `/Game/WaterMage/Demo/L_WaterMage` | |
| 环绕水球 | [WaterOrb](WaterOrb/WaterOrb.uproject) | `/Game/WaterOrb/Demo/L_BlueHour` | `/Game/WaterOrb/Demo/L_WaterOrb` |

寒冰箭工程使用 **UE 5.8**，其余工程使用 **UE 5.9 Preview 2**。采用 GUID 的 `EngineAssociation` 由本机注册的引擎构建解析。其他机器可从对应引擎启动工程，或将 `.uproject` 关联到同版本构建。比较截图时同时记录关卡、画质档、屏幕百分比、输出分辨率、相机及取帧时刻。
