---
name: krea2-character-portrait
description: 本机 Krea 2 出人物图（网红脸谱八型、清冷仙子、古装/仙侠/网红写真）的完整配方：参数档位、六段提示词骨架、负向词模板、LoRA 叠法与安全强度、族裔与毛孔锚定、以及"写什么光就打什么光"等已踩坑结论。当需要在本机生成真人风格人物立绘/胸像/写真、复现或改编网红脸谱与仙子图、或修图换姿势换服装时使用。
---

# Krea2 本机人物图配方

这台机器（RTX 5060 Laptop 8GB）用 Krea 2 Turbo 出人物图，16 步约 3 分钟/张。
本技能固化两套已验证的成品配方与全部坑，避免每次重新实验。

---

## 一、引擎与跑图

| 项 | 值 |
|---|---|
| 端口 | **8288**（Krea2） |
| 启动 | `%USERPROFILE%\Documents\ds\w\local-sd\venv\Scripts\python.exe` 跑 `%USERPROFILE%\测试\.krea\start_comfy.py` |
| 输入目录 | `.krea\k2in\`（img2img / sref 参考图放这里） |
| 输出目录 | `.krea\out3\` |
| 跑图器 | `.krea\run_batch.py`（批量） |
| 显存 | Krea2 与 H3 **不能同时跑**，8GB 装不下两套权重 |

```powershell
& "%USERPROFILE%\Documents\ds\w\local-sd\venv\Scripts\python.exe" `
  "%USERPROFILE%\测试\.krea\run_batch.py" "<作业目录>" "<日志名>"
```

`run_batch.py` 会跳过同 prefix 已存在的图，重跑时删掉旧图或换 prefix。

---

## 二、参数档位（两档，别自己发明）

| 用途 | size | steps | cfg |
|---|---|---|---|
| **网红脸谱 / 丰盈版**（胸像、半身） | 832×1216 | **12** | **2.3** |
| **清冷仙子 / 仙侠立绘**（全身） | 832×1216 | **16** | **2.0** |
| 2K 放大 | 1024×1536 | 18 | 2.0 |

`cfg` 必须 **> 1.01**，否则负向词完全失效（蒸馏模型特性）。这是最容易犯的错。

---

## 三、提示词六段骨架

所有人物图共用这一个骨架，只换填充值：

```
① 画风锚定：照片级<拍摄类型>。
② 身份：<年龄>岁成年中国女性，<型名>。
③ 五官：脸型；眼睛；鼻子；嘴唇。
④ 皮肤+妆容：肤质 + 逐项妆种 + 真实毛孔。
⑤ 发型+服装+姿态。
⑥ 光线+背景+镜头+质感。
```

### 每段的硬要求

| 段 | 必须写进去的东西 | 不写会怎样 |
|---|---|---|
| ① | 具体拍摄类型（棚拍/街拍/胶片/cosplay 正片） | 变证件照 |
| ② | `成年中国女性` + `东亚` | 跑欧美脸 |
| ③ | 眼睛要写「眼尾方向」+「眼球有明显高光」 | 眼神发虚、眼型模糊 |
| ④ | **`皮肤能看见真实毛孔和细小绒毛`** | 立刻塑料感 |
| ⑤ | 服装要写「材质 + 层数 + 透光度」 | 变厚棉布 |
| ⑥ | 光源方向 + 焦段 + 景深 + 画幅 | 构图失控 |

### 两个必须写的收尾句

```
是真人化过很精致的仿妆，不是渲染的假脸      ← 压 CG 感
从头顶到脚完整入画                          ← 要全身时必写，否则裁脚
```

只写 `85mm f/1.8` 会出半身。全身必须同时写「全身立姿」+「从头顶到脚完整入画」。

---

## 四、负向词模板（八组，按需拼）

```text
① 反 3D       3d render, cg, illustration, anime, flat shading
② 反塑料      plastic skin, waxy, doll, mannequin, over-smoothed
③ 反欧美脸    western face, caucasian, european features, blonde, blue eyes,
              round western eyes, deep set eyes
④ 反未成年    child, teen, minor
⑤ 反现代/反厚  modern clothing, bra, bikini, lingerie,
              fully opaque thick fabric, high neckline
⑥ 反浓妆/表情  heavy makeup, thick eyeliner, grinning, wide smile,
              exaggerated expression
⑦ 反裁切      cropped legs, cropped feet
⑧ 反瑕疵      deformed hands, extra fingers, extra limbs,
              watermark, text, logo, blurry, lowres, oversaturated
```

### 按型追加

| 型 | 追加 |
|---|---|
| 甜妹 / 纯欲 | `age lines, mature face` |
| 御姐 | `teen, childish face, age lines` |
| 混血感 | `asian-only features` |
| 纯欲 | `overexposed face, blown highlights, hazy eyes, unfocused eyes` |
| 港风 | `modern digital look` |
| 丰盈版全部 | `implants, fake plastic breasts, perfectly round breasts, rigid breasts, unnatural cleavage, flat chest, small bust` |
| 防偏色 | `neon light, colored light spill, green light, purple light, yellow skin cast` |

---

## 五、LoRA 叠法与安全强度

| LoRA | 安全区间 | 作用 | 越界后果 |
|---|---|---|---|
| `krea2_refusal_reduction` | 0.7–0.9 | 降拒绝率，让半透明/贴身描述生效 | ≥1.0 过火，衣服消失 |
| `BetterRealism_krea2_c1-st6000` | 0.35–0.5 | 真实肤质 | >0.6 显老 |
| `breast_size_v2_krea2_loraholic` | **1.4–2.4** | 胸部量感 | 2.6 形变，3.0 报废 |
| `k2_bp_v6` | 0.85 | 特定画风 | — |

**三套现成组合：**

网红脸谱（12 步 / cfg 2.3）：
```json
"loras": [{ "name": "BetterRealism_krea2_c1-st6000.safetensors", "strength": 0.6 }]
```

丰盈版（12 步 / cfg 2.3）：
```json
"loras": [
  { "name": "krea2_refusal_reduction.safetensors", "strength": 0.8 },
  { "name": "BetterRealism_krea2_c1-st6000.safetensors", "strength": 0.55 },
  { "name": "breast_size_v2_krea2_loraholic.safetensors", "strength": 2.0 }
]
```

清冷仙子（16 步 / cfg 2.0）：
```json
"loras": [
  { "name": "krea2_refusal_reduction.safetensors", "strength": 0.8 },
  { "name": "BetterRealism_krea2_c1-st6000.safetensors", "strength": 0.4 },
  { "name": "breast_size_v2_krea2_loraholic.safetensors", "strength": 2.2 }
]
```

---

## 六、成品一：清冷仙子（完整可复制）

作业文件：`.krea\jobs\xianzi_big\x1.json`
输出：`.krea\out3\xl_fairy_v1_00001_.png`

```json
{
  "profile": "turbo",
  "size": "832x1216",
  "steps": 16,
  "cfg": 2.0,
  "seed": 8901001,
  "prefix": "xl_fairy_v1",
  "prompt": "照片级真人 cosplay 正片，但妆面精致如游戏角色建模。成年中国女性 coser，二十出头，东亚中国女性。脸型：小巧鹅蛋脸、下颌线清晰、下巴微尖，眼型细长上挑带丹凤感，黑眼珠清透偏冷、眼球有明显高光，双眼皮明显，眉毛细长平直，鼻梁细直鼻头小巧，唇形薄而精致、唇色极淡近乎豆沙色。妆容精致克制：淡紫灰眼影、细黑内眼线、卧蚕微提亮、长睫毛、极淡腮红、鼻尖与唇峰一点高光、哑光定妆——是真人化过很精致的仿妆，不是渲染的假脸。皮肤白皙近乎透明，细腻有真实光泽。表情：清冷疏离，眼皮微垂看镜头，嘴角没有笑意，眼神平静不讨好。发型：黑色长发挽成高髻，插一支白玉簪，鬓边两缕碎发垂在颊侧。身材：胸部非常丰满饱满、被衣料撑出清晰而柔软的弧度，腰身极细，锁骨清晰，肩线薄。服装：白色交叠仙袍，交领宽袖，外层是单层半透明真丝，光下能透出身体轮廓；领口只系到胸口上方，向外微敞，露出完整锁骨与上胸饱满的弧度；腰间一条银白丝绦松松系住，勒出腰线；下裙是白色半透纱料，能看见腿部轮廓。姿势：正面站立，双手自然垂在身侧，肩背挺直，姿态端正，不迎合。场景：仙山石台，薄雾，柔和晨光从侧后方斜照，逆光把薄纱边缘照成半透明。全身立姿，从头顶到脚完整入画，85mm f/1.8，浅景深，冷调偏青，轻微胶片颗粒。",
  "negative": "3d render, cg, illustration, anime, flat shading, plastic skin, waxy, doll, mannequin, western face, caucasian, european features, blonde, blue eyes, round western eyes, deep set eyes, child, teen, minor, modern clothing, bra, bikini, lingerie, fully opaque thick fabric, high neckline, heavy makeup, thick eyeliner, grinning, wide smile, exaggerated expression, cropped legs, cropped feet, deformed hands, extra fingers, extra limbs, watermark, text, logo, blurry, lowres, oversaturated",
  "loras": [
    { "name": "krea2_refusal_reduction.safetensors", "strength": 0.8 },
    { "name": "BetterRealism_krea2_c1-st6000.safetensors", "strength": 0.4 },
    { "name": "breast_size_v2_krea2_loraholic.safetensors", "strength": 2.2 }
  ]
}
```

### 改动方向

| 目标 | 改什么 | 别动什么 |
|---|---|---|
| 换人/换角度 | 只换 `seed` | 提示词一个字都别改 |
| 换姿势 | 只改姿势句 | 脸部描述锁死 |
| 换色（月白/冰蓝） | `白色交叠仙袍` → 目标色 | 保留「单层半透明真丝 + 能透出轮廓」 |
| 更透 | `refusal_reduction` 0.8→0.9 + 正向「薄到能数清纱的层数」 | 别超 1.0 |
| 更冷 | 负向补 `warm tone, golden light` | 别在正向写「暖光」 |
| 半身特写 | 删「从头顶到脚完整入画」，写「胸口以上」 | — |
| 去脚/手瑕疵 | 对已出的图做 img2img，`denoise 0.35` | — |

---

## 七、成品二：网红脸谱八型

目录：`%USERPROFILE%\测试\网红脸谱\`（基础版）、`网红脸谱_丰盈版\`（加身材）
每套 8 张 + 一张对照表 + `提示词与参数.md`（八型完整提示词与 seed）

八型 = 甜妹 / 纯欲 / 冷艳 / 御姐 / 韩系 / 港风 / 辣妹 / 混血感（丰盈版第 8 型为暖光）
差异只在五处：**脸型、眼睛、皮肤妆、发型服装、光线背景**。
seed 固定（`4011001`…`4011207`；丰盈版 `4112001`…`4112108`），换角度只改 seed。

### 丰盈版多写的三句（「自然」靠这个压）

```
胸部很大、饱满柔软
带自然的重量感和下垂弧度
衣服被撑出的沟很深但完全自然
```

配负向 `implants, perfectly round breasts, rigid breasts, unnatural cleavage`，否则出圆球。

---

## 八、sref 与 img2img

### sref（角色/画风参考）

```json
"init_image": null,
"sref": { "image": "ref_char.png", "strength": 0.75 },
"sref_lora_strength": 0.6
```

| strength | 效果 |
|---|---|
| 0.35–0.45 | 只借画风 |
| **0.5–0.7** | 带角色特征 |
| 1.0 | **会碎**（网格纹、塑料感） |

参考图先缩到 **0.25 MP** 再放进 `k2in\`。
副作用：高强度会压暗色，**栗棕发被洗成浅金**——对策是把颜色写死 + 负向加 `blonde, pale gold`。

### img2img（锁构图）

```json
"init_image": "源帧.png",
"denoise": 0.42
```

| denoise | 效果 |
|---|---|
| **0.30–0.45** | 只改材质/颜色，构图与形态完整保留 ← 换装、换脸色的正确档位 |
| 0.55–0.62 | **会重排构图**（人物被放大、服装形态改变） |
| 0.75+ | 基本重画 |

**这是换装/换人失败最常见的原因**：用 0.58 会把构图改掉，后续视频全跑偏。

---

## 九、踩坑总表

| # | 坑 | 现象 | 对策 |
|---|---|---|---|
| 1 | **写什么光就打什么光** | 正向写 `blue/cyan` 出青光；写「直闪」出粉光 | 棚拍统一写「均匀柔和的布光」；**负向别写颜色名** |
| 2 | **写霓虹必偏色** | 港风/辣妹型脸上出现彩色光斑 | 正向不写霓虹、侧逆光、暖色台灯（重跑 3 轮验证过） |
| 3 | **冷白皮+哑光底妆+硬光叠一起** | 白成假脸 | 三选二，别全上 |
| 4 | **cfg 1.0 负向失效** | 负向词全白写 | cfg 必须 > 1.01（网红谱 2.3 / 仙子 2.0） |
| 5 | **漏写族裔** | 默认跑欧美脸 | 正向「中国女性」+ 负向 `western face, caucasian` |
| 6 | **漏写毛孔** | 塑料感 | 结尾固定「皮肤能看见真实毛孔和细小绒毛」 |
| 7 | **漏写表情** | 默认甜笑 | 明写「嘴角没有笑意，眼神平静不讨好」 |
| 8 | **只写 85mm 要全身** | 裁脚 | 加「全身立姿，从头顶到脚完整入画」 |
| 9 | **breast LoRA 上 2.6+** | 形变 | 上限 2.4 |
| 10 | **sref 1.0** | 网格纹/塑料 | 0.5–0.7 |
| 11 | **img2img denoise 0.58** | 构图被重排 | 换装用 0.30–0.45 |
| 12 | **毛衣下摆条纹伪影** | 冷艳型出现过 | 后期底部裁 110 px |

---

## 十、出图之后接视频

人物图只是**首帧**。要出视频走 `h3-local-pipeline` 技能：

```
① 图转 640×1120 / 8-bit RGB（宽高偶数）放进 .krea\h3in\
② 先放图，再启动 H3 引擎（引擎缓存输入清单，后放的不认）
③ H3 FL2VA，8 步，226 帧，配 fl2v_turbo_8step LoRA
④ 后期 ffmpeg 放大 1080×1920
```

**视频固定 8 步，4 步已禁用并从本机删除。**

### 要做角色替换时的额外规则

当这张图要当**换人的身份参考图**时：

- **不能直接用站姿全身图**，否则只会换到脸
- 必须**从驱动视频里取一帧、用低 denoise（0.42）重绘**，让构图和服装形态天然匹配
- 参考图取景比例必须与驱动画面一致，否则重绘会放大人物

---

## 十一、文件位置

| 内容 | 路径 |
|---|---|
| 作业目录 | `.krea\jobs\<项目名>\*.json` |
| 跑图器 | `.krea\run_batch.py` |
| 输入 / 输出 | `.krea\k2in\` → `.krea\out3\` |
| 网红脸谱 | `%USERPROFILE%\测试\网红脸谱\` |
| 网红脸谱丰盈版 | `%USERPROFILE%\测试\网红脸谱_丰盈版\` |
| 仙子成品图 | `.krea\out3\xl_fairy_v1_00001_.png` |
| 仙子作业 | `.krea\jobs\xianzi_big\x1.json` |
| 引擎启动 | `.krea\start_comfy.py` |
