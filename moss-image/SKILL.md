---
name: moss-image
description: MOSS-Image（OpenMOSS 开源图像模型，moss_image_sft）在本机的出图全套。两套部署：**8189（ComfyUI-moss 0.42.0，实测主力）** 与 8188（ComfyUI 0.44.1 原生版），LoRA 目录 junction 共享。档位：快速档 4 步 / cfg 1.0 / euler（4step_v2，约 3–9 秒）；**日常档 8 步 / cfg 3.0 / euler（dmd2，约 11–16 秒，负向生效）**；日常省时版 8 步 / cfg 1.0；慢速档 25 步 / cfg 2.5 / er_sde。社区 LoRA（community/wuwa 两目录 46 个，**底模混杂，先读 safetensors 键族与触发词**）：**四档实测画风配方**（Anireal+AestheticMasterpiece 自然向 / +RealismEnhancer 写实 / Cel-Animation+LightingSlider 动画 / DLSS5 游戏 CG 光泽）。加速：**SpectrumMOSSImageAdaptive 实测 -21% 且肉眼无差**、EasyCache -25% 但眼睛高光变亮。编辑：MOSS 自己的 edit LoRA 不可靠，**走千问 2.1 蒙版重绘（denoise 必须 1.00 + 羽化 mask）**。包含原生加载器（UNETLoader + CLIPLoader type=moss_image + VAELoader）、base 与 sft 两套加速 LoRA 的硬编配关系、JSON Layout 多人精确控位、官方 tag 排序规范、跨 IP 角色识别、露骨内容必须点名部位、手脚崩坏靠多抽几张挑，以及本机踩过的坑（绿噪声、ModelSamplingSD3 打坏画面、硬边 mask 留白线、权重语法无效、加速 LoRA 混用发灰）。当用户提到 MOSS、MOSS-Image、moss_image_sft、8189、ComfyUI-moss、anireal、AestheticMasterpiece、dlss5、Cel-Animation、Spectrum、MOSS 出图/卡住/糊/绿噪声、换衣服不给换、mask 白线、乳头或私处画不出来、多人同框控位，或要在本机跑一个 Qwen3.5 文本编码器的图像模型时使用。
---

# MOSS-Image 本机出图（8189 主力 / 8188 并存 · 快速档 4 步 / 日常档 8 步 cfg 3.0 / 慢速档 25 步）

OpenMOSS 的开源图像模型。**文本编码器是 Qwen3.5-9B**，既能吃自然语言段落，也能吃 booru tag 串。本机 8GB 显存跑 int8。

## 本机事实（先核再用）

| 项 | 值 |
|---|---|
| 引擎 A（新旧两套都在） | **http://127.0.0.1:8188**，ComfyUI **0.44.1**，原生 MOSS |
| 启动 A | `%USERPROFILE%\Documents\ds\w\local-sd\venv\Scripts\python.exe run_comfy.py --listen 127.0.0.1 --port 8188 --lowvram --use-ck-attention`（工作目录 `ComfyUI\`） |
| **引擎 B（2026-11 实测主力）** | **http://127.0.0.1:8189**，**ComfyUI 0.42.0**，装在 `ComfyUI-moss\` |
| 启动 B | `%USERPROFILE%\Documents\ds\w\ComfyUI-moss\_moss8189.cmd`（内部：`set PYTHONPATH=...\ComfyUI-moss\_deps`，用 `C:\MiniMaxH3\venv\Scripts\python.exe main.py --listen 127.0.0.1 --port 8189 --lowvram`） |
| **注意** | 系统 Python312 **没装 torch**，必须用 `local-sd\venv`（A）或 `C:\MiniMaxH3\venv`（B）的 python 启动 |
| LoRA 目录 | `ComfyUI-moss\models\loras` 是指向 `ComfyUI\models\loras` 的 **junction**，两套共享同一批文件，装一份两边都能看到 |
| 加载器 | `UNETLoader` + `CLIPLoader(type=moss_image)` + `VAELoader` |
| DiT | `moss_image_sft_int8_convrot.safetensors`（5.04 GB）／ `moss_image_base_int8_convrot.safetensors`（5.04 GB） |
| 文本编码器 | `qwen3.5_9b_w4a8_gptq.safetensors`（6.8 GB） |
| VAE | `flux2-vae_small.safetensors`（238 MB） |
| 模型目录 | `%USERPROFILE%\Documents\ds\w\ComfyUI\models`（两套共用，B 通过 junction 指过来） |
| 输出目录 | `ComfyUI\output`（A）／ `ComfyUI-moss\output`（B）——**它们不是同一个目录**，取图前先确认是哪个引擎出的 |

2026-11-26 全量头部复核：本机 LoRA 目录共 **81 个 safetensors，55 个属于 MOSS 可用键族，26 个属于其它架构**。
目录分为 `ba` / `bluearchive` / `community` / `minimax_h3` / `moss_ctrl` /
`moss_real` / `moss_speed` / `moss_style` / `moss_util` / `wuwa` 与根目录。
**目录只表示归档位置，不表示训练底模；`community` 27 个中 23 个可用于 MOSS，`wuwa` 19 个中只有 7 个。**
完整对照见 `references/02-LoRA底模与角色表.md`，检查脚本是 `scripts/probe_lora.py`。
旧的 `moss_sft_blocks21to49_rank512`、`moss_image_color_depth_control`、`moss_edit_armV5_aitk` 已删除。

**旧的自定义节点 `comfyui-moss-Image` 已停用**。旧工作流里的 `MOSSImageUNETLoader` 会报缺失，必须改用原生加载器。

**两套引擎不能同时跑**（8 GB 显存）。切引擎：先 `POST /free`，再 kill 监听进程，约 40–50 秒。
和 H3 视频引擎（8299）也是互斥的，见技能 `h3-production` §6。

## 三档参数（记住这三个就够）

**档位命名（2026-11-16 定，用户口径）：8 步 + cfg 3.0 是「日常档」，4 步 + cfg 1.0 是「快速档」。**

| 档 | steps | cfg | 采样器 / 调度器 | 耗时（832×1216） | 加速 LoRA | 负向是否生效 |
|---|---|---|---|---|---|---|
| **快速档** | 4 | 1.0 | euler / simple | 约 3–9 秒（832×1216） | `moss_image_sft_4step_v2.0` | ❌ 失效 |
| **日常档（默认）** | **8** | **3.0** | euler / simple | **约 11–16 秒（832×1216）／39.5–48.4 秒（1152×1728）** | `moss_8steps_dmd2_lora` | ✅ **生效** |
| 日常 · 省时版 | 8 | 1.0 | euler / simple | 约 6–16 秒 | `moss_8steps_dmd2_lora` | ❌ 失效 |
| 慢速档 | 25 | 2.5 | er_sde / sgm_uniform | 50–80 秒 | 不挂 | ✅ 生效 |

### 为什么日常档是 8 步 + cfg 3.0

2026-11-16 四组对照实测（同一提示词、同一种子，832×1216）：

| 组合 | 结果 |
|---|---|
| 8 步 / cfg 1.0 / 挂 dmd2 | 正常 |
| **8 步 / cfg 3.0 / 挂 dmd2** | **正常，线条更利、更贴提示词** |
| 8 步 / cfg 3.0 / 不挂 dmd2 | 正常，但细节跟不挂加速的 12 步档接近 |
| 12 步 / cfg 3.0 / 不挂 dmd2 | 正常（老脚本用的这档） |

**关键更正**：早前写「蒸馏 LoRA 只能配 cfg 1.0」是错的。`moss_8steps_dmd2_lora` 在 **cfg 3.0 下不崩、不过曝、不结块**，单张只比 cfg 1.0 慢一点（8 步 cfg 3.0 ≈ 11 秒 vs 8 步 cfg 1.0 ≈ 6–16 秒，差异主要在模型是否已加载）。cfg 3.0 的收益是**负向提示词真正开始工作**，这是 cfg 1.0 拿不到的。

**cfg 3.0 修不了的那类问题**：遮挡/贴合类解剖误读（绷紧的薄丝袜、弯腰时裆部、多人复制）**不会**被负向压住——实测同一提示词 8 步 cfg1.0 与 cfg3.0 两两对照，四张几乎一样，错误原样保留。这类问题唯一的解是**换机位/换姿势**，不是调 cfg。别再拿 cfg 当解药。

### 三条硬规则

- **不挂加速 LoRA 就跑 4 步会崩**。加速 LoRA 必须紧跟 UNETLoader，且只挂一个（4step_v2 与 dmd2 同时挂会发灰）。
- **cfg 1.0 时负向基本无效**（没有 negative 分支），正向必须把要求写满；要负向生效就走 8 步 cfg 3.0 或 25 步。
- 慢速档 **不要挂加速 LoRA**，两者不共存。
- 分辨率边长对齐 **16**。竖幅 `832×1216`、`896×1344`、`1024×1536`、横幅 `1216×832`、`1344×896`、方形 `1024×1024` 都稳；**2026-11-26 新增大图档 `1152×1728`**（约 1.99 MP，批量实测 39.5–48.4 秒/张），配套 2x 到 2304×3456 见 `references/01-大图与2x超分.md`。

## 写实档（真人题材，2026-12 实测）

要真人质感（不是二次元）时，把 anime/BA 那几层换成写实层，其余不变：

| 顺序 | LoRA | 强度 |
|---|---|---|
| 1 | `moss_8steps_dmd2_lora` | 1.0 |
| 2 | `community\anireal_moss_lora_v1` | 0.70 |
| 3 | `community\RealismEnhancer` | 0.55 |
| 4 | `moss_util\moss_hires_v0.7` | 0.50 |
| 5 | `moss_util\moss_sharp_slider` | 0.35 |

- 参数：**8 步 / cfg 3.0 / euler / simple / 832×1216**，单张约 15–25 s（含加载）。
- 负面必须写死：`anime, cartoon, 3d render, illustration, plastic skin, oversaturated`。
- 更真人：`RealismEnhancer` 提到 0.7、去掉 `anireal`，正向加 `skin pores, film halation, candid photo`；代价是角色一致性下降，要多抽 2–3 张挑。
- 出图后交给 H3 时不用手动裁：`extras/h3_t8_run.py` 会按目标画幅居中裁切（832×1216 → 512×896 等于裁到 694×1216 再缩放）。

**引擎说明**：8189 是独立的 ComfyUI 0.42，与 H3 引擎 0.47 互不影响；两个引擎互斥，切换前先 `POST /free` 再杀进程。

**下载纪律**：HF 大文件走 `python -m modelscope.cli.cli download`，`curl -C -` 会拼出坏文件（字节数对不上就重下）。

## 加速 LoRA 和底模是硬编配，不能混

两套底模各有一套加速 LoRA，**架构不同，混用会直接崩或画风走样**：

| 底模 | 只能配 | 结构差异 |
|---|---|---|
| `moss_image_sft_int8_convrot` | `moss_image_sft_4step_v2.0`（推荐）<br>`moss_8steps_dmd2_lora` | 756 tensor，rank 统一 128，**q/k/v 分开** |
| `moss_image_base_int8_convrot` | `moss_image_base_dmd2_v2_bf16` | 516 tensor，rank 256/512/768 不均匀，**qkv 合并**，额外挂 `time_embedding` + `video_head_modulation` |

实测：

- sft + 4step_v2：**8.9 秒 / 4 步**，画质和 8 步 dmd2 基本没差（但 8 步挂 dmd2 用 cfg 3.0 时更贴提示词，见「为什么日常档是 8 步 + cfg 3.0」）。
- base + base_dmd2_v2：**8.8 秒 / 4 步**，4–6 步都能用，2 步就软了。
- base 不挂加速 LoRA 跑 20 步（cfg 2.5 / er_sde）：30 秒，五官最锐，**但构图会崩**（腿的错误、脚凭空多一段）。base 本身的稳定性差 sft 一截，dmd2 压不出它没有的东西。

> 那个 2 GB 的 `moss_image_base_dmd2_v2_bf16` 是 **LoRA 不是模型**。放进 `diffusion_models/` 会报 `Could not detect model type`。它的体积大是因为 rank 高、覆盖面广。

## 节点图（API JSON，POST /prompt）

```json
{
  "1":  {"class_type": "UNETLoader",  "inputs": {"unet_name": "moss_image_sft_int8_convrot.safetensors", "weight_dtype": "default"}},
  "2":  {"class_type": "CLIPLoader",  "inputs": {"clip_name": "qwen3.5_9b_w4a8_gptq.safetensors", "type": "moss_image", "device": "default"}},
  "3":  {"class_type": "VAELoader",   "inputs": {"vae_name": "flux2-vae_small.safetensors"}},
  "20": {"class_type": "LoraLoaderModelOnly", "inputs": {"model": ["1",0],  "lora_name": "moss_speed\\moss_image_sft_4step_v2.0.safetensors", "strength_model": 1.0}},
  "21": {"class_type": "LoraLoaderModelOnly", "inputs": {"model": ["20",0], "lora_name": "moss_anime_lora.safetensors", "strength_model": 0.7}},
  "22": {"class_type": "LoraLoaderModelOnly", "inputs": {"model": ["21",0], "lora_name": "ba\\moss_ba_style.safetensors", "strength_model": 0.7}},
  "23": {"class_type": "LoraLoaderModelOnly", "inputs": {"model": ["22",0], "lora_name": "ba\\moss_ba_mularuru.safetensors", "strength_model": 0.4}},
  "24": {"class_type": "LoraLoaderModelOnly", "inputs": {"model": ["23",0], "lora_name": "moss_util\\moss_hires_v0.7.safetensors", "strength_model": 0.6}},
  "25": {"class_type": "LoraLoaderModelOnly", "inputs": {"model": ["24",0], "lora_name": "moss_util\\moss_sharp_slider.safetensors", "strength_model": 0.4}},
  "5":  {"class_type": "CLIPTextEncode", "inputs": {"clip": ["2",0], "text": "PROMPT"}},
  "6":  {"class_type": "CLIPTextEncode", "inputs": {"clip": ["2",0], "text": "worst quality, bad anatomy, watermark, jpeg artifact"}},
  "7":  {"class_type": "EmptyFlux2LatentImage", "inputs": {"width": 832, "height": 1216, "batch_size": 1}},
  "9":  {"class_type": "KSampler", "inputs": {"model": ["25",0], "seed": 1, "steps": 4, "cfg": 1.0,
          "sampler_name": "euler", "scheduler": "simple",
          "positive": ["5",0], "negative": ["6",0], "latent_image": ["7",0], "denoise": 1.0}},
  "10": {"class_type": "VAEDecode", "inputs": {"samples": ["9",0], "vae": ["3",0]}},
  "11": {"class_type": "SaveImage", "inputs": {"images": ["10",0], "filename_prefix": "moss"}}
}
```

三个不能省：**16 通道的 `EmptyFlux2LatentImage`、`CLIPLoader(type=moss_image)`、原生 `UNETLoader`**。
**不要加 `ModelSamplingSD3`**——它会把画面打成绿噪声。

这是**高锐档**。只要速度就砍掉 24/25（约省 1 秒）；要更柔和的氛围就在 25 后面接 `moss_beauty 0.6` 并把 `moss_beauty_style` 写进正向。

## 多人同框：JSON Layout（这是唯一的正确办法）

**不要用「左中右分段 + 加发色锚点」那一套**，角色会互相染色、动作会错配。用 layout，每个角色一个 bbox + 自己的 caption，位置和归属由坐标决定。

格式（直接当 prompt 喂给 CLIPTextEncode）：

```json
{
  "summary": {
    "meta": ["photograph"],
    "canvas": "single",
    "caption": "整体场景 + 光线 + 画风词"
  },
  "items": [
    {"label": "character", "caption": "角色 tag + 这一位的动作服装", "bbox": [y_min, x_min, y_max, x_max]}
  ],
  "bbox_coord_space": "abs_centralized",
  "bbox_format": "yxyx"
}
```

`abs_centralized` = **以画布中心为原点**的像素坐标。转换函数：

```python
W, H = 1344, 896
CX, CY = W // 2, H // 2

def bb(y0, y1, x0, x1):
    """左上角原点的像素 → 中心原点"""
    return [y0 - CY, x0 - CX, y1 - CY, x1 - CX]
```

**常用摆位（1344×896）**：

```python
# 两人左右各半
bb(120, 890, 0, 680)        # 左
bb(150, 890, 650, 1344)     # 右（x 重叠 30px = 会贴着）

# 三人三等分
bb(80, 880, 0, 430)
bb(40, 890, 400, 940)
bb(100, 880, 910, 1344)

# 四人四等分
bb(220, 890, 0, 340)
bb(60, 890, 320, 720)
bb(260, 800, 700, 1020)
bb(300, 890, 1000, 1344)

# 三层纵深：前景大框压左下（虚化）、中景居中、远景小框右上
bb(40, 720, 0, 420)         # 前景，写 out of focus
bb(180, 890, 400, 880)      # 中景
bb(340, 790, 880, 1160)     # 远景，写 small in frame
```

**多人纪律**：
- 每个人之间 **x 不重叠就不会碰到**；重叠多少就是贴多近
- 每个 caption 里放 `角色 tag, 作品名, 位置, 动作, 服装`，不要写发色
- `bbox_coord_space` 和 `bbox_format` 两个字段不能省
- 4 人以内都稳；再多要靠纵深分层（前景 2 + 中景 2 + 远景 1）

## 提示词写法

### 单人：booru tag 串

官方推荐的 tag 顺序是 **Quality → Score → Meta → Year → Character → Series → Artist → General**：

```text
best quality, highres, rio \(blue archive\), blue archive, 1girl, solo, ...
```

角色 tag 和作品名要绑在一起放前面，`1girl` 这类 general tag 排在后面。**顺序反了会掉识别率**（但实际影响有限，别为此纠结）。

### 跨 IP 角色：直接给 booru tag

已验证能认（6/6 全对）：

```text
raiden shogun \(genshin impact\), genshin impact
sparkle \(honkai: star rail\), honkai: star rail
exusiai \(arknights\), arknights
artoria pendragon \(fate\), fate \(series\)
nilou \(genshin impact\), genshin impact
firefly \(honkai: star rail\), honkai: star rail
kiana kaslana, honkai impact 3rd
```

**BA 风格 LoRA 会把这些角色「BA 化」**（线条更扁、阴影更简）。要原作画风就 `--no-ba`，只留 `moss_anime_lora 0.7`。

### 光影：必须写「两个方向的光」

只写 `golden hour` 会整张糊成橙色。要**明确两种颜色的光各从哪来**：

```text
warm low sunlight from the window, strong rim light on her hair,
cool blue ambient light in the shadows, warm and cool color contrast,
volumetric light beams, dust motes floating in the air
```

搭配负面 `orange tint, monochrome, oversaturated, blown out highlights, flat color`。

### 性张力：三个构件

| 构件 | 写法 | 为什么有效 |
|---|---|---|
| **视线** | `looking back over her shoulder` / `half-lidded eyes, looking directly at the viewer` / `through her bangs` | 斜着来才有邀请感 |
| **未完成的手** | `one finger touching her lower lip` / `hand pushing wet hair back` / `hand holding the towel` | 手在做动作，不是摆着 |
| **半遮** | `oversized shirt, only one button fastened` / `towel slipping down` | 露一点、遮一点 |

露得多不等于张力强。全身交代清楚的姿势反而最没劲。

### 手脚崩坏：多抽几张，别改构图

MOSS 的手和脚是固有弱点，**不要靠「把手脚写进画外」来规避**——那会把构图一起限死，好姿态也没了，而且 `cfg 1.0` 下这类避让词本来就不一定听。

正确做法是**抽卡**：

1. 同一段提示词，连出 4–6 张（换 seed，或直接批量）。
2. 逐张检查手和脚：五指是否分得开、脚掌朝向对不对、脚趾有没有多或少。
3. 挑结构正确的那张用，其余丢掉。
4. 4–6 张里通常会有一两张能用；全崩再考虑换姿势角度（别正对镜头摊开手指）。

代价是每张 9 秒，抽 6 张不到一分钟，比反复改提示词快得多。

### 宏大构图：四个要素

```text
small figure against vast machinery        # 人占画面 1/5 以下
extremely wide shot, the horizon low       # 天空占 2/3
a giant ringed planet hanging low          # 有个装不下的东西
atmospheric perspective, low fog           # 远景必须比近景淡
```

仰拍用 `low angle shot looking up`，纵深用 `one point perspective, recedes to a vanishing point`。

## LoRA 栈

**加速（必挂一个，紧跟 UNETLoader）**

| 文件 | 配哪个底模 | 强度 | 备注 |
|---|---|---|---|
| `moss_speed\moss_image_sft_4step_v2.0`（1.2 GB） | sft | 1.0 | **快速档**，4 步 / 约 3–9 秒 |
| `moss_8steps_dmd2_lora`（1.1 GB） | sft | 1.0 | **日常档**，8 步 / cfg 3.0 / 约 11–16 秒（cfg 1.0 也能跑，但负向失效） |
| `moss_speed\moss_image_base_dmd2_v2_bf16`（2.0 GB） | base | 1.0 | 4–6 步可用，2 步就软 |

**画风**

| 文件 | 强度 | 备注 |
|---|---|---|
| `moss_anime_lora`（71 MB） | 0.7 | 动漫画风，1.0 会吃细节 |
| `ba\moss_ba_style`（123 MB） | 0.7 | BA 日系赛璐璐 |
| `ba\moss_ba_mularuru`（17 MB） | 0.4 | BA 平涂微调 |
| `moss_style\moss_beauty`（74 MB） | 0.6 | **氛围档**，触发词 `moss_beauty_style` |
| `moss_speed\FFF_MOSS-Alba-style-v2.1`（284 MB） | 0.7 | rank 64，无触发词，眼睛更大更萌 |
| `moss_style\moss_gouache`（74 MB） | 0.6 | 水粉，触发词 `moss_vgouache_style` |
| `moss_style\moss_impressionism` / `moss_pixelart_16x16` / `alba_style_v1` | 0.6–0.8 | 印象派 / 像素 / Alba |

**画质与工具**

| 文件 | 强度 | 备注 |
|---|---|---|
| `moss_util\moss_hires_v0.7`（182 MB） | 0.6 | **锐度实打实提升**，发丝和眼睛边缘更实 |
| `moss_util\moss_sharp_slider`（18 MB） | 0.4 | 锐度滑块，LoKr；单独叠在 4 步上几乎看不出 |
| `moss_util\moss_kodachrome`（36 MB） | 0.6 | 柯达胶片色，偏真人向 |
| `moss_ctrl\moss_image_sft_pose_control_lora`（290 MB） | — | 姿态控制，内部名 `moss_edit_pose_lora_v1`，走参考图不是提示词 |
| `moss_util\moss_colorize_v5`（142 MB） | — | 黑白上色 |
| `moss_image_charref_v2`（142 MB） | 1.0 | 角色参考，配 Base |
| `moss_image_edit_lora_rank_64_bf16`（284 MB） | 1.0 | 指令编辑，**不可靠，见坑表** |

**顺序**：加速 → anime → 风格 LoRA → 画质类 → KSampler。
风格那一层可以**同挂多个不抢通道的**（线条 / 赛璐璐 / 体积光分开），
但不能叠两个抢同一通道的（两个写实增强、两个光影滑块、`anireal` + `dlss5_erhu`）。
2026-11 用 community 那批实测：四层同挂效果优于单挂，详见下面「四档实测画风配方」。

### 三档成品配方（旧目录版，仍然可用）

```text
标准档  moss_image_sft_4step_v2.0 1.0 → anime 0.7 → ba_style 0.7 → mularuru 0.4
        4 步 · 约 9 秒

高锐档  标准档 + moss_hires_v0.7 0.6 + moss_sharp_slider 0.4
        4 步 · 约 10 秒 · 成片用图

氛围档  高锐档 + moss_beauty 0.6（正向写触发词 moss_beauty_style）
        4 步 · 约 14 秒 · 突出眼神光与气色
```

**2026-11 起优先用 community 版的四档配方**（质量更高、8 步档、负向生效），
旧三档留在需要 4 步极限速度时用。

## 社区 LoRA（community / wuwa，2026-11 实测主力）

旧目录（`moss_style` / `moss_util` / `ba` / `moss_speed`）继续可用，但**新装的两批质量更高**：

### `loras\community\` — 27 个文件，3.0 GB（其中 23 个是 MOSS 可用键族）

下表的强度只适用于 MOSS 可用项。`NiceGirls_UltraReal`、`SKP_D_v2`、`OvalFaceSlider`、
`cndamiph_Candid_Amateur_iPhone_Qwen21_v1` 属其它底模，不能按这张表直接挂 MOSS；
完整判定见 `references/02-LoRA底模与角色表.md`。

| 文件名 | 大小 | 作用 | 实测强度 |
|---|---|---|---|
| `anireal_moss_lora_v1` | 123 MB | 动画写实融合，**自然向主力** | 0.80 |
| `AestheticMasterpiece` | 265 MB | 审美提升，压塑料感 | 0.50 |
| `RealismEnhancer` | 69 MB | 真人写实增强 | 0.60 |
| `style-moss-image-base-epoch-10` | 123 MB | **Cel-Animation 赛璐璐动画风** | 0.80 |
| `LightingSlider` | 5 MB | 光影滑块 | 0.60 |
| `dlss5_erhu` | 142 MB | **游戏 CG 光泽（DLSS 质感）** | 0.90 |
| `DetailTweaker` | 9 MB | 细节微调 | 0.30–0.50 |
| `moss_nai5_1` / `moss_nai5_1_b` / `moss_nai5_3` | 138 MB ×3 | NAI 系二次元画风 | 0.70 |
| `kzmynon-moss-v1_comfyui` | 142 MB | 插画风 | 0.70 |
| `AfroBullStyle_MOSS_v2` | 123 MB | 厚涂风 | 0.65 |
| `Munji_MOSSV1` | 284 MB | 半写实厚涂 | 0.65 |
| `Tta_ms_v1.1` | 284 MB | 综合画风 | 0.65 |
| `SKP_D_v2` | 110 MB | 韩系写实 | 0.60 |
| `nyalia` | 138 MB | 角色/脸型 | 0.70 |
| `748cm` | 71 MB | 风格 | 0.60 |
| `Yoneyama_Mai_MOSS` | 31 MB | 角色（米山舞风） | 0.80 |
| `cndamiph_Candid_Amateur_iPhone_Qwen21_v1` | 304 MB | 手机随手拍质感 | 0.65 |
| `NiceGirls_UltraReal` / `LenovoUltraReal` | 109 / 62 MB | 超写实人脸 | 0.55 |
| `moss_anima_pure_text_slider_rank16` | 71 MB | 动画比重滑块 | 0.5–1.0 |
| `moss_age_silder_rank2` | 9 MB | 年龄滑块 | 0.5 |
| `OvalFaceSlider` | 13 MB | 脸型（椭圆程度） | 0.5 |
| `ThighsSlider` | 79 MB | 大腿粗细 | 0.6 |
| `BreastSlider_v2` / `breast_size_slider-moss-v1` | 3 / 36 MB | 胸围 | 0.6 |

### `loras\wuwa\` — 19 个，3.5 GB（混有 MOSS / krea2 / anima）

**MOSS 可直接用的只有 7 个**：`suoming`（锁暝 / `Suoming`）、
`wuwa_cantarella`（坎特蕾拉 / `Cantarella`）、`wuwa_qingxiao`（清宵 / `qingxiao`）、
`wuwa_hsin` 与 `wuwa_xinyuehu`（**都是心月狐 / `Hsin`，两个训练版本，别同时挂**）、
`wuwa_lily`（莉莉，触发词未写入元数据）、`wuwa_style`（画风，非角色）。

**达妮娅的 `daniya_juexing` 是 krea2 键族，不是 MOSS LoRA。** 同目录另外 9 个裸名文件也是 krea2，
`aalto` 与 `wuwa_all_v2` 是 anima。完整 19 行表、触发词、底模证据和 A/B 方法见
`references/02-LoRA底模与角色表.md`。

角色锁顺序改为：**官方设定 → 读底模与触发词 → 同 seed 挂/不挂对照 → 决定保留多少外形描述**。
不再使用“有角色 LoRA 就一律 0.95 且删光描述”这条旧规则；底模不匹配时，完整外形描述才是角色能画对的原因。

### 四档实测画风配方（2026-11-25，1152×1536，8 步 / cfg 3.0）

底座统一：`moss_8steps_dmd2_lora 1.0 → moss_anime_lora 0.60 → ba\moss_ba_style 0.50`，
再按用途叠下面对应的那一行，最后按需接 `moss_util\moss_hires_v0.7 0.50`：

| 档 | 叠什么 | 出来是什么 |
|---|---|---|
| **自然向（默认）** | `community\anireal_moss_lora_v1 0.80` + `community\AestheticMasterpiece 0.50` | 二次元脸 + 柔和体积光，皮肤不塑料 |
| **写实向** | `anireal 0.80` + `community\RealismEnhancer 0.60` | 偏真人皮肤的二次元脸，适合擦边写真 |
| **动画向** | `style-moss-image-base-epoch-10 0.80` + `LightingSlider 0.60` | 平涂赛璐璐、硬边阴影，最像番剧 |
| **游戏 CG 光泽** | `dlss5_erhu 0.90` | 高光锐、材质有涂料感，3D 渲染味 |

**两条硬禁令**：

1. **`anireal` 和 `dlss5_erhu` 永远不要叠**。两者都在改同一个"表面质感"通道，
   叠出来是发蜡的塑料人。
2. **DLSS5 的强度只有 0.90 可用**。实测 0.50 看不出变化（白花钱），1.10 变成漆面反光过头。

**旧规则要修正**：以前写"只挂一个风格 LoRA，两个同时上会互相稀释"——
在 community 这批上不成立。实测 `anime 0.60 + ba_style 0.50 + anireal 0.80 + Aesthetic 0.50`
四个同挂，效果比单挂好（线条、赛璐璐、体积光各司其职）。
**真正的限制是别挂两个抢同一通道的**（两个写实增强、两个光影滑块、anireal + dlss5）。

### 大图与 2x 超分（2026-11-26 新增）

- **1152×1728 原生出图**：沿用日常档与四档画风；实测单张 39.5–48.4 秒（含 Spectrum 与批量开销）。
- **2304×3456 交付**：`RealESRGAN_x4plus_anime_6B` 先 4x，再 `ImageScale` 用 lanczos 压回 2x；单张 9.1–10.7 秒。
- **8189 用核心节点 `ImageUpscaleWithModel + ImageScale`**，不要照搬 8299 的 `ImageUpscaleWithModelBatched`。
- 完整节点、实测记录、验收和命令见 `references/01-大图与2x超分.md`；脚本是 `scripts/ups_generic.py`。

### 完整可复制的出图栈（`gen_ero5.py` 用的就是这个）

```
UNETLoader  moss_image_sft_int8_convrot
  → LoraLoaderModelOnly  moss_8steps_dmd2_lora        1.0
  → LoraLoaderModelOnly  moss_anime_lora              0.60
  → LoraLoaderModelOnly  ba\moss_ba_style             0.50
  → LoraLoaderModelOnly  community\anireal_moss_lora_v1  0.80
  → LoraLoaderModelOnly  community\AestheticMasterpiece  0.50
  → LoraLoaderModelOnly  <已验证的 MOSS 角色 LoRA>   0.90–0.95 ← 先查底模表；无匹配项就保留完整外形描述
  → LoraLoaderModelOnly  moss_util\moss_hires_v0.7    0.50     ← 可选
KSampler  8 步 / cfg 3.0 / euler / simple / denoise 1.0
```

脚本：`%USERPROFILE%\Documents\ds\w\_h3dl\gen_ero5.py`（六张图的完整作业定义，可直接改 JOBS 复用）。

## 加速：Spectrum / EasyCache（2026-11-25 实测）

MOSS 侧的加速节点是 **MODEL patch**，接法统一：LoRA 链出来 → 加速节点 → KSampler。
`SpectrumMOSSImageAdaptive` 与 `EasyCache` 已装在 8189，**不许再下新节点**。

实测（1152×1536，8 步 / cfg 3.0，同一提示词同一种子，基线 29.3 秒）：

| 方案 | 耗时 | 收益 | 画质 |
|---|---|---|---|
| **基线（不挂）** | 29.3 s | — | — |
| **`SpectrumMOSSImageAdaptive`** | **23.1 s** | **-21%** | 肉眼无差 ✅ 推荐默认 |
| `SpectrumMOSSImageManual` | 22.1 s | -25% | 需手调参数，默认值偏软 |
| `EasyCache`（reuse 0.2） | 21.9 s | -25% | ❌ 眼睛高光偏亮，脸部对比变硬 |

```python
"40": {"class_type": "SpectrumMOSSImageAdaptive",
       "inputs": {"model": CHAIN,                 # LoRA 链的最后一环
                  "warmup_steps": 8, "detail_guard_steps": 8, "tail_actual_steps": 2,
                  "post_guard_horizon_cap": 6, "window_size": 2.0, "flex_window": 0.5,
                  "cache_device": "main_device", "error_tolerance": 1.0,
                  "debug": True, "warn_unverified_sampler": False}},
"9":  {"class_type": "KSampler", "inputs": {"model": ["40", 0], ...}}
```

推荐默认值就是上表这组：`warmup_steps 8 / detail_guard_steps 8 / tail_actual_steps 2 /
window_size 2.0 / flex_error(=error_tolerance) 1.0 / cache_device main_device`。
`debug: true` 会在日志里打每步是"真算"还是"复用"，第一次接上看一眼再关。

脚本：`%USERPROFILE%\Documents\ds\w\_h3dl\test_speed.py`（三组加速方案同条件对照）。

**注意**：加速节点只对**多步**有效。4 步快档挂上去收益接近 0（步数太少，warmup 就吃掉了），
别在快档上浪费时间。

## 图像编辑：MOSS 自己的 edit LoRA 不可靠，走千问 2.1 蒙版重绘

实测 4 个用例只成功 1 个：

| 指令 | denoise | 结果 |
|---|---|---|
| 改成夜晚 + 单盏台灯 | 1.0 | ✅ 成功 |
| 换背景成海滩 | 1.0 | ❌ 人物消失 |
| 换背景成海滩（要求保留人物） | 0.85 | ❌ 变成真人沙滩照 |
| 换黑连衣裙 | 0.75 | ❌ 崩成鳞片噪声 |

### 千问 2.1 蒙版重绘（唯一可靠的本地改图路径）

模型三件套：`qwen_image_2.1_nvfp4` + `qwen3vl_8b_w4a8`（`CLIPLoader type=qwen_image`）+
`qwen_image_2.1_vae_bf16`，装在 8189。

**两条铁律（都是实测撞出来的）**：

1. **`denoise` 必须 1.00**。0.35 / 0.50 / 0.70 会完整保留原图但**完全无视指令**
   （改衣服不变、改光照不变）；1.00 才真的执行指令。
2. **必须用 mask + `VAEEncodeForInpaint`**。不用 mask 直接全图 1.00 重绘，
   画风会整体漂（二次元被改成真人）。

**mask 必须羽化**。硬边 mask 会在边界留一道**白线**（这是这张图上唯一被问过两次的问题）：

```python
from PIL import Image, ImageDraw, ImageFilter
mask = Image.new("L", (W, H), 0)
ImageDraw.Draw(mask).polygon(pts, fill=255)      # 画你要改的区域
mask = mask.filter(ImageFilter.GaussianBlur(radius=28))   # 羽化，12–16 是下限，28 最干净
mask.save(os.path.join(INPUT_DIR, "edit_mask.png"))
```

`grow_mask_by: 24` 再往外扩一圈，让接缝落在被改区域的**外侧**，而不是压在边缘上。

```python
g = {
  "1": {"class_type": "UNETLoader", "inputs": {"unet_name": "qwen_image_2.1_nvfp4.safetensors", "weight_dtype": "default"}},
  "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen3vl_8b_w4a8.safetensors", "type": "qwen_image", "device": "default"}},
  "3": {"class_type": "VAELoader", "inputs": {"vae_name": "qwen_image_2.1_vae_bf16.safetensors"}},
  "4": {"class_type": "LoadImage", "inputs": {"image": "edit_ref.png"}},
  "8": {"class_type": "LoadImageMask", "inputs": {"image": "edit_mask.png", "channel": "red"}},
  "5": {"class_type": "TextEncodeQwenImageEdit",
        "inputs": {"clip": ["2",0], "prompt": "去掉上衣，只留黑色项圈和裙子的肩带", "vae": ["3",0], "image": ["4",0]}},
  "6": {"class_type": "VAEEncodeForInpaint",
        "inputs": {"pixels": ["4",0], "vae": ["3",0], "mask": ["8",0], "grow_mask_by": 24}},
  "7": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["2",0], "text": "白边, 亮边, 接缝, 边框, 变形"}},
  "9": {"class_type": "KSampler",
        "inputs": {"model": ["1",0], "seed": SEED, "steps": 24, "cfg": 2.5,
                   "sampler_name": "euler", "scheduler": "simple",
                   "positive": ["5",0], "negative": ["7",0], "latent_image": ["6",0], "denoise": 1.0}},
  "10": {"class_type": "VAEDecode", "inputs": {"samples": ["9",0], "vae": ["3",0]}},
  "11": {"class_type": "SaveImage", "inputs": {"images": ["10",0], "filename_prefix": "edit"}},
}
```

- 参数：**24 步 / cfg 2.5 / euler / simple / denoise 1.0**，约 95–120 秒。
- 负向词专治接缝：`白边, 亮边, 接缝, 边框, 变形`——这四个词是消白线的主要手段。
- 提示词用**中文自然语言**，写"去掉什么、保留什么"，不是 tag 串。
- 脚本：`%USERPROFILE%\Documents\ds\w\_h3dl\test_edit_feather.py`（羽化版）、
  `test_edit_mask.py`（硬边对照）、`test_edit_denoise.py`（denoise 四档对照）。

**做不到的**：改姿势。蒙版重绘只能在同一构图内换内容，要换姿势必须重新出图。

## 已知坑

| 现象 | 原因 | 处置 |
|---|---|---|
| **整张绿噪声** | 加了 `ModelSamplingSD3`，或用了旧 `MOSSImage*` 加载器 | 只用原生 `UNETLoader` + `CLIPLoader(type=moss_image)` |
| **ComfyUI 起不来，报 `No module named 'filelock'`** | 用了系统 Python312 | 改用 `local-sd\venv\Scripts\python.exe` 启动 |
| **权重语法无效** | MOSS **不接受** `(tag:1.2)` 这类 ComfyUI 权重语法 | 想强化就重复 tag 或换描述，别写权重 |
| **多人角色互相染色 / 动作错配** | 用「左中右分段」写法 | 改 JSON layout，每个角色独立 bbox |
| **脸被一块黄色方块糊住** | deband LoRA + DMD 0.28 + 14–20 步 | 低步数下 deband 洗不干净，别这么配 |
| 负向词没反应 | 快速档 / 省时版 cfg 1.0（无 negative 分支） | 正常现象；要负向生效走**日常档 8 步 cfg 3.0**（11 秒）或 25 步 cfg 2.5 |
| **脚趾糊 / 脚掌翻 / 手指分叉** | MOSS 手脚固有弱点 | **抽 4–6 张挑**，别改构图去避让 |
| **手部镜头崩** | 蒸馏档固有损失 | 抽卡挑；实在不行用千问蒙版重绘 |
| **2 GB 的 base_dmd2 加载失败** | 它是 LoRA 不是模型，放进了 `diffusion_models/` | 放回 `loras/moss_speed/`，配 `moss_image_base_int8_convrot` |
| **加速 LoRA 混用后崩** | base 用 sft 的 4step_v2，或反过来 | 按「加速 LoRA 和底模是硬编配」那张表对 |
| **4step_v2 出图发灰** | 和 8 步 dmd2 同时挂了 | 只挂一个加速 LoRA |
| **改图时 mask 边界有一道白线** | 硬边 mask，接缝压在边界上 | mask 做 `GaussianBlur(radius=28)`，`grow_mask_by: 24`，负向加 `白边, 亮边, 接缝, 边框, 变形` |
| **改图指令完全不生效（图没变）** | `denoise` 用了 0.35–0.70 | 必须 **1.00**；不生效不等于模型不行 |
| **换衣服后画风从二次元变真人** | 没用 mask，全图重绘 | 走 `VAEEncodeForInpaint` 蒙版重绘 |
| **人物变成发蜡塑料感** | `anireal_moss_lora_v1` 和 `dlss5_erhu` 叠在一起 | 两者永远不叠，选一个 |
| **DLSS5 挂了像没挂** | 强度 0.50 | 只有 0.90 有可见效果，1.10 过曝成漆面 |
| **找不到刚出的图** | 8189 输出到 `ComfyUI-moss\output`，8188 输出到 `ComfyUI\output` | 按引擎分辨；脚本里写死对应 `SRC` 路径 |
| **角色 LoRA 挂着却完全不锁人** | 目录/文件名与底模不一致，或把 `Hsin` 误判成别的角色 | 先跑 `scripts/probe_lora.py`；`Hsin = 心 = 心月狐`；`daniya_juexing` 是 krea2，在 MOSS 上靠完整外形描述 |
| **静态图超分报 missing_node_type** | 在 8189 调用了 8299 的 `ImageUpscaleWithModelBatched` | 改用核心 `ImageUpscaleWithModel + ImageScale`，见 refs 01 |
| 画面偏暗偏平 | 换了 Kromoss 底模 | Kromoss 已删；它带训练集水印且会把 BA 画风带跑 |
| **出图偏软/塑料** | 旧 8189 的通用加载器（非原生 MOSS 节点） | 走原生 `UNETLoader`；8189 本身没问题，脚本里 `BASE` 指 8189 也能出好图 |

## 调用

```powershell
$py = "%USERPROFILE%\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe"
$s  = "%USERPROFILE%\.dsh\skills\moss-image\references\run_moss.py"

# 日常档（8 步 / cfg 3.0 / 约 11–16 秒，负向生效）—— 脚本默认就是这个
& $py $s --prompt "best quality, highres, rio \(blue archive\), blue archive, 1girl, solo, ..."

# 快速档（4 步 / cfg 1.0 / 约 3–9 秒，负向失效）
& $py $s --prompt "..." --step 4 --cfg 1.0

# 多人（JSON layout 文件）
& $py $s --layout C:\path\to\people.json

# 慢速档（25 步 / 80 秒）
& $py $s --prompt "..." --quality

# 换尺寸、出其他 IP 的原作画风
& $py $s --prompt "..." --size 1024x1024 --no-ba
```

输出落在 `ComfyUI\output\`（8188）；脚本返回 `{"files":[...], "secs":..., "steps":..., "cfg":..., "seed":...}`。

### 8189 + community 栈（实测主力，批量出图直接改这个脚本）

```powershell
$py = "%USERPROFILE%\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe"
& $py "%USERPROFILE%\Documents\ds\w\_h3dl\gen_ero5.py"
```

`gen_ero5.py` 里改三处就能复用：`BASE`（默认 `http://127.0.0.1:8189`）、
`STYLE`（风格 LoRA 列表）、`JOBS`（每张图的 `name` / `who` / `pose` / `char` / `seed`）。
它自带 `OUT` / `SRC` 两个路径常量，`SRC` 必须指向 **`ComfyUI-moss\output`**（8189 的输出目录），
指错了会找不到刚出的图。

## 和其他模型怎么分工

| 需求 | 选谁 |
|---|---|
| **出图主力（角色 + 场景 + 光影）** | **MOSS 日常档（8 步 / cfg 3.0 / 约 11 秒）** + community 四档配方；只要速度就退快速档 4 步 |
| **批量出图提速 21%** | 日常档 + `SpectrumMOSSImageAdaptive`（肉眼无差） |
| 多人同框、精确控位 | MOSS + JSON layout |
| 宏大空间、纵深、体积光 | MOSS + `immense scale` + `atmospheric perspective` |
| 图生图的二次生成（修结构） | Krea 2（`krea2_turbo_anime_fp8_e4m3`，8 步 / 25–45 秒） |
| **改图（换衣/去衣/换背景/加物体，构图不变）** | **千问 2.1 蒙版重绘（24 步 / cfg 2.5 / denoise 1.00 / 羽化 28 / 约 95 秒）** |
| 手/脚局部修 | 千问 2.1 蒙版重绘（同上，mask 只框手脚） |
| 改姿势 | 谁都不行，必须重新出图 |
| 角色参考一致性 | MOSS Base + `moss_image_charref_v2`，或按 `references/02-LoRA底模与角色表.md` 选**已验证为 MOSS 架构**的角色 LoRA；没有匹配项就写完整外形描述 |
| **1152×1728 大图 → 2304×3456** | 8189 日常档出图 + `scripts/ups_generic.py`（核心 `ImageUpscaleWithModel + ImageScale`，约 9 秒/张） |
| 让它动起来 | H3 视频引擎（8299），见技能 `h3-production` |

## 社区来源

- 底模：[OpenMOSS-Team/MOSS-Image-SFT](https://huggingface.co/OpenMOSS-Team/MOSS-Image-SFT)
- 官方 User Guide：[USERGUIDE_ZH.md](https://github.com/OpenMOSS/MOSS-Image/blob/main/USERGUIDE_ZH.md)
- dmd2 加速 LoRA：[lodestones/Kromoss](https://huggingface.co/lodestones/Kromoss) 附带的 `8-steps-dmd2-lora`
- anime LoRA：[axiomofmind/Moss-image-anime-lora](https://huggingface.co/axiomofmind/Moss-image-anime-lora)
