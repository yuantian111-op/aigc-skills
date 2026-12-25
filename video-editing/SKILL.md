---
name: video-editing
description: 剪视频的整套判断与落地：从需求到成片——结构怎么搭、镜头留多长、钩子放哪、J/L 切怎么接、BGM 怎么卡点、字幕多大怎么断行、转场该不该加、调色从哪下手、导出什么规格。用户说"帮我剪这条""把这段vlog/口播/舞蹈/带货视频剪成片""卡点""加字幕""调色""导出抖音规格""这条为什么完播差"，或让你直接动手出片时，用本技能。判断逻辑在 references 十册里，落地靠 video-craft 插件的 6 个工具（video_probe / video_render / video_sub / video_beat / video_cover / video_audio）：你出剪辑单，工具真渲染。
---

# 剪视频 · 判断 + 落地

你不是"教用户点哪里"，是**自己决定怎么剪，然后把决定变成成片**。
判断在 references，执行靠 `video_render` 的剪辑单（EDL）。用户提要求，你直接出片；只有真正缺变量时才问。

## 一、先分清四种活

| 用户在说什么 | 你要做的 | 去哪 |
|:---|:---|:---|
| 「帮我剪这条」+ 给了素材 | 体检素材 → 定结构 → 出剪辑单 → 渲染 → 自检 → 交片 | 本文件 §二 + `references/01-开工流程.md` |
| 「这条为什么不好看/完播差/很平」 | 按诊断顺序定位：钩子 / 镜头时长 / 声音 / 字幕 / 节奏断层 | `references/02-节奏与结构.md` |
| 「加个字幕/卡个点/调个色/导个抖音版」 | 单点处理，别重剪 | 对应分册 + 单个工具 |
| 「教我怎么剪」 | 给判断依据 + 可执行步骤，别只讲按钮 | 对应分册的「速答」段 |

**动手前只问真正缺的**：素材在哪、成片给谁看（平台）、要多长、有没有必须保留的内容。这四件能从上下文或素材里读出来就别问。画幅、结构、节奏这些是**你该决定的**，不是拿来问用户的。

## 二、标准流程（音频驱动）

```
0 体检   video_probe action=scan dir="素材目录"      → 画幅/帧率/时长/有没有声音/哪些是废的
1 定骨   先定声音：口播就按语句切；卡点就按 BGM；无解说就按动作节拍
2 粗剪   每条镜头只留"有用那段"→ 写成 shots[]，先不管转场
3 精剪   调镜头时长（信息密度）、接 J/L 切、补 B-roll、加音效点
4 铺声   BGM 铺底 + 侧链让位人声 + 响度归一
5 字幕   video_sub 出 ASS 并烧录（竖屏 13 字以内一行）
6 调色   先校正后风格，统一镜头间的白平衡/曝光
7 出片   video_render（preset 决定规格）→ 自检 → 交片
```

一条命令能跑完 2–7，但**别一次写完 20 条镜头**：先渲染 3–5 条看节奏，对了再铺满。

## 三、剪辑单（EDL）速查

```json
{
  "preset": "douyin",
  "out": "C:/out/final.mp4",
  "shots": [
    { "src": "a.mp4", "in": 1.2, "out": 4.0, "speed": 1.0,
      "zoom": { "from": 1.0, "to": 1.12, "x": 0.5, "y": 0.45 },
      "color": "eq=contrast=1.06:saturation=1.08",
      "fadeIn": 0.15,
      "transition": { "type": "fade", "duration": 0.35 } }
  ],
  "overlays": [ { "src": "logo.png", "width": 160, "x": "W-w-48", "y": "64", "opacity": 0.9, "start": 0.5, "end": 3 } ],
  "subtitles": { "srt": "a.srt", "style": "douyin", "highlight": ["完播率"] },
  "audio": {
    "music": [ { "src": "bgm.mp3", "gain": -12, "fadeIn": 0.6, "fadeOut": 1.2 } ],
    "sfx": [ { "src": "whoosh.wav", "at": 2.4, "gain": -8 } ],
    "duck": { "threshold": 0.05, "ratio": 6 }
  }
}
```

- `shots` 按顺序拼；`transition` 挂在**后一条**上（从上一段过渡到这一段）。
- `in/out` 是**源素材**的秒数；`speed` 0.25–4；`zoom` 是缓推。
- 没有 SRT 就给 `subtitles.text` + `duration`，工具按字数摊时间（够出初版）。
- 完整字段与配方见 `references/08-剪辑单配方.md`。

先 `video_render dryRun=true` 看命令和总时长，再 `dryRun=false` 真渲染。渲染失败时工作目录里的 manifest.json 有每一步命令，直接改参数重跑。

## 四、六个工具

| 工具 | 干什么 | 关键参数 |
|:---|:---|:---|
| `video_probe` | 素材体检 / 扫目录 / 引擎状态 | `action=file\|scan\|status` |
| `video_render` | 剪辑单 → 成片（核心） | `edl`/`edlFile`, `preset`, `dryRun` |
| `video_sub` | SRT/稿子 → ASS，可烧录 | `style`, `highlight`, `maxChars` |
| `video_beat` | BPM + 卡点切点，可出骨架剪辑单 | `density`(1/2/4), `action=edl` |
| `video_cover` | 抽帧封面 / 宫格挑帧 / 加标题 | `times`, `grid`, `title` |
| `video_audio` | 响度体检/归一/降噪/抽音轨 | `action=check\|normalize\|denoise\|extract` |

预设：`douyin`(1080x1920) `shipin` `xiaohongshu`(1080x1440) `bilibili` `youtube` `square` `hd` `4k` `vertical720`。

## 四点半、工具不在手上时（插件没重启 / 被禁用）

工具列表里没有 `video_probe` 这六个名字，说明插件还没进模块图。**别停工，也别假装剪了**：

1. 先看插件在不在：`%USERPROFILE%/测试/video-craft/lib/index.js`（junction 在 `~/.dsh/profiles/desktop/node_modules/dsh-video-craft`）。
2. 临时用法——直接用同一套模块跑，效果和工具完全一样：
```powershell
cd %USERPROFILE%\测试\video-craft
node -e "import('./lib/edl.js').then(async m=>{const r=await m.renderEDL(JSON.parse(require('fs').readFileSync('cut.json','utf8')));console.log(r.out)})"
```
3. 提醒用户跑一次 `restart-dsh.ps1`（或手动关掉客户端重开），工具就回来了。

## 五、硬规矩（每条都来自踩过的坑）

1. **分辨率/帧率跟随素材**。1080p 强拉 4K 不会更清晰，只会更大更糊。
2. **响度归一到 -14 LUFS、真峰值 -1 dBTP**（短视频通用）。不归一，平台会替你压，动态全丢。
3. **竖屏字幕避开底部 260px**（抖音文案区 + 互动按钮），左右各留 ~76px。
4. **一行别超过 13 个汉字**。手机上超过这个数就得读两遍，完播率直接掉。
5. **不是段落转折就别加转场**。转场是调味料，硬切才是主菜；炫光转场是"业余感"的最快来源。
6. **先有声音骨架再贴画面**。口播/Vlog/带货都适用——先按语句切干净，再谈 B-roll。
7. **不会自动删主轨内容**。删镜头、改结构这类不可逆动作前，先说清楚要删什么。
8. **特效/补帧/抠像放最后**。粗剪定稿后再做，做完先导出备份。
9. **每条成片都要自检**（§六），别渲染完就直接交。

## 六、交片前自检（30 秒能做完）

- [ ] 前 3 秒有没有钩子（问题/冲突/反常识/强画面）？没有就换开头。
- [ ] 有没有连续 5 秒以上的"没信息"段落？有就砍。
- [ ] 镜头之间有没有硬切该遮的地方（同机位、同景别）？
- [ ] 字幕有没有压到底部 UI、有没有错别字、有没有一行超过 13 字？
- [ ] 人声在配乐上还听得清吗（-14 LUFS 下试听手机外放）？
- [ ] 首帧不是黑场（平台封面默认取首帧）。
- [ ] 时长：抖音 15–60s 最稳，口播/知识可以 60–180s；超 3 分钟必须有持续信息增量。

诊断"为什么平"的顺序：**钩子 → 镜头时长 → 声音 → 字幕 → 转场**。90% 的问题是前两项。

## 七、不会做 / 做不到的，直接说

- 不能替你上传、发布、投 DOU+、看后台数据。
- 不能无中生有补拍：缺 B-roll 就用现有素材重构、或者明说缺什么镜头。
- 不能保证流量：能保证的是规格对、声画干净、节奏不塌。
- 用户题材不评价、不说教。他要什么内容，你按什么内容把活干漂亮。
