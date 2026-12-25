# 07 · LoRA 训练

## 先问：真的需要训吗

按成本从低到高试：

1. **sref**（一张参考图，0.6）——立刻能用，管"画法"。
2. **moodboard**（十几张图）——管"整套审美"。
3. **官方 9 个风格 LoRA**——管"已知画风"。
4. **训 LoRA**——只有前三样都做不到时才值得：固定角色、固定产品、固定笔触、固定构图习惯。

判据：如果你能说出"我要它每次都出现**这个东西**（这张脸/这个杯子/这种笔触）"，才训。只想"更好看"不要训。

## 路线一：Krea 官方 Training（托管）

- 入口：krea.ai/train（Krea 2 支持训风格/角色）。
- 数据：**最少 3 张**，10–30 张明显更好；同一风格/角色/物体。
- 产出：一个 **style code**，训练几分钟可用；能用在 Flux / Edit / Enhancer / 视频侧。
- 优点：零配置、不占显存、和托管模型对齐。
- 缺点：黑盒、不能改 rank/lr、不能导出权重、强依赖账号套餐。
- 数据集纪律：光照/色温/分辨率统一；角色要含多种姿势与表情；风格要含多种题材（否则只学会那几张）。

## 路线二：musubi-tuner（本地，推荐给要权重的人）

Krea 2 已被 musubi-tuner 支持（`networks.lora_krea2`），这是目前社区主流。

**核心参数（社区验证值）**

| 项 | 值 | 说明 |
|---|---|---|
| 底座 | `krea2_raw_bf16` | 只在 RAW 上训 |
| 网络模块 | `networks.lora_krea2` | 作用于 DiT 全部 Linear |
| rank / alpha | 24–32 / 同值 | 角色 24 起，风格 16–24 |
| 学习率 | 1e-4 | adamw8bit |
| 精度 | bf16 + gradient checkpointing + SDPA | 省显存 |
| batch | 1 | 12.9B 没得选 |
| 分辨率桶 | 1024 | 配合 1024 训练 |
| timestep 采样 | `krea2_shift`（分辨率感知） | 或固定 shift 2.5 |
| 步数 | 1.5k–4k（角色），4k–8k（风格） | 看收敛，别死记 |

**命令骨架**

```bash
accelerate launch --mixed_precision bf16 src/musubi_tuner/krea2_train_network.py \
  --pretrained_model_name_or_path ./krea2_raw_bf16.safetensors \
  --dataset_config dataset.toml \
  --network_module networks.lora_krea2 \
  --network_dim 24 --network_alpha 24 \
  --learning_rate 1e-4 --optimizer_type adamw8bit \
  --mixed_precision bf16 --gradient_checkpointing \
  --timestep_sampling krea2_shift --weighting_scheme none \
  --max_train_steps 3000 --save_every_n_steps 500 \
  --output_dir ./out --output_name my_style
```

（flag 名以你装的 musubi 版本为准；`--help` 里搜 `krea2`。）

**dataset.toml**

```toml
[general]
resolution = [1024, 1024]
caption_extension = ".txt"
batch_size = 1
enable_bucket = true
bucket_no_upscale = true

[[datasets]]
image_directory = "./dataset/10_mystyle"
num_repeats = 4
```

**caption 怎么写**

- **自然语言**，和推理时的提示词同一种语法（这模型的 TE 是 Qwen3-VL，不是 CLIP）。
- 每张写"这张图里**独有**的东西"，不要写共性（共性让模型自己学）。
- 触发词放句首：`mystyle, a woman reading by a rainy window, …`。
- 角色：`t0by man, front view, smiling, in a park, …`——**视角/表情/场景要写**，否则角色会和背景绑死。
- 别写 `masterpiece, best quality`——它们不携带信息，只会稀释 caption。

## 路线三：AI Toolkit / ostris（参考图条件 LoRA）

想让模型"看着一张图生成"（风格迁移、编辑、主体参考），用的是 **reference-image 训练路线**：

- AI Toolkit 的 Krea 2 reference-image trainer；
- ostris 的 `Krea2OstrisEdit` 单文件 pipeline（无参考图时退化成普通 T2I）；
- ComfyUI 侧对应 `ComfyUI-Krea2-Ostris-Edit` 自定义节点；
- 官方 `krea2_style_reference.safetensors` 就是这条路线产物的代表。

这类 LoRA 的用法和普通 LoRA 不同：需要把参考图编码进 conditioning（见 06 的 style reference 工作流），强度通常 0.5。

## 训练集构建

| 类型 | 张数 | 关键 |
|---|---|---|
| 角色 | 15–40 | 多角度、多表情、多光照；背景要杂（防背景泄漏） |
| 风格 | 20–60 | 同一画风的不同题材；不要全是同一主体 |
| 物体/产品 | 10–25 | 多角度 + 多场景；纯白底不要超过 1/3 |
| 概念（姿势/体型/材质） | 30–100 | 覆盖要广，否则学成"某一张" |

**预处理**：统一短边到 1024（或训练桶尺寸），保留原比例；不要过度锐化；不要用 AI 生成的图当训练集（会把上一代的缺陷学进去）。

## 过拟合信号

- 不管什么 prompt 都出现训练集里的背景/服装 → 背景泄漏，caption 补场景描述或裁掉。
- 脸部僵硬、角度只会正面 → 数据角度太单一。
- 风格 LoRA 把内容也改掉（画什么都变成那张画）→ rank 太大或步数太多，降 rank 到 16。
- 8 步 Turbo 上出网格纹 → LoRA 在 RAW 上过训，减步数或降 alpha。

## 验证协议

1. 每 500 步导出一个 ckpt。
2. 固定一组 6 条 prompt（角色 3 条 + 场景 2 条 + 反向 1 条），固定 seed。
3. **在 Turbo（8 步 / cfg 1）上**跑，因为交付就是 Turbo。
4. 看三件事：像不像、崩不崩、风格有没有污染内容。
5. 选"最像且最不崩"的那一档，不要选"最像"。

## 8GB 的现实

- **训不动 12.9B**。bf16 权重就 25.8GB，8bit 优化器状态 + 激活还要叠加。
- 可行路径：云端 24–80GB（A100/H100/4090 24G 勉强）；或 4bit 底座 + rank 8 + 全 offload（速度慢到不可用）。
- 结论：**本地只做推理，训练上云或走官方 Training**。
