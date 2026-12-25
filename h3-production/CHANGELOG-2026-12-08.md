# 技能更新记录 · 2026-12-08

本次把「ComfyUI 0.47 升级 + T8 双钟正式链 + 4 步抖动实测」写回技能。
改动前备份：`..\_backup\2026-12-08-t8\`（h3-production、moss-image 两份完整副本）。

## 改了什么

| 文件 | 改动 |
|---|---|
| `h3-production/SKILL.md` | 路由加「环境/节点/窗口/Sol VAE/帧间抖 → §13」；§3 加 T8 双钟档耗时表（124=350 s、362=1476 s）；§11 加 refs 14 与两个新脚本；**新增 §13 本机环境与 0.47 升级**；frontmatter description 补 T8/0.47/帧间验收 |
| `h3-production/references/14-帧间稳定性与验收.md` | 新文件：归因顺序、median/p90/hf 定义与阈值、三档对照、修法阶梯、别做的事 |
| `h3-production/extras/frame_stability.py` | 新脚本：量 median / p90 / hf / motion |
| `h3-production/extras/h3_t8_run.py` | 新脚本：8 步 turbo + T8 双钟 + AVDecodeT8 + fp16 VAE 的标准出片链 |
| `h3-production/extras/参数速查.md` | 顶部补 0.47 环境基准；T8 362 帧耗时改为实测 1476 s；4 步禁令补 p90 数据 |
| `moss-image/SKILL.md` | 新增「写实档（真人题材）」：dmd2 1.0 → anireal 0.70 → RealismEnhancer 0.55 → hires 0.50 → sharp 0.35，8 步 / cfg 3.0 / 832×1216；补引擎独立性与下载纪律 |

## 关键数据（本机实测）

| 指标 | 4 步 | 8 步普通 | T8 双钟 |
|---|---:|---:|---:|
| 124 帧 median 帧差 | 1.171 | 0.797 | 0.626 |
| 124 帧 p90 帧差 | 13.86 | 9.30 | 4.51 |
| 362 帧 p90 | 10.66 | 7.81 | 2.65 |
| 362 帧渲染 | 421 s | 约 780 s | 1476 s |

## 复现命令

```powershell
$py = 'C:\MiniMaxH3\venv\Scripts\python.exe'
& $py '%USERPROFILE%\.dsh\skills\h3-production\extras\h3_t8_run.py' --img 首帧.png --prompt 提示词.txt --len 362 --seed 20261207
& $py '%USERPROFILE%\.dsh\skills\h3-production\extras\frame_stability.py' out\video\xxx.mp4
```
