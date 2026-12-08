# VFX 命名与目录规范

适用于仓库内独立 UE 工程的 Niagara 系统与配套资产。效果名在一个工程内可辨识，资产以 Unreal 包路径定位。具体系统见 [VFX 系统索引](VFX系统索引.md)。

## 系统命名

使用 `NS_<Effect>[_<Role>][_<Variant>][_<Quality>]`。名称由英文字母、数字和下划线组成，标识词组用 PascalCase，约定缩写如 `AOE` 保持大写。省略不适用的字段。

| 字段 | 规则 | 示例 |
| --- | --- | --- |
| `Effect` | 使用效果固定英文名。跨家族复用的通用词加所属效果名 | `NS_WaterOrb`、`NS_Celestial_Meteor` |
| `Role` | 标明系统在一次施法或演示中的职责 | `NS_Frostbolt_Cast`、`NS_Frostbolt_Flight`、`NS_Frostbolt_Impact` |
| `Variant` | 标明有明确含义的元素、样式或玩法变体 | `NS_PhantomMagic_Umbral`、`NS_EmeraldShockwave_RedFlame` |
| `Quality` | 默认档省略后缀。实际有降档设计的系统使用 `Lite`，并记录与标准档共享的参数和具体差异 | `NS_Starwake_Lite`、`NS_PhantomMagic_Showcase_Lite` |

绑定到蓝图、组件或调用代码的 `User.*` 参数视为接口。资产迁移沿用既有名称、类型和单位。新增参数在效果说明中记录默认值、量纲和作用范围。

## 资产前缀

| 类型 | 前缀 | 类型 | 前缀 |
| --- | --- | --- | --- |
| Niagara 系统 | `NS_` | 独立 Niagara 发射器 | `NE_` |
| Niagara 模块脚本 | `NM_` | 蓝图 | `BP_` |
| 材质 | `M_` | 材质实例 | `MI_` |
| 材质函数 | `MF_` | 纹理 | `T_` |
| 静态网格 | `SM_` | 骨骼网格 | `SK_` |
| 演示关卡 | `L_` | 关卡序列 | `LS_` |

## 内容目录

```text
Content/
└── <Family>/                 /Game/<Family>
    ├── Systems/             技能施放、命中及画质变体
    ├── Modules/             该家族可复用的 Niagara 模块
    ├── Blueprints/         该家族对游戏暴露的蓝图入口
    ├── Art/                 材质、纹理、网格等运行依赖
    │   ├── Materials/
    │   ├── Meshes/
    │   └── Textures/
    ├── Demo/
    │   ├── Systems/         仅服务该演示的 Niagara 系统
    │   ├── L_<Demo>.umap
    │   └── LS_<Demo>.uasset
    └── <Variant>/           拥有独立资源与演示入口的变体
        ├── Systems/
        └── Demo/
```

按实际依赖创建目录。已有构成完整的变体可保留自己的子命名空间，例如 `/Game/ArcaneMissiles/Dragon/Systems` 和 `/Game/ArcaneMissiles/Starwake/Systems`。演示表演者与对战专用资产分别归入 `/Game/Judgement/Demo/Systems` 和 `/Game/WaterMage/Demo/Systems`。通用系统可被演示引用，运行资产应放在对应演示目录之外。

`/Game/` 对应当前工程的 `Content/`。文档用包路径指明资产，例如 `/Game/WaterOrb/Systems/NS_WaterOrb`。C++ 字符串和软对象路径按需使用对象限定名 `/Game/WaterOrb/Systems/NS_WaterOrb.NS_WaterOrb`。

## 迁移和验收

1. 在对应引擎版本下使用 Content Browser 的移动、重命名或 `AssetTools.rename_assets`。重存引用资产，检查蓝图、Niagara 组件、关卡、序列、软对象路径和原生代码中的对象字符串。
2. 用新的编辑器进程确认新路径的资产类型和依赖。已发布的旧路径可由 Unreal 生成的重定向器承接。清除重定向器前验证已发布关卡和跨工程引用都能从新路径加载。
3. 从各自的 `.uproject` 打开对应演示，按同一相机、分辨率、画质、屏幕百分比和帧号复查画面。索引记录包路径，工程入口表记录默认和变体关卡。
4. 仓库继续跟踪运行所需的 Unreal 资产、源代码与文档。录像、打包和编译产物、制作工具及脚本按本仓库 `.gitignore` 的策略保存在本机。

参考 [Epic 的资产命名指南](https://dev.epicgames.com/documentation/en-us/unreal-engine/recommended-asset-naming-conventions-in-unreal-engine-projects) 和 [Unreal 重定向器文档](https://dev.epicgames.com/documentation/en-us/unreal-engine/asset-redirectors-in-unreal-engine)。
