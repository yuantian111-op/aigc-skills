# 05 · API 与计费

## 基本盘

- Base：`https://api.krea.ai`
- 鉴权：`Authorization: Bearer $KREA_API_TOKEN`
- 全部生成接口是**异步**的：提交拿 `job_id`，轮询 `GET /jobs/{job_id}`，或挂 webhook。

## 端点

| 用途 | 方法 / 路径 |
|---|---|
| Medium 出图 | `POST /generate/image/krea/krea-2/medium` |
| Large 出图 | `POST /generate/image/krea/krea-2/large` |
| Turbo 出图 | `POST /generate/image/krea/krea-2/medium-turbo` |
| Krea 3（编辑，early access） | `POST /generate/image/krea/krea-3` |
| 上传参考图 | `POST /assets`（multipart：`file`、可选 `description`）→ `{ image_url }` |
| 查询任务 | `GET /jobs/{job_id}` |
| 取消任务 | `POST /jobs/{job_id}/cancel`（文档有 job lifecycle 页，取消语义以该页为准） |

## 请求参数（medium / large 同构）

| 字段 | 类型 | 说明 |
|---|---|---|
| `prompt` | string | **必填** |
| `aspect_ratio` | string | `1:1` `4:3` `3:2` `16:9` `2.35:1` `4:5` `2:3` `9:16` |
| `resolution` | string | 目前只接受 `1K` |
| `seed` | number | 同 seed + 同参数可复现 |
| `creativity` | enum | `raw` / `low` / `medium`（默认）/ `high` |
| `image_style_references` | array | `[{ url, strength }]`，strength −2~2 |
| `moodboards` | array | `[{ id, strength }]`，strength −0.5~1.5，**每请求最多 1 个** |
| `styles` | array | 你在 Krea 上训练好的风格（LoRA） |
| `intensity` | int | −100~100，默认 0 |
| `complexity` | int | −100~100，默认 0 |
| `movement` | int | −100~100，默认 0 |

托管输出尺寸（不是裁切，是原生比例）：

| 比例 | 尺寸 |
|---|---|
| 1:1 | 1024×1024 |
| 4:3 | 1184×896 |
| 3:2 | 1248×832 |
| 16:9 | 1376×768 |
| 2.35:1 | 1568×672 |
| 4:5 | 928×1152 |
| 2:3 | 832×1248 |
| 9:16 | 768×1376 |

## 价格（按张，USD）

| 变体 | 纯文生图 | 带风格参考 | 带 moodboard |
|---|---|---|---|
| Medium | $0.030 | $0.035 | $0.040 |
| Large | $0.060 | $0.065 | $0.070 |

- moodboard + sref 同时用，**按 moodboard 价**，不叠加。
- Turbo 的 API 计价文档没单列（网页端 2 credits/张，约 4 秒）。
- 网页端 credits：Turbo 2；Medium/Large 未在文档表格里列出，用前看 krea.ai 的价格页。

**成本心算**：100 张 Medium 带 sref ≈ $3.5；同样 100 张 Large ≈ $6.5。本地跑一轮 8 步 Turbo 的电费约 ¥0.01–0.03，所以"探方向在本地、交付在云端"是最省的组合。

## 最小可用请求

```bash
curl -X POST https://api.krea.ai/generate/image/krea/krea-2/medium \
  -H "Authorization: Bearer $KREA_API_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "cinematic still of a glass cabin beside a frozen lake at sunrise",
    "aspect_ratio": "16:9",
    "resolution": "1K",
    "creativity": "medium"
  }'
# → { "job_id": "..." }
```

轮询：

```bash
curl https://api.krea.ai/jobs/<job_id> -H "Authorization: Bearer $KREA_API_TOKEN"
# status: queued | processing | completed | failed | cancelled
# 完成后：result.urls[0]
```

## 带风格参考（推荐路径）

```bash
# 1) 上传
curl -X POST https://api.krea.ai/assets \
  -H "Authorization: Bearer $KREA_API_TOKEN" \
  -F "file=@./ref.png" -F "description=style ref"
# → { "image_url": "https://..." }

# 2) 生成
curl -X POST https://api.krea.ai/generate/image/krea/krea-2/large \
  -H "Authorization: Bearer $KREA_API_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "a portrait of a dancer in a quiet studio",
    "aspect_ratio": "4:5",
    "creativity": "low",
    "image_style_references": [
      { "url": "https://.../ref.png", "strength": 0.6 }
    ],
    "intensity": 30,
    "complexity": -20
  }'
```

也支持：外部 URL 直传、`data:image/png;base64,...`。

## 带 moodboard

```json
{
  "prompt": "campaign image for an outdoor lamp collection",
  "aspect_ratio": "16:9",
  "creativity": "high",
  "moodboards": [{ "id": "1e51738c-7413-469e-93b6-ad50db460a1f", "strength": 0.35 }]
}
```

ID 来源：moodboard 分享链接的 `?share=<uuid>`，或 API playground 的列表。

## Node SDK

```js
// npm install @krea-ai/sdk
import { Krea } from "@krea-ai/sdk";
const krea = new Krea({ apiKey: process.env.KREA_API_KEY });

const res = await krea.subscribe("image/krea/krea-2/medium", {
  input: { prompt: "…", aspect_ratio: "4:5", resolution: "1K", creativity: "medium" },
});
console.log(res.data?.urls[0]);
```

`subscribe` 会替你轮询；要并发就自己拿 `job_id`。

## Python 轮询模板

```python
import os, time, requests
B = "https://api.krea.ai"
H = {"Authorization": f"Bearer {os.environ['KREA_API_TOKEN']}"}

j = requests.post(f"{B}/generate/image/krea/krea-2/medium", headers=H, json={
    "prompt": "a fox in the snow, 35mm, soft overcast light",
    "aspect_ratio": "3:2", "resolution": "1K", "creativity": "medium",
}).json()

while True:
    job = requests.get(f"{B}/jobs/{j['job_id']}", headers=H).json()
    if job["status"] == "completed":
        print(job["result"]["urls"]); break
    if job["status"] in ("failed", "cancelled"):
        raise SystemExit(job)
    time.sleep(3)
```

## Webhook（生产必用）

提交时加 `X-Webhook-URL: https://your/hook`，完成/失败都会 POST 过来。Large 一张可能 20–40 秒，轮询既浪费连接也容易撞限流。

## 工程注意

- **幂等**：网络超时后先 `GET /jobs` 查，别直接重发（重发就是再扣一次钱）。
- **重试**：只对 5xx/超时重试；4xx 里 402/403 是余额/权限，重试无用。
- **零数据保留**：有 ZDR 选项（`/docs/developers/zdr`），合规场景开。
- **限额**：文档未公开 QPS，生产按 1–2 req/s 起步 + 指数退避。
- **安全**：token 别进前端；`/assets` 上传的图是公开 URL，别传敏感素材（除非用 ZDR 工作区）。
