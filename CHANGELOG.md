# Skills CHANGELOG

## 2026-11-26 · 完整产线同步

备份：`_backup/2026-11-26-pipeline-update/`（h3-production 20 文件、moss-image 4 文件、
moss-anime-comic 4 文件）

### `moss-image`

- 全量复核 81 个 safetensors：55 个 MOSS 可用，26 个其它架构；新增 `scripts/probe_lora.py`。
- `community` 27 个中 23 个可用；`wuwa` 19 个中仅 7 个可用。
- 新增 `references/02-LoRA底模与角色表.md`：逐项列底模、键族、触发词；
  **修正 `Hsin` = 「心」= 心月狐**，`daniya_juexing` 为 krea2、在 MOSS 上不生效。
- 删除“有角色 LoRA 就 0.95 且删光描述”的通用结论，改为官方设定 → 底模 → 同 seed A/B。
- 新增大图档 **1152×1728** 与 2x 到 **2304×3456**：`references/01-大图与2x超分.md`、
  `scripts/ups_generic.py`；记录 8189 缺 `ImageUpscaleWithModelBatched` 的报错与核心节点替代。
- 档位表补大图耗时；坑表补角色 LoRA 误判、静态图超分节点缺失。

### `moss-anime-comic`

- 尺寸与耗时补 1152×1728 / 2x；角色锁改为先查键族；`Hsin` 与心月狐关系写清。
- 一句话工作流同步大图与超分步骤。

### `h3-production`

- 角色定妆默认改 1152×1728 / 8 步 / cfg 3.0 + Spectrum。
- 画幅换算修正：832×1216 竖裁 **704**×1216（旧写 684），1152×1728 裁 992×1728。
- 30 秒接力明确为 **4 张图**（定妆 1 + 动作 3），定妆必须穿该片默认服装。
- 原生节点负向边界改为“本机两个节点没有 negative 输入”，不再扩写成 H3 全局。
- 362 帧耗时补 2026-11-26 实测 468.8–476.9 秒，区间改为 410–520 秒。
- 接缝修正：重叠是 **1 帧 = 0.0417 秒**，不是约 1 秒；先核对再决定去不去。
- 新增 `references/13-后期与交付.md`：预览/超分两路、`/free` 不还池需重启、
  视频超分节点、拼接裁切、响度实测、绝对路径交付。
- `references/12` 新增 §10：关键动作末帧必须是“进行中”，行为结构先拆接触关系。
