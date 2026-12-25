---
name: krea2-turbo-anime
description: 本机 krea2_turbo_anime_fp8_e4m3 这个二次元微调权重的实战手册——参数档位、booru 标签式提示词骨架、负向词固定串、BA（蔚蓝档案）画风与角色 LoRA 的叠加配比、以及这台机器上实测踩过的坑（正向词写否定句导致彩虹噪斑、breast/refusal LoRA 污染颜色、chibi 压比例、one hand on hip 必画烂、0 字节 LoRA）。当用本机 ComfyUI 8188 出二次元图、要复现蔚蓝档案画风或龙华妃咲/星野/普拉娜/理央等角色、要修“颜色脏/人物不像/比例竹竿/手崩”，或要写 Krea 2 二次元出图的提示词时使用。
---

# krea2_turbo_anime 本机实战手册

`media_image` 已把节点图、文本编码器、VAE 全部封装好了。**直接用工具，别手搓工作流**；只有排障或想加自定义节点时才看文末的裸工作流段。

## 一句话定位

Krea 2 Turbo 的**二次元融合微调**：拿 K2 的审美底子 + 动漫化微调，8 步就能出赛璐璐感。它不像 Anima/MOSS 那样吃 booru 标签流，也不像 K2 原生那样吃长散文——**两头都能吃，但标签更准**。

| 权重 | 性质 | 步数 / CFG | 显存 | 什么时候用 |
|---|---|---|---|---|
| **`krea2_turbo_anime_fp8_e4m3`** | 二次元微调 + 8 步蒸馏，12.56 GB | **10 步 / CFG 1** | 8G 卡 lowvram 可跑 | **默认，本手册主角** |
| `krea2_turbo_int8_convrot` | 通用 turbo | 8 步 / CFG 1 | 更省 | 写实/通用题材 |
| `krea2_turbo-int4_convrot` | 最省显存 | 8 步 / CFG 1 | 最省 | 只求速度，细节崩 |
| `krea2_raw_fp8_scaled` | 未蒸馏基座 | **28–52 步 / CFG 4–4.5** | 吃紧 | 要极致画质、或拿来做参考基准 |

实测耗时（832×1216，8G 卡 lowvram）：8 步 ≈ 30 秒/张，10 步 ≈ 38 秒/张，batch 间不重复加载。

## 三秒决策

1. 要**现代日式插画/赛璐璐/扁平色块** → 本权重，`10 步 / CFG 1`。
2. 要**蔚蓝档案那种官方味** → 挂 `bluearchive\ba_style_krea2_v1`，见「LoRA 叠加」。
3. 要**具体 BA 角色** → 挂对应角色 LoRA **并写触发词**，只写名字不够。
4. 要**写实质感/胶片颗粒** → 换 `krea2_turbo_int8_convrot` 或 `krea2_raw`，本权重会把皮肤画成动画皮。
5. 要**非二次元纯插画风** → 本权重也能出，靠 `simplified shapes + thin lineart + muted palette` 压过去，但不如 K2 原生干净。

## 参数档位（照抄）

```json
{
  "model": "krea2_turbo_anime_fp8_e4m3.safetensors",
  "steps": 10,
  "cfg": 1,
  "width": 832,
  "height": 1216,
  "batch": 2,
  "self_free": "off",
  "seed": 331100
}
```

- **CFG 必须 1**。蒸馏模型，CFG>1 直接糊/过曝。
- **竖幅常用** 832×1216、768×1344；横幅 1216×832；方形 1024×1024。
- **`self_free: "off"`** 是本权重的正确默认。可用的两个值：
  - `off`：不干预，最干净（**推荐**）
  - `auto`/`on`：额外挂解除拒绝 LoRA → 本权重上会**引入颜色噪声**，只在明确被挡时才试
- `batch: 2~3` 一次看分叉，比换 seed 重跑省时间。

## 提示词骨架（四段式，标签优先）

```
[画风锚] + [主体标签] + [服装/体态] + [动作/表情] + [场景/光线] + [渲染词]
```

**完整示例（JK · 教室）**

```
anime illustration, 1girl, solo, busty, long black hair, side ponytail, white sailor uniform,
navy neck ribbon, pleated navy skirt, soft blush, gentle smile, looking at viewer,
one hand tucking hair behind ear, other arm holding textbook, sunlit classroom,
green chalkboard, wooden desks, warm afternoon sunlight from window,
cel-shaded anime coloring, clean lineart, soft skin shading, detailed cloth folds, crisp colors
```

**要点**

| 段 | 写什么 | 别写什么 |
|---|---|---|
| 画风锚 | `anime illustration` / `modern Japanese illustration` / `contemporary editorial illustration style` | 只写 `anime` 会被画成 3D |
| 主体 | booru 式短标签：`1girl, solo, long black hair` | 长句散文（"一个留黑色长发的女孩"） |
| 体态 | `busty`、`large chest, fabric pulled taut`、`moderate bust` | 挂 breast LoRA（见坑 2） |
| 动作 | 一句一动作，最多两句 | `one hand on hip`（见坑 4） |
| 场景光 | `warm golden sunset light from behind` + `cool blue shadows` | `beautiful lighting`（必平） |
| 渲染 | `thin clean lineart, smooth soft gradient shading, cel shading` | `lens flare`、`particles`（见坑 1） |

### 负向词固定串（每次都带）

```
rainbow, chromatic aberration, lens flare, colorful bokeh, neon noise, glitch,
oversaturated, muddy colors, watermark, text, extra fingers, deformed hands,
bad anatomy, 3d render, photorealistic
```

要人形比例更稳再加：`chibi, super deformed, thin legs, stick arms, big head`

## 画风配方（换词就能换风）

| 目标画风 | 加入这几句 | 删掉 |
|---|---|---|
| 现代扁平插画 | `modern Japanese illustration, thin delicate lineart, simplified shapes, muted desaturated palette of dusty rose slate blue and cream, flat poster-like composition, generous negative space` | 细致材质词 |
| 赛璐璐动画 | `cel-shaded anime coloring, clean crisp lineart, flat colors with hard-edged shadows` | `semi-painterly` |
| 半写实厚涂 | `semi-painterly soft shading, visible brush texture, detailed skin shading` | `simplified shapes` |
| 空灵安静（BA 味） | `soft overcast daylight, cool muted palette, half-lidded eyes, softly blurred detailed background, shallow depth of field` | 强逆光、饱和色 |
| 电影感逆光 | `warm rim light on hair and shoulders, deep cool shadows on face, orange and violet clouds` | `lens flare` |

## LoRA 叠加

### 通用规则

- 总量 **不要超过 1.7**（角色 + 画风相加），超了开始衣服变形、手势错、腿变竹竿。
- 画风 LoRA 和角色 LoRA 同时挂时，**角色优先给高值**。
- 单个 LoRA 甜区一般 0.55–0.9；<0.4 基本不起作用，>1.0 开始锁死构图。

### 蔚蓝档案（BA）

| 文件 | 类型 | 大小 | 触发词 | 用途 |
|---|---|---|---|---|
| `bluearchive\ba_style_krea2_v1` | 画风 | 219 MB | 无 | BA 官方美术路线 |
| `bluearchive\ba_kisaki` | 角色 · 龙华妃咲 | 218 MB | **`FX_cos`** | krea2 训，1200 步 / 7 epoch |
| `bluearchive\ba_hoshino` | 角色 · 星野 | 219 MB | 无 metadata（靠 `hoshino` 标签） | — |
| `bluearchive\ba_plana` | 角色 · 普拉娜 | 218 MB | `plana_bluearchive_krea_krea2` | 3000 步 / 62 epoch |
| `bluearchive\ba_rio` | 角色 · 理央 | 448 MB | `rio_raw` | 体量大，加载慢 |
| `bluearchive\ba_6in1` | 多合一 | 224 MB | — | 一次带多个角色 |
| `ba\ba_style_DW` / `ba\moss_ba_style` | 画风（MOSS 侧） | 224 / 123 MB | — | 走 8189 Moss 引擎时用 |
| `blue-archive-style`、`BlueArchive_ArtStyle`、`blue-archive-cutscene-style-illustrious` | 画风（SDXL/Illustrious 侧） | 218–263 MB | — | 换底模时用 |

**配比表（实测）**

| 目标 | 角色 LoRA | 画风 LoRA |
|---|---|---|
| 最像角色 | 0.9–1.0 | 0.45–0.55 |
| **均衡（推荐）** | **0.85** | **0.6** |
| 最像官方立绘 | 0.75 | 0.75–0.85 |

**角色 LoRA 的调用模板**

```json
"loras": [
  {"name": "bluearchive\\ba_kisaki.safetensors", "strength": 0.85},
  {"name": "bluearchive\\ba_style_krea2_v1.safetensors", "strength": 0.6}
],
"prompt": "anime illustration, FX_cos, ryuuka kisaki, blue archive, 1girl, solo, twin buns, very long hair, butterfly hair ornament, halo, dark blue qipao, gold dragon print, bare legs, barefoot, half-closed eyes, bored expression, soft healthy proportions, <姿势>, <场景>, thin clean lineart, smooth soft gradient shading, cool muted palette, official art style"
```

**漏了触发词 `FX_cos`，相似度掉一档**——这是最常见的“角色不像”原因，比调 strength 管用。

完整 BA 角色标签与配比见 `references/01-BA角色与画风LoRA.md`。

### 其他可用风格 LoRA（同权重可挂）

| 文件 | 效果 |
|---|---|
| `krea2_retroanime` | 复古赛璐璐动画 |
| `krea2_style_reference` | 风格参考层（需参考图） |
| `krea2_softwatercolor` / `krea2_darkbrush` / `krea2_neondrip` / `krea2_dotmatrix` / `krea2_rainywindow` / `krea2_sunsetblur` / `krea2_vintagetarot` / `krea2_kidsdrawing` | 单风格滤镜，0.5–0.8 |
| `BetterRealism_krea2_c1-st6000` | 往写实推 |
| `wuwa\k2_*`（鸣潮角色） | 218–224 MB 一批，画风配 `k2_style_wuwa_ms` |

## 已知坑（全部本机实测，不是理论）

### 坑 1 · 正向提示词里写否定句 → 彩虹噪斑【最贵的一个】

**现象**：画面糊满品红/青/黄不规则色块，尤其头发、白衬衫、天空。

**根因**：把 `no rainbow colors`、`no lens flare`、`no particles` 写进正向词。模型不解析否定，只看到 `rainbow`/`lens flare`，于是照着画。同理 `lens flare`、`air particles`、`dust glitter`、`chromatic aberration` 这几个词本身也会触发该现象。

**修法**：正向词里删干净，全部挪进 `negative` 参数。

```json
"negative": "rainbow, chromatic aberration, lens flare, colorful bokeh, neon noise, glitch"
```

### 坑 2 · `breast_size_v2_krea2_loraholic` 污染颜色

本权重上强度 0.6 就会出彩虹斑。**体量一律用文字控制**：`moderate bust` → `large chest` → `very large heavy bust, buttons straining, deep shadow line`。

### 坑 3 · `self_free: auto` 引入颜色噪声

`auto` 会挂解除拒绝 LoRA，在本权重上同样导致颜色噪点。默认 `off`。

### 坑 4 · `one hand on hip` 必画烂

单臂叉腰这个动作在本权重上容易画成手臂穿模/三截手。改成 `both hands resting on the mattress` / `arms relaxed at her sides` / `one hand holding the fence` 立刻稳。

### 坑 5 · `chibi proportions` 会把人压成 Q 版

想修长就**删掉它**，负向加 `chibi, super deformed, big head`，再正向补 `slender figure, long legs` 或 `soft healthy proportions`。角色 LoRA（尤其中小型）默认偏瘦长，腿容易画成竹竿，负向常备 `thin legs, stick arms`。

### 坑 6 · 0 字节 LoRA

`wuwa\shorekeeper_krea2.safetensors`、`wuwa\changli_krea2_v2.safetensors` 是空文件，挂上去直接报错。用 `wuwa\k2_shorekeeper` / `wuwa\k2_changli` 代替。

### 坑 7 · 本权重不适配的模型

`moss_image_sft_*`、`qwen_image_2.1_*` 在 `media_status` 里显示 ✗——没有专用节点图，别指着它们出图，走 8189 Moss 引擎。

### 坑 8 · 视频引擎不在一起

8199 H3 是独立引擎，二次元出图只走 8188，两者不冲突；要接动画得先拉起 H3（见 `h3-local-pipeline` skill）。

## 发图前自检（8 条）

1. CFG 是不是 1？步数 8–10？
2. 正向词里有没有 `no ...`、`without ...`、`lens flare`、`particles`？
3. `negative` 串带全了没有？
4. `self_free` 是不是 `off`？
5. 挂角色 LoRA 时触发词写了吗（如 `FX_cos`）？
6. LoRA 总和 ≤1.7？
7. 动作句是不是超过了两句？“叉腰”类动作换掉没有？
8. 要修长比例时，`chibi` 删了、负向加了 `chibi` 没有？

## 排障表

| 现象 | 首查 | 修法 |
|---|---|---|
| 满屏彩虹斑 | 正向词否定句 | 挪进 negative；删 `lens flare/particles` |
| 画面过曝/糊成一团 | CFG | 必须 1 |
| 人物不像 | 触发词、角色 LoRA 强度 | 补触发词；强度 0.85→0.95 |
| 腿像竹竿、手三截 | 负向词 | 加 `thin legs, stick arms, bad anatomy`；动作句简化 |
| 画面太“AI 味” | 画风锚太弱 | 加 `thin clean lineart, cel shading`；挂画风 LoRA |
| 颜色灰/脏 | 正向写了 `muted` 又叠了拒绝 LoRA | 二选一 |
| 出图报错找不到 LoRA | 文件名/子目录 | 子目录用反斜杠 `bluearchive\\ba_kisaki.safetensors` |
| 生成卡住 | 显存 | 降 batch、降分辨率、`media_engine action=free` |

## 裸工作流（仅在要自己搭节点时用）

```
UNETLoader      krea2_turbo_anime_fp8_e4m3.safetensors   weight_dtype = default
CLIPLoader      qwen3vl_4b_fp8_scaled.safetensors        type = krea2      ← 必须
VAELoader       qwen_image_vae.safetensors
LoraLoader      可选，链式叠加
KSampler        steps 10 · cfg 1.0 · sampler euler · scheduler simple · denoise 1.0
EmptyLatent     832 × 1216
```

自定义节点在 `%USERPROFILE%\Documents\ds\w\ComfyUI\custom_nodes`，模型在 `...\ComfyUI\models\{diffusion_models,loras}`。
