---
name: moss-anime-comic
description: MOSS-Image 的二次元出图规格与连续分镜做法（本机实测）。**分工：本技能管「分镜纪律 + 七段式长提示词 + 画风锁定」，档位参数与 LoRA 栈以 `moss-image` 为准**（2026-11 起走 8189 + community 四档配方）。内容：dmd2 日常档 8 步 / cfg 3.0 / euler（负向生效）与快速档 4 步 / cfg 1.0、25 步 CFG 2.5 er_sde 慢速档（不接 ModelSamplingSD3）、**四档画风配方（Anireal+Aesthetic 自然 / +RealismEnhancer 写实 / Cel-Animation+Lighting 动画 / DLSS5 游戏 CG）**、300–400 字七段式长提示词模板（镜头/前景/中景/背景/光/材质/气氛）、一页一地与移步换景的分镜纪律、手脚入画与抽卡挑图的规则、角色 booru tag 触发、MOSS 架构角色 LoRA（先查键族，不按文件名）、无 LoRA 时完整官方设定描述、CharRef v2 原生参考图做法、1152×1728 大图与 2x 超分，以及踩过的坑（绿噪声、旧 MOSSImage* 节点失效、日文气泡、复制人物、远景拉长腿、权重语法无效、anireal 与 dlss5 不能叠）。当用户要在 MOSS 上画二次元角色、出连续漫画/本子分镜、锁画风、修手崩/画风漂/角色不像，或要写 MOSS 长提示词时使用。
---

# MOSS · 二次元出图与连续分镜规格（8189 主力 / 8188 并存）

本机实测规格。**照抄参数即可复现**；不满意先查「三条铁律」，90% 的问题出自这三条。

> **和 `moss-image` 的分工**：那边是参数与 LoRA 的权威来源（档位、四档配方、加速、蒙版重绘），
> 这边管**怎么画分镜、怎么写长提示词、怎么锁画风**。参数有冲突时以 `moss-image` 为准。

## 零、三条铁律

1. **三档：日常档 8 步 / cfg 3.0 / euler / simple（挂 `moss_8steps_dmd2_lora` 1.0，负向生效）；快速档 4 步 / cfg 1.0（挂 `moss_image_sft_4step_v2.0`，负向失效）；慢速 25 步 / CFG 2.5 / er_sde / sgm_uniform（不挂 dmd2）**。都不接 `ModelSamplingSD3`——旧自定义节点那套 12 步 + shift 5 已经废弃，在 0.44.1 上会直接出绿噪声。dmd2 必须紧跟 UNETLoader，位置最靠前。**注意：dmd2 在 cfg 3.0 下不崩、不过曝**，这是 2026-11-16 实测更正的旧说法（旧版本写"主力档 cfg 1.0"）。cfg 1.0 时负向词失效，别指望它压住错误。**一次画一张、看一眼**——批量出十张再挑，等于把崩的那九张的钱也付了。
2. **画风靠 LoRA 锁，不靠提示词掰**。同一页所有格必须挂同一套风格 LoRA、同一强度。
3. **手脚可以入画，但要留神**。三个高危角度——「前景大特写 / 握细长物 / 双手交叠」——最容易崩，负向词压不住。这三个角度照拍，只是出图后要逐张检查手指数量、关节朝向、脚趾朝向；不合格就多抽几张挑（同提示词换 seed 连出 4–6 张，通常有一两张能用），不要为了避开手脚把构图退到安全区。全崩再考虑换角度，或交给 Qwen 2.1 蒙版重绘（见 `moss-image`「千问 2.1 蒙版重绘」）。

## 一、参数（固定）

```text
模型     moss_image_sft_int8_convrot.safetensors
加载器   UNETLoader + CLIPLoader(qwen3.5_9b_w4a8_gptq, type=moss_image) + VAELoader(flux2-vae_small)
引擎     8189（ComfyUI-moss，实测主力）/ 8188（ComfyUI 0.44.1，并存）
采样     8 步 · cfg 3.0 · euler · simple（日常档，挂 dmd2 1.0，负向生效）/ 4 步 · cfg 1.0（快速档，挂 4step_v2）/ 25 步 · cfg 2.5 · er_sde（慢速）· 不接 ModelSamplingSD3
尺寸     832×1216（竖，单格） / 1216×832（横，远景、门框、双人） / 1152×1728（大图成品，2026-11-26 实测）
LoRA 链   moss_anime_lora 0.60 → [画风 LoRA] → [角色 LoRA] → KSampler
耗时     832×1216 约 11–16 秒/张（8 步档）；1152×1728 约 39.5–48.4 秒/张；2x 到 2304×3456 约 9.1–10.7 秒/张
```

### 风格 LoRA 选择（2026-11 四档实测，详见 `moss-image`）

底座统一 `moss_8steps_dmd2 1.0 → moss_anime_lora 0.60 → ba\moss_ba_style 0.50`，再叠一行：

| 目标画风 | 叠什么 | 强度 |
|---|---|---|
| **自然向（默认）** | `community\anireal_moss_lora_v1` + `community\AestheticMasterpiece` | 0.80 / 0.50 |
| 写实向 | `anireal` + `community\RealismEnhancer` | 0.80 / 0.60 |
| **动画向（最像番剧）** | `community\style-moss-image-base-epoch-10` + `community\LightingSlider` | 0.80 / 0.60 |
| 游戏 CG 光泽 | `community\dlss5_erhu` | 0.90 |
| Blue Archive 平涂 | `ba/moss_ba_mularuru` | 0.80 |
| 鸣潮立绘风 | `wuwa/wuwa_style` | 0.50–0.60 |
| 无风格需求（原生厚涂感） | 不挂 | — |

**可以同挂多个不抢通道的**（线条 / 赛璐璐 / 体积光各司其职），
但 `anireal` 与 `dlss5_erhu` 永远不叠（都是表面质感通道，叠出来是发蜡塑料人）。
这条修正了旧版"只挂一个风格 LoRA"的说法——那个限制在 community 这批上不成立。

## 二、提示词：七段式长模板

MOSS 的文本编码器是 Qwen3.5-9B，官方文档明说能吃 4K token。**二三十个字的提示词等于没写**——模型只能自己乱补，这就是“画风飘、构图乱、身体结构错”的根因。

长度的硬指标：**每格 300–400 字（中文）**，固定七段：

```text
① 镜头   位置 / 视线高度 / 距离几步 / 俯仰
② 前景   一个虚焦的遮挡物，负责纵深（廊柱、桌角、灯笼穗、荷叶）
③ 中景   她：姿态、手放哪里、服装细节、表情
④ 背景   具体陈设（不要写“大厅”，写“八扇山水屏风 + 两盏宫灯”）
⑤ 光     主光从哪来、色温、落在哪、阴影在哪（写成动作：光从右侧窗格切进来，在地板拉出五条光带，她有半张脸在阴影里）
⑥ 材质   缎面/漆面/水/雾/皮肤
⑦ 气氛   浮尘、香灰、涟漪、虫鸣、呼吸
```

结尾固定两段：

```text
画面里只有她一个人，没有第二张脸，没有文字，没有对话框。
<booru tag>，赛璐璐上色，日系漫画
```

### 负向词（最小有效集）

```text
text, speech bubble, japanese text, dialogue, caption, watermark,
two people, duplicate, multiple girls, two faces, another person's face,
deformed hands, malformed hands, fused fingers, extra fingers, six fingers,
extra hand, claw hand, hands in foreground, close-up of hands,
worst quality, bad anatomy, extra limbs, extra fingers, blurry face,
long legs, painterly, soft shading, oil painting
```

CFG 2.5 时负向有效但偏弱；要更强负向用 50 步 / CFG 3.0。

## 三、角色触发

- **必须用英文 booru tag**：`ryuuge kisaki (blue archive)` 能画对，中文名「龙华妃咲」会被当成要渲染的文字，画出海报错字。
- 判定模型认不认识：**同一 tag 换两个 seed 各出一张**——形象一致 = 认识；两张毫不相干 = 不认识。
- 不认识时的症状：模型把名字当排版文字，写成近似错字的海报。
- 没有角色 LoRA 时，tag + 逐字复用的人物描述（发色/瞳色/发饰/服装三件）能做到“同一类型”，做不到“同一张脸”。
- **角色锁先查底模，再看要不要写外形**：`wuwa\wuwa_qingxiao` / `wuwa\suoming` / `wuwa\wuwa_cantarella`
  这类已确认是 MOSS 键族，0.90–0.95 可用；`daniya_juexing` 是 krea2，在 MOSS 上不生效，必须保留完整外形描述。
  完整表与检查脚本见 `moss-image/references/02-LoRA底模与角色表.md`。**`Hsin` = 「心」= 心月狐**，
  `wuwa_hsin` 与 `wuwa_xinyuehu` 是同一角色的两个训练版，别同时挂；`xinyuehu_v2` 是 krea2。
  **两套命名（`wuwa_x` 与裸 `x`）不要同时挂。**
- 锚定角色的四个字段（发色渐变、瞳色、记号/配饰、体型）**每格逐字复用**，
  这套写法是 H3 接力片段的锚图基础，见 `h3-production` refs 11 §10。

## 四、连续分镜纪律

1. **一页 = 一个地点**。四格只在同一处，背景里 2–3 个固定陈设（窗、烛台、书架）必须每格都在。
2. **换景放页与页之间**，用上一页最后一格的“跟上来/别转过去”带走，下一页才出现在新地点。不要一格一景。
3. **页内只许变三样**：机位高度（站→压低→蹲下→不动）、距离（三步→两步→一步）、她的小动作。
4. **背景句逐字复用**。写“大殿”会被当成新地点；写“靠窗长案 + 三扇格子窗 + 左烛台 + 右书架”才是同一间。
5. **留一格没有台词**，只放一个听觉细节（水滴、虫鸣），下一页的台词才有落点。
6. 尺度节奏：第一格全景 → 中景 → 近景 → 极近。手和脚可以进最后一格，但因为极近景里手脚占的面积最大、缺陷也最显眼，那一格出图后要单独检查手指与脚趾；第二张脸仍然不要出现。

## 五、角色一致性：CharRef v2（原生）

```text
UNETLoader  moss_image_base_int8_convrot.safetensors   ← 用 Base
  → LoraLoaderModelOnly  moss_image_charref_v2.safetensors  1.0
CLIPLoader  qwen3.5_9b_w4a8_gptq (type moss_image)
TextEncodeMOSSImageEdit  prompt="Same character and art style as Picture 1. <场景>"
                         edit_format="ai-toolkit"
                         images.image_0 = 参考图
                         vae = flux2-vae_small
KSampler 30 步 / cfg 4 / euler / normal
```

- 参考图先缩到 ~1 MP；API 的 autogrow 键是扁平的 `images.image_0`。
- 旧的 Ostris 编辑节点已停用（新版报 `pe_embedder`），charref 用原生节点即可。

## 六、已知坑与处置

| 现象 | 原因 | 处置 |
|---|---|---|
| 整张绿噪声 | 接了 `ModelSamplingSD3`，或用了旧 `MOSSImage*` 加载器 | 原生 `UNETLoader` + `CLIPLoader(type=moss_image)`，删掉 ModelSamplingSD3 |
| 旧工作流报 `MOSSImageUNETLoader` 缺失 | 自定义节点已停用 | 换 `moss_anime_native.json` 或官方模板 |
| 满屏日文气泡 | MOSS 自带文字渲染能力 | 正向写「没有文字，没有对话框」+ 负向 text/speech bubble |
| 同一个人出现两次 | 人物描述被重复或画面太宽 | 负向 duplicate/multiple girls；正向「画面里只有她一个人」 |
| 远景全身腿被拉长 | 全身远景是弱项 | 改中景，或让桌子/画框切掉下半身；正向加「正常人体比例」 |
| 手崩 / 脚崩 | 前景大特写/握细长物/双手交叠；极近景 | 先抽 4–6 张挑结构（同提示词换 seed），别用"手在画外"去规避；全崩再换角度或上 Qwen 2.1 蒙版重绘 |
| LoRA 挂了没变化 | PEFT 键名（`layers.0.proj.x.lora_A.default.weight`） | 用 `scripts/convert_lora.py` 转 `diffusion_model.layers…`；同 seed 挂/不挂比 sha256 |
| 画风一页一个样 | 风格 LoRA 强度不一致或漏挂 | 全页固定同一套 LoRA 同一强度 |
| 人像发蜡/塑料感 | `anireal_moss_lora_v1` 和 `dlss5_erhu` 叠在一起 | 两者永远不叠；DLSS5 只在 0.90 有可见效果 |
| 改图时出现一道白线 | 硬边 mask | mask 做 `GaussianBlur(radius=28)`，`grow_mask_by: 24`，负向加 `白边, 亮边, 接缝, 边框, 变形` |
| 改图指令完全不生效 | `denoise` 用了 0.35–0.70 | 必须 1.00，且走 `VAEEncodeForInpaint` 蒙版 |
| 找不到刚出的图 | 8189 输出到 `ComfyUI-moss\output`，8188 输出到 `ComfyUI\output` | 按引擎分辨 |

## 七、脚本

- `scripts/moss_gen.py` —— 单张出图，支持 `--loras`、`--steps`、`--cfg`、`--size`。
- `scripts/book_batch.py` —— 分页批处理，读 JSON 逐张跑。
- `scripts/convert_lora.py` —— PEFT → MOSS 键名。
- 工作流：`ComfyUI\user\default\workflows\MOSS\moss_anime_native.json`。
- **8189 + community 栈的现成脚本**：`%USERPROFILE%\Documents\ds\w\_h3dl\gen_ero5.py`
  （改 `JOBS` 就能批量出片，`SRC` 记得指向 `ComfyUI-moss\output`）。

## 八、一句话工作流

```text
定地点（2–3 个固定陈设，逐字复用）
→ 每格写 300 字七段式 + booru tag + 排除句
→ 8 步 cfg3.0 euler + dmd2 1.0（日常档；要速度换 4 步 cfg1.0 + 4step_v2；要极限细节 25 步 cfg2.5 er_sde）
   、anime 0.60 + ba_style 0.50 + 一行画风配方（自然向 = anireal 0.80 + Aesthetic 0.50），不接 ModelSamplingSD3
→ 先查角色 LoRA 底模；确认 MOSS 可用才挂 0.90–0.95，否则写完整官方外形
→ 1152×1728 原生出图，需要大图再跑 `moss-image/scripts/ups_generic.py` 做 2x
→ 一次出一张、看一眼，再出下一张
→ 手退出画面；必须入画就抽卡挑，全崩交给 Qwen 2.1 蒙版重绘
→ 四格一页，机位只变高度与距离
→ 排页时气泡贴边、台词短、留一格无台词
```
