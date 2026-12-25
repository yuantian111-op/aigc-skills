# 06 · ComfyUI 本地部署

## 文件该放哪

```
ComfyUI/
├── models/
│   ├── diffusion_models/
│   │   ├── krea2_turbo_fp8_scaled.safetensors      # 推荐起点（~12GB）
│   │   ├── krea2_turbo_int8_convrot.safetensors    # 8–12GB 卡更稳
│   │   ├── krea2_turbo_nvfp4.safetensors           # 50 系
│   │   ├── krea2_raw_fp8_scaled.safetensors        # 训练/要质感
│   │   └── krea2_raw_bf16.safetensors              # 24GB+
│   ├── text_encoders/
│   │   ├── qwen3vl_4b_fp8_scaled.safetensors       # 必须
│   │   └── qwen3vl_4b_bf16.safetensors
│   ├── vae/
│   │   └── qwen_image_vae.safetensors              # 必须
│   └── loras/
│       ├── krea2_style_reference.safetensors
│       └── krea2_{darkbrush,dotmatrix,...}.safetensors
```

**三件套缺一不可**：DiT + `qwen3vl_4b` + `qwen_image_vae`。用错 VAE 会直接出灰图/噪点；用错 TE 会报 12 层维度错误。

## 最小图（T2I）

```
UNETLoader(krea2_turbo_*.safetensors)
CLIPLoader(qwen3vl_4b_fp8_scaled.safetensors, type="krea2")   ← 类型必须 krea2
VAELoader(qwen_image_vae.safetensors)

CLIPTextEncode(正向)  ─┐
CLIPTextEncode(负向)  ─┤ 或 ConditioningZeroOut(正向)
EmptyLatentImage(w, h, 1)
        ↓
KSampler(model, +, −, latent, seed, steps=8, cfg=1.0, euler, simple, denoise=1.0)
        ↓
VAEDecode → SaveImage
```

## 参数表

| 场景 | 模型 | steps | cfg | sampler | scheduler | 备注 |
|---|---|---|---|---|---|---|
| 日常 | Turbo | **8** | **1.0** | **euler** | **simple** | 官方模板值 |
| 要负向词 | Turbo | 8–10 | 1.5–2.5 | euler | simple | 画质略降 |
| 多样性/质感 | RAW | **52** | **4.5** | euler | simple | 官方换算值 |
| 快速草稿 | RAW | 20–28 | 3.5–4.5 | euler | simple | 只用于看构图 |
| 社区偏好 | 两者 | — | — | `er_sde` | simple | 边缘更干净，风格更平 |

- **Turbo 加步数没有收益**（蒸馏锁死 8 步）；加步只会在 8 步后做无意义的细化。
- **RAW 低于 30 步**会脏；52 步是官方给的保守上限，40–52 之间按时间预算取。
- `dpmpp_2m` 这类多步采样器在整流流模型上不占优，别浪费时间。

## 分辨率

- 边长 **16 对齐**（VAE 8× × patch 2×）。
- 原生范围 **1K–2K**；官方模板用 `ResolutionSelector`，**megapixels=2.0** 即 2K。
- 常用实用尺寸：`1024×1024`、`832×1216`（2:3）、`1216×832`、`768×1152`（省显存）、`1536×1024`。
- **非 16 对齐**会被 ComfyUI 静默裁到对齐值，构图会偏。
- 2K 解码容易 OOM：VAE Decode 用 **Tiled**（`VAEDecodeTiled`），tile 512、overlap 64 起步。

## 负向与 CFG

- `cfg=1` → KSampler 不做 CFG → 负向分支被完全忽略（官方的 `ConditioningZeroOut` 就是这个意思）。
- 想让负向生效，cfg 必须 >1。Turbo 在 1.5–2.5 还能看，3 以上开始过曝、线条硬化。
- 更好的替代：把约束写进正向（"single subject, hands visible"），或挂解剖/手部 LoRA。

## RAW 的 shift

RAW 是**分辨率感知动态 shift**。ComfyUI 里用：

```
ModelSamplingFlux(max_shift=1.15, base_shift=0.5, width, height)
```

接在 UNETLoader 与 KSampler 之间（LoRA 之前或之后都行，接在 LoRA 前更常见）。官方的 style-reference 模板就是这么接的。1024² 下等效离散 shift ≈ 2.5（musubi 训练侧的推荐值）。

Turbo 不需要手动 shift（内部固定 mu=1.15）。

## LoRA 链

```
UNETLoader → [ModelSamplingFlux] → LoraLoaderModelOnly(风格 0.7) → LoraLoaderModelOnly(体型 3.0) → KSampler
```

- Krea 2 的 TE 是冻结的，所以用 **LoraLoaderModelOnly**（官方模板也是这个），不需要 LoraLoader 同时改 clip。
- 强度：风格类 0.6–1.0；概念/体型类 1.5–4.0（社区常见）；超过 4 基本是"用 LoRA 硬怼"，会牺牲构图。
- 顺序：风格在前、内容在后；两个同类型 LoRA 叠加时把强的放后面。

## 风格参考工作流（INT8 模板）

节点顺序（照抄即可）：

```
LoadImage(ref)
  → TextEncodeQwenImageEditPlus(clip, prompt, vae?, image)   # 图 + 文本联合编码
  → FluxKontextMultiReferenceLatentMethod("index_timestep_zero")
  → CFGGuider(model, positive, negative=ConditioningZeroOut, cfg=1)
  → SamplerCustomAdvanced(noise=RandomNoise, guider, sampler=KSamplerSelect("euler"),
                          sigmas=BasicScheduler("simple", 8, 1), latent=EmptyLatentImage)
  → VAEDecode → SaveImage

model = UNETLoader(krea2_turbo_int8_convrot) → LoraLoaderModelOnly(krea2_style_reference, 1.0)
        → ModelSamplingFlux(1.15, 0.5, w, h)
```

实测要点：
- LoRA 强度 **0.5** 比 1.0 稳（1.0 出网格纹/塑料感）。
- 参考图缩到 **~0.25MP** 再喂，比原图更准。
- 参考图 1–2 张；两张时把"主体风格"和"色彩风格"分开给。
- **参考图的主体也会被带进来**，不只画风。实测：蓝发女仆参考 + "悬崖灯塔"提示 → 出"灯塔 + 蓝发女仆"。只想借画风就选无强主体的参考图，或把强度降到 0.35–0.45。

## 显存策略（8GB 实测）

| 手段 | 效果 |
|---|---|
| int4_convrot（6.4GB） | 8GB 的默认档：832×1216/8 步 **22.9s** |
| int8_convrot（12.6GB） | 同参数冷启动 **46.8s**、热缓存 **29.0s**（int4 22.9s）；12GB+ 才划算 |
| `--lowvram` | 更激进的分层换入，慢但能跑 |
| `--reserve-vram 1` | 给系统留 1GB，防驱动重置 |
| batch 固定 1 | 批量在 8GB 上必然 OOM |
| TE 用 fp8（5GB） | bf16 是 8GB，直接吃满 |
| 2K 用 tiled VAE | 避免解码阶段 OOM |
| 关掉 preview/其它模型 | ComfyUI 不会自动卸载，手动 unload |

**预期速度（RTX 5060 Laptop 8GB，实测/外推）**

| 配置 | 尺寸 | 步数 | 时间 |
|---|---|---|---|
| RAW fp8 + 2 LoRA | 768×1152 | 14 | ~131s（8.8s/步） |
| Turbo int4 | 1024×1024 | 8 | ~40–60s |
| Turbo int4 | 832×1216 | 8 | **22.9s**（2026-10-18 实测，int8 同参数 46.8s） |
| Turbo int4 | 1536×1024 | 8 | ~120–150s |
| RAW fp8 | 832×1216 | 28 | **~4.3 min 采样**（总 394s，含 120s 冷启动） |
| RAW fp8 | 832×1216 | 52 | ~8 min（外推） |

**int4 vs int8 同条件对比（832×1216 / 8 步 / seed 5150 / 同一提示词）**

| 模型 | 体积 | 冷启动 | 热缓存 | 观感 |
|---|---|---|---|---|
| int4_convrot | 6.43GB | **22.9s** | ~23s | 边缘更硬、对比更强 |
| int8_convrot | 12.57GB | 46.8s | **29.0s** | 更柔、雾感更重 |

两者都会在衣服上乱写字、把霓虹写成伪汉字；画质差距远小于速度差距。**8GB 上默认 int4。**

**Turbo vs RAW（同 seed / 同提示词 / 832×1216）**

| 模型 | 步数 | 采样耗时 | 观感 |
|---|---|---|---|
| Turbo int4 | 8 | ~23s | 更图形化、边缘更硬、霓虹干净、衣服上有可辨认字母 |
| RAW fp8 | 28 | ~4.3 min | 更电影感：体积光更连贯、暗部层次更多、人物更有"实拍"感、牌子融成光管 |

差 10 倍以上的时间，换来的是"照片感"而不是"更多细节"。迭代用 Turbo，终稿再用 RAW；52 步大约 8 分钟一张。

## 版本要求与常见错

- `CLIPLoader` 没有 `krea2` 类型 → ComfyUI 太旧。需要 0.25+ / nightly，且 `comfyui_workflow_templates` 里有 `image_krea2_*`。
- `Krea2 expects conditioning with 12x2560=30720 features ... but got 2560` → 你挂了普通 qwen3 的 TE，不是 12 层的 qwen3vl。
- 灰图/花屏 → VAE 用错（必须 `qwen_image_vae`）。
- 只有噪点 → cfg 或 sampler 不对，检查是不是把 SDXL 的工作流直接套过来了。
- 模型反复加载 → 显存不够，ComfyUI 在来回换入；降量化或降分辨率。

## 用 API 提交（脚本化）

`POST http://127.0.0.1:8188/prompt`，body `{ prompt: <graph>, client_id }`；节点 id 用字符串，输入用 `["<nodeId>", <outputIndex>]` 引用。然后轮询 `GET /history/{prompt_id}`，`status.completed` 后从 `outputs[*].images[*].filename` 取结果。本机现成脚本见 `references/08-本机环境手册.md`。
