---
name: krea2
description: Krea 2（K2 / krea2）全栈知识库：判断该不该用、在 Medium/Large/Turbo/RAW 之间选、写提示词、用风格参考(sref)、moodboard、Generative Sliders、调 Krea API（krea-2/medium|large，参数与计价）、在 ComfyUI 本地跑开源权重（fp8_scaled / int8_convrot / int4、qwen3vl_4b 文本编码器、qwen_image_vae、CLIPLoader type=krea2）、训 LoRA（musubi-tuner / AI Toolkit / 官方 Training）、量化与显存取舍、故障排查、许可证。当用户提到 Krea 2、K2、krea2、Krea 2 Turbo、Krea 2 RAW、krea.ai 出图、krea2 工作流/节点、krea2 LoRA、krea2 报错、krea2 参数（steps、cfg、sampler、shift、resolution）、风格参考、moodboard、这个 12.9B 开源图像模型，或只是要"本地跑一个审美好的开源出图模型"时使用。
---

# Krea 2 总纲

这是 Krea 2 的常驻知识。先在这里做判断，细节按文末路由表去读 `references/`。

## 一句话定位

Krea 2 是 Krea 从零训的**审美优先**图像基础模型（12.9B 单流 MMDiT）。2026-05-12 上线托管版（Medium / Large / Turbo），2026-06 开源 **RAW / Turbo** 两套权重。它不是"理解力最强"的模型，而是**风格与质感最不像通用 AI 味**的那一类：给它一个模糊种子，它会在一组审美上展开，而不是把一句话钉死成一张图。

## 版本速查

| 版本 | 性质 | 分辨率 | 步数 / CFG | 最擅长 | 在哪用 |
|---|---|---|---|---|---|
| Krea 2 **Medium** | 托管，重度后训练 | 1K | 界面默认 | 插画、动画、绘画、稳定通用 | krea.ai/image、API `krea-2/medium` |
| Krea 2 **Large** | 托管，Medium 的 2×+ 体量，后训练更轻 | 1K | 界面默认 | 写实、生纹理、运动模糊、最"生"的输出 | krea.ai/image、API `krea-2/large` |
| Krea 2 **Turbo**（托管） | 蒸馏 | 1K | ~4s，2 credits | 快速试方向、图形/插画草稿 | krea.ai/image、API `krea-2/medium-turbo` |
| **RAW**（开源） | 未蒸馏基座 | 1K–2K | **52 步 / CFG 4.5** | 微调、训 LoRA、要多样性 | ComfyUI、diffusers、musubi |
| **Turbo**（开源） | 8 步蒸馏 | 1K–2K（模板可到 2K） | **8 步 / CFG 1**（euler + simple） | 本地日常出图；RAW 训的 LoRA 直接挂 | ComfyUI、diffusers |

口径：开源侧的"52 步 / CFG 4.5 / 8 步 / CFG 1"来自 ComfyUI 官方教程与 HF 讨论区的官方换算（Turbo→RAW：8 步改 52 步、cfg 1 改 4.5、ConditioningZeroOut 换成真 negative）。托管版步数不公开，用界面默认值。

## 三秒决策

1. **只是想要一张好看的首图 / 探风格** → Turbo（本地）或 Medium（托管），同一提示词先跑 3–4 张看分叉。
2. **要写实质感、胶片颗粒、运动模糊、皮肤细节** → Large（托管）或 RAW（本地，52 步）。
3. **要压风格/角色一致性** → 风格参考（sref）或 moodboard，别靠形容词堆。托管最多 4 张 sref、1 个 moodboard。
4. **要训东西** → 永远在 **RAW 上训**，在 **Turbo 上推理**（同一 LoRA 直接通用）。
5. **要"改这张图"** → 不是 Krea 2 的主场；Krea 3（编辑模型）或 Qwen-Image-Edit 系。
6. **只有 8GB 显存** → Turbo + int8_convrot / int4，别碰 RAW bf16；见 `references/06-ComfyUI本地.md`。

## 本地最小可用参数（ComfyUI）

```
UNETLoader   krea2_turbo_fp8_scaled.safetensors   (8GB 卡改 int8_convrot / int4)
CLIPLoader   qwen3vl_4b_fp8_scaled.safetensors   type = krea2      ← 必须
VAELoader    qwen_image_vae.safetensors
CLIPTextEncode(正向) → KSampler(steps 8, cfg 1.0, euler, simple, denoise 1.0)
负向 = ConditioningZeroOut（cfg 1 时负向词本来就不读）
```

- 分辨率：边长对齐 **16**；1024² 起步；2K 用 megapixels=2.0（模板的 ResolutionSelector）。
- 要让负向词生效：cfg 提到 1.5–2.5，画质会掉一点，别超过 3。
- 换 RAW：steps 52、cfg 4.5、负向接真实 CLIPTextEncode。
- 风格参考：`krea2_style_reference.safetensors` + `TextEncodeQwenImageEditPlus` + `FluxKontextMultiReferenceLatentMethod(index_timestep_zero)` + `ModelSamplingFlux(1.15, 0.5)`；LoRA 强度 **0.5** 上下，参考图先缩到 ~0.25MP。

## 五个最贵的坑

1. **cfg 1 配负向词**：不生效，白写。蒸馏模型不吃 CFG。
2. **拿 tag 串当提示词**（`1girl, solo, masterpiece`）：它的文本编码器是 Qwen3-VL-4B，吃**自然语言**；tag 串只会让画面变糊变平均。
3. **以为它能做忠实编辑/构图控制**：Krea 2 是"首图生成器"，不是 Kontext。
4. **sref 强度拉满**：一致性上去了，画面会碎（网格纹、塑料感）。0.5–0.6 起步。
5. **12.9B 权重 + 8GB 显存直接上 bf16**：不是慢，是爆。

## 本机事实（会变，用前先核）

- 机器：RTX 5060 Laptop，**8GB** 显存；ComfyUI 在 `%USERPROFILE%\Documents\ds\w\ComfyUI`，venv 在 `...\local-sd\venv`，额外模型路径含 `...\local-sd\models`。
- 已有权重：`krea2_raw_fp8_scaled.safetensors` (12.24GB)、`krea2_turbo-int4_convrot.safetensors` (6.43GB)、`qwen3vl_4b_fp8_scaled`、`qwen_image_vae`、`krea2_style_reference`、`BetterRealism_krea2`、`breast_size_v2_krea2_loraholic` 等。
- 跑图脚本：`%USERPROFILE%\Documents\ds\w\scripts\comfy-run-krea2.mjs`（v2：profile / RAW / sref / i2i / 元数据），自检 `krea2-smoke.mjs`；作业模板在 `%USERPROFILE%\测试\.krea\jobs\`。
- 实测：RAW fp8 + 2 个 LoRA，768×1152、14 步约 **131s**（~8.8s/步，含 ~11s 换入）。8GB 卡批量永远设 1。

## 路由表

| 你要干的事 | 读这个 |
|---|---|
| 版本、发布时间、能力边界 | `references/01-模型谱系与版本.md` |
| 为什么它长这样、量化怎么选 | `references/02-架构与量化.md` |
| 写提示词 / 调 creativity / 出图不像 | `references/03-提示词方法论.md` |
| sref、moodboard、sliders、LoRA 叠加 | `references/04-风格控制.md` |
| 调 API、算钱、异步任务、webhook | `references/05-API与计费.md` |
| ComfyUI 本地部署、节点、显存、速度 | `references/06-ComfyUI本地.md` |
| 训 LoRA（托管 / musubi / AI Toolkit） | `references/07-LoRA训练.md` |
| 这台机器上的路径、脚本、作业格式 | `references/08-本机环境手册.md` |
| 运行器 v2 的字段、profile、模板、退出码 | `references/11-运行器与作业格式.md` |
| 提示词多长、token 怎么算、什么语法无效 | `references/12-提示词规格与上限.md` |
| 报错、糊、碎、色偏、OOM | `references/09-故障排查.md` |
| 许可证、商用红线、和别的模型怎么选 | `references/10-许可与选型.md` |

## 引用纪律

- 官方文档可直连镜像：`krea.mintlify.dev/docs/...`（同 www.krea.ai/docs）；ComfyUI 侧：`docs.comfy.org/tutorials/image/krea/krea-2`。
- 官方权重说明：`Comfy-Org/Krea-2` 的 README（文件布局、LoRA 触发表）。
- 社区经验（采样器、sref 强度、参考图缩放）标为"社区"；与官方冲突时，以 ComfyUI 模板里的实际节点值为准。
