# 蔚蓝档案（Blue Archive）LoRA 清单与配比

本机 `...\ComfyUI\models\loras\` 下与 BA 相关的全部文件，含元数据实测（2026-11 读取 safetensors header）。

## 一、krea2 侧（配 krea2_turbo_anime，本手册主用）

| 文件 | 类型 | 大小 | 触发词 | 元数据 | 备注 |
|---|---|---|---|---|---|
| `bluearchive\ba_style_krea2_v1.safetensors` | 画风 | 219 MB | 无 | 无 metadata | 主力画风锁 |
| `bluearchive\ba_kisaki.safetensors` | 角色 · 龙华妃咲 | 218 MB | **`FX_cos`** | ai-toolkit 1.17.4 · step 1200 · epoch 7 · base krea2 · tag 频率 `{"1_FX_cos": {"FX_cos": 1}}` | 触发词必写 |
| `bluearchive\ba_plana.safetensors` | 角色 · 普拉娜 | 218 MB | `plana_bluearchive_krea_krea2` | step 3000 · epoch 62 · base krea2 | 训练轮次多，强度别超 0.9 |
| `bluearchive\ba_hoshino.safetensors` | 角色 · 星野 | 219 MB | 无记录 | 无 metadata | 靠 `hoshino` 标签触发 |
| `bluearchive\ba_rio.safetensors` | 角色 · 理央 | 448 MB | `rio_raw`（output name） | base krea2 · 无 step 信息 | 体量大，加载慢 |
| `bluearchive\ba_6in1.safetensors` | 多角色合一 | 224 MB | `lora`（通用） | base krea2 | 一次带多个学生，强度 0.6 起 |
| `bluearchive\ba_all_in_one_v1.safetensors` | 全角色合集 | 872 MB | `my_first_lora_v1` | step 101000 · epoch 5 · base krea2 | 汤底型，别和高强度角色 LoRA 叠 |

**配比**

| 场景 | 角色 | 画风 |
|---|---|---|
| 角色优先 | 0.95–1.0 | 0.45 |
| **均衡（默认）** | **0.85** | **0.6** |
| 官方立绘感 | 0.75 | 0.8 |
| 多角色同框 | 每人 0.7 | 0.6 |

总量（角色 + 画风）≤ **1.7**。超了会衣服变形、手势错、腿变竹竿。

## 二、角色常用标签（不挂角色 LoRA 时的最低保真写法）

**龙华妃咲 / 竜華キサキ**

```
FX_cos, ryuuka kisaki, blue archive, twin buns, very long hair,
butterfly hair ornament, blue butterfly, halo,
dark blue china dress, qipao, sleeveless, side slit,
gold dragon print, gold accents, bare legs, barefoot,
half-closed eyes, blue eyes, bored expression
```
认人特征优先级：**双丸子 + 蝴蝶发饰 + 带十字缺口的环 + 金线龙纹旗袍 + 厌世眼**。

**通用主体标签**（所有 BA 角色都适用）

```
1girl, solo, blue archive, <角色名>, halo, thin clean lineart,
smooth soft gradient shading with cel shading, cool muted palette,
softly blurred detailed background, shallow depth of field, official art style
```

## 三、MOSS / SDXL 侧（换引擎或换底模时用）

| 文件 | 引擎 / 底模 | 大小 | 说明 |
|---|---|---|---|
| `ba\ba_style_DW.safetensors` | Moss / krea2 兼容 | 224 MB | BA 画风 |
| `ba\moss_ba_style.safetensors` | MOSS-Image（8189） | 123 MB | 配 `moss_anime_lora` 0.6 一起挂 |
| `ba\moss_ba_mularuru.safetensors` | MOSS-Image | 17 MB | 小体积滤镜 |
| `blue-archive-style.safetensors` | SDXL / Illustrious | 263 MB | — |
| `BlueArchive_ArtStyle.safetensors` | SDXL / Illustrious | 218 MB | — |
| `blue-archive-cutscene-style-illustrious.safetensors` | Illustrious | 218 MB | 剧情演出 CG 风 |

## 四、调用模板（妃咲 · 完整可复制）

```json
{
  "model": "krea2_turbo_anime_fp8_e4m3.safetensors",
  "steps": 10,
  "cfg": 1,
  "width": 832,
  "height": 1216,
  "batch": 2,
  "seed": 331100,
  "self_free": "off",
  "loras": [
    {"name": "bluearchive\\ba_kisaki.safetensors", "strength": 0.85},
    {"name": "bluearchive\\ba_style_krea2_v1.safetensors", "strength": 0.6}
  ],
  "prompt": "anime illustration, FX_cos, ryuuka kisaki, blue archive, 1girl, solo, twin buns, very long hair, butterfly hair ornament, halo, dark blue qipao, gold dragon print, bare legs, barefoot, half-closed eyes, bored expression, soft healthy proportions, sitting on the edge of a large hotel bed, both hands resting on the mattress, looking at viewer, white canopy bed, tall window, hazy city skyline, soft overcast daylight, thin clean lineart, smooth soft gradient shading with cel shading, cool muted palette, softly blurred detailed background, full body, official art style",
  "negative": "rainbow, chromatic aberration, lens flare, colorful bokeh, neon noise, glitch, oversaturated, muddy colors, watermark, text, extra fingers, deformed hands, bad anatomy, thin legs, stick arms, chibi, super deformed, 3d render, photorealistic"
}
```

## 五、换角色 / 换装的改法

| 想改 | 动哪里 | 别动哪里 |
|---|---|---|
| 换表情 | `bored expression` → `smug smile` / `blushing, embarrassed` / `angry, furrowed brow` | 发型、发饰、halo |
| 换衣服 | 整段替换旗袍三行（如 `white sailor uniform, pleated skirt`） | 头部标签一段都别改 |
| 换场景 | 场景 + 光线整段替换 | 人物段（从头到 `barefoot`）保持原样 |
| 换景别 | `full body` → `upper body` / `cowboy shot` / `close-up` | 比例词 |
| 要修长 | 正向加 `slender figure, long legs`，负向留 `chibi, big head` | — |
| 要更矮 Q | 正向加 `chibi proportions` | 但会牵动手部稳定度 |

## 六、这个角色组专属的坑

1. **`FX_cos` 漏写** → 相似度掉一档，比调 strength 有用得多。
2. **角色 LoRA 默认偏瘦长** → 负向常备 `thin legs, stick arms`，正向补 `soft healthy proportions`。
3. **`ba_rio` 448 MB / `ba_all_in_one` 872 MB** → 8G 卡加载明显变慢，batch 别超过 2。
4. **`ba_hoshino` / `ba_style_krea2_v1` 没有 metadata** → 触发词未知，靠角色名字标签 + 强度微调。
5. **多角色同框**：`ba_6in1` 0.6 + 画风 0.6，中间用 `two girls, standing side by side` 分隔，别叠两个单角色 LoRA（会串脸）。
