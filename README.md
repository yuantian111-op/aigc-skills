# AIGC 技能库 · Agent Skills 合集

> 40 个 `SKILL.md` 技能：覆盖出图配方、视频提示词、短剧/漫剧工作流、代码动画、剪辑与桌面工具速查。每个技能一个目录，带自己的 `references/`、`scripts/` 或 `examples/`。

这套技能库本来是我在 DeepSeek Harness 里日常做 AIGC 内容时自己写下、过后整理的；后来把踩过的坑（模型参数、LoRA 混用、提示词上限、失败模式）一条条回填成参考文档，才长成现在这个规模。

## 目录

| 分组 | 技能 |
|---|---|
| 出图配方 | `krea2` `krea2-character-portrait` `krea2-turbo-anime` `moss-image` `moss-anime-comic` `h3-image-local` `image-prompt-writer-local` |
| 视频制作 | `h3-production` `h3-prompt-writing` `h3-prompt-writing-cn` `h3-video-prompt-cn` `h3-camera-motion-lib` `minimax-h3-creative-director` `minimax-h3-multishot-planner` `minimax-h3-prompt-reviewer` `ai-camera-shots` `live-action-short-drama` |
| 短剧 / 漫剧 | `short-drama` `short-drama-develop` `short-drama-write` `short-drama-assets` `short-drama-storyboard` `short-drama-image-prompts` `short-drama-video-prompts` `short-drama-produce` `short-drama-edit` `short-drama-review` `short-drama-novel-analyze` `novel-storyboard` |
| 动画 / 广告 / MV | `3d-animation-short-generator` `brand-promo-video-generator` `co-op-game-intro-generator` `handdrawn-live-video-generator` `minimalist-product-ad-generator` `music-video-subtitle-generator` `paper-collage-explainer-generator` `papercraft-stop-motion-explainer` `fy-code-animation` |
| 剪辑 / 工具 | `video-editing` `eac-desktop-tips` |

## 怎么用

每个技能目录直接放进 Agent 的 skills 目录即可（本机是 `%USERPROFILE%\.dsh\skills\`）：

```text
skills/
  krea2/
    SKILL.md          # 触发条件 + 操作手册
    references/       # 参数表 / 实测记录 / 提示词配方
    scripts/          # 可直接运行的辅助脚本（如有）
```

支持 `SKILL.md` 的 Agent（Claude Code、Codex、DeepSeek Harness 等）会自动读取目录结构与 description；也可以直接用编辑器当 Markdown 文档翻。

## 文档结构约定

- `SKILL.md` 开头是 YAML frontmatter：`name` + `description`（写清「什么时候用」）。
- 正文先给最短路径，再给参数表和坑表；长内容拆到 `references/`。
- 面向本机的配方把路径写成 `%USERPROFILE%` 占位，换机器需要改成自己的目录。

## 已经做过的清理

- 去掉全部本机绝对路径（统一为 `%USERPROFILE%` 占位）；
- 去掉成人向配方与相关 LoRA 段落（出图/视频技能中只保留通用配方）；
- 不含任何 API Key、Cookie、账号或邮箱。

## 说明

- 技能里引用的模型、LoRA、ComfyUI 节点、第三方站点均为各自作者所有；本仓库只收录文档与少量自写脚本。
- 参数是在本机（RTX 5090 32GB）实测的，换显卡/驱动/模型版本后以实际为准。
