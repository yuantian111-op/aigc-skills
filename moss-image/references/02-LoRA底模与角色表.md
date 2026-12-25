# 02 · LoRA 底模、触发词与角色表（2026-11-26 全量复核）

**目录名不是底模，文件名不是角色身份证，挂上不报错也不代表生效。**
出图前先读 safetensors 头，再用同 seed 对照确认。

## 1. 十秒底模检查

```powershell
$py = "%USERPROFILE%\AppData\Local\Programs\Python\Python312\python.exe"
& $py "%USERPROFILE%\.dsh\skills\moss-image\scripts\probe_lora.py" `
  "%USERPROFILE%\Documents\ds\w\ComfyUI\models\loras\wuwa"
```

脚本只读文件头，不加载权重。重点看首键族与元数据：

| 首键前缀 | 架构 | 在 MOSS-Image 上 |
|---|---|---|
| `diffusion_model.layers.*` | MOSS 原生 | 可加载 |
| `lora_unet_layers_*` | MOSS kohya 命名 | 可加载 |
| `diffusion_model.blocks.*` | 本机这批主要是 krea2 | 键名不匹配，常静默无效 |
| `lora_unet_blocks_*` | 本机这批主要是 anima | 键名不匹配，常静默无效 |
| 其它 `diffusion_model.*` | 还可能是 qwen_image_2 / H3 | 看元数据，不按目录猜 |

2026-11-26 扫描结果：本机 81 个 safetensors 中，55 个属于 MOSS 可用键族，26 个属于其它架构。
其中 `community` 27 个里 23 个可用；`NiceGirls_UltraReal`（krea2）、`SKP_D_v2`（anima）、
`OvalFaceSlider`（`lora_unet_blocks_*`）、`cndamiph_Candid_Amateur_iPhone_Qwen21_v1`（qwen_image_2）
不应再当作 MOSS LoRA 推荐。

PEFT 转换只在**同一底模架构**内有意义。把 krea2 的键名硬改成 MOSS 形状不等于把训练知识迁过去。

## 2. `wuwa` 目录 19 个的真实归属

| 文件（均位于 `wuwa\`） | 底模 / 键族 | MOSS 用法与触发 |
|---|---|---|
| `suoming` | MOSS | 锁暝；训练标签 `Suoming`；0.95 已实测 |
| `wuwa_cantarella` | MOSS | 坎特蕾拉；训练标签 `Cantarella`；0.92 已实测 |
| `wuwa_qingxiao` | MOSS / `lora_unet_layers_*` | 清宵；`modelspec.trigger_phrase=qingxiao`；0.90 已实测 |
| `wuwa_hsin` | MOSS | **心月狐（心 / Hsin）**；标签 `Hsin`；4000 步 / 2 轮；0.92 已实测 |
| `wuwa_xinyuehu` | MOSS | **也是心月狐**；内部名 `Hsin`；800 步 / 25 轮；0.92 已实测 |
| `wuwa_lily` | MOSS / `lora_unet_layers_*` | 莉莉；未写入触发词元数据，`lily` 只作描述词，需 A/B 确认 |
| `wuwa_style` | MOSS | 鸣潮画风，不是角色；0.50–0.60 |
| `daniya_juexing` | **krea2 / blocks** | 达妮娅；`probe_lora.py` 读到的触发词是 `Denia`；在 MOSS 上键族不匹配，**保留完整外形描述** |
| `changli` | krea2 / blocks | 长离；去 krea2 引擎用，不在 MOSS 上当角色锁 |
| `feibi` | krea2 / blocks | 菲比；同上 |
| `jinxi_heibai` | krea2 / blocks | 今汐黑白；同上 |
| `linna` | krea2 / blocks | 琳奈；同上 |
| `mystery` | krea2 / blocks | 同上 |
| `piaobozhe` | krea2 / blocks | 漂泊者；同上 |
| `qingxiao` | **krea2 / blocks** | 与 `wuwa_qingxiao` 不是同架构版本，MOSS 上用后者 |
| `xinyuehu_v2` | **krea2 / blocks** | 心月狐另一训练版，但不在 MOSS 上生效 |
| `younuo` | krea2 / blocks | 尤诺；去 krea2 引擎用 |
| `aalto` | **anima / unet_blocks** | 阿尔托；不在 MOSS 上生效 |
| `wuwa_all_v2` | **anima / unet_blocks** | 多人合集；不在 MOSS 上生效 |

### Hsin 这条要永久记住

`Hsin` 是「心」的另一种罗马字拼写，**就是心月狐，不是另一个角色**。
`wuwa_hsin` 与 `wuwa_xinyuehu` 是两个训练版本，不要同时挂；同 seed 同提示词选更像官方设定的一版。
本机测试里 `wuwa_hsin` 的装饰与黑红金服装更饱满，`wuwa_xinyuehu` 更瘦长清冷；这是本机观感，不是官方排名。

心月狐描述还要带上：银白长发、狐耳黑尖、红眼红纹、黑白红配金饰、赤足配金红足饰。
衣服错不等于 LoRA 错；不要再用“没有心月狐 LoRA”这条旧结论。

## 3. 角色锁的正确顺序

1. **先查官方设定**：优先角色官方页、萌娘百科、灰机 wiki；媒体转述只作交叉证据。
2. **再查本地 LoRA 底模与触发词**：用 `probe_lora.py`，不要按文件名或目录猜。
3. **同 seed 同提示词做挂 / 不挂对照**：角色识别点有没有真正被增强，看图，不看加载日志。
4. **提示词保留最小必要外形锚点**。确认 LoRA 生效后可以减少重复描述，但不是一律删光。
5. **底模不认识 / LoRA 不匹配时，写完整描述**。发色、瞳色、发型、配饰、体型、服装、气质逐项写死。

“删掉描述还能画对”可以当辅助试纸，但不能替代键族检查和同 seed 对照。
达妮娅就是反例：`daniya_juexing` 是 krea2，MOSS 上能画对主要靠完整外形描述，不是 0.92 的强度。

## 4. 新 IP / 新角色

2026-11-26 本地扫描未命中《绝区零》（含挽昼 / Sunbringer）或 DeepSeek 等 AI 娘的专用 LoRA。
这只能说明**本机没找到**，不等于网络不存在。外部检索没完成时照实写“未查到”，不要凭印象宣布有或没有。

本机实测过：给挽昼提示词加 `Sunbringer, Zenless Zone Zero`，与同 seed 的纯外形描述版差异很小。
因此这类底模不熟的角色以完整外形描述为主；不能只写一个 IP 标签就声称还原官方形象。

脚本来源：`scripts/probe_lora.py`；心月狐对照与批量脚本为
`%USERPROFILE%\Documents\ds\w\_h3dl\gen_xinyuehu.py`。
