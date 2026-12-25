#!/usr/bin/env python
"""MOSS-Image 出图运行器（本机 8188 验证版 · dmd2 加速档）

默认是日常档：8 步 / cfg 3.0 / euler / simple，约 11–16 秒一张（负向生效）。
加 --quality 切慢速档：25 步 / cfg 2.5 / er_sde，约 50–80 秒。要更快要速度用 --step 4（cfg 需自降到 1.0，此时负向失效）。

用法：
  # 单人
  python run_moss.py --prompt "best quality, highres, rio \\(blue archive\\), blue archive, ..."

  # 多人（JSON layout 文件）
  python run_moss.py --layout people.json

  # 慢速档
  python run_moss.py --prompt "..." --quality

  # 换尺寸 / 不挂 BA 风格
  python run_moss.py --prompt "..." --size 1024x1024 --no-ba
"""
import argparse, json, time, urllib.request, urllib.error, uuid

HOST_DEFAULT = "http://127.0.0.1:8188"

UNET_SFT = "moss_image_sft_int8_convrot.safetensors"
UNET_BASE = "moss_image_base_int8_convrot.safetensors"
CLIP = "qwen3.5_9b_w4a8_gptq.safetensors"
VAE = "flux2-vae_small.safetensors"
DMD2 = "moss_8steps_dmd2_lora.safetensors"
ANIME = "moss_anime_lora.safetensors"
BA_STYLE = r"ba\moss_ba_style.safetensors"
BA_MUL = r"ba\moss_ba_mularuru.safetensors"

NEG_DEFAULT = "worst quality, bad anatomy, watermark, jpeg artifact"


def post(base, path, payload):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(base + path, data=data, headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=60).read().decode("utf-8"))


def get(base, path):
    return json.loads(urllib.request.urlopen(base + path, timeout=180).read().decode("utf-8"))


def build(prompt, negative, seed, w, h, loras, steps, cfg, sampler, sched, prefix, unet):
    g = {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": unet, "weight_dtype": "default"}},
        "2": {"class_type": "CLIPLoader",
              "inputs": {"clip_name": CLIP, "type": "moss_image", "device": "default"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": VAE}},
        "5": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["2", 0], "text": prompt}},
        "6": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["2", 0], "text": negative}},
        "7": {"class_type": "EmptyFlux2LatentImage",
              "inputs": {"width": w, "height": h, "batch_size": 1}},
    }
    chain = ["1", 0]
    for i, (name, strength) in enumerate(loras):
        nid = str(20 + i)
        g[nid] = {"class_type": "LoraLoaderModelOnly",
                  "inputs": {"model": chain, "lora_name": name, "strength_model": strength}}
        chain = [nid, 0]

    g["9"] = {"class_type": "KSampler",
              "inputs": {"model": chain, "seed": seed, "steps": steps, "cfg": cfg,
                         "sampler_name": sampler, "scheduler": sched,
                         "positive": ["5", 0], "negative": ["6", 0],
                         "latent_image": ["7", 0], "denoise": 1.0}}
    g["10"] = {"class_type": "VAEDecode", "inputs": {"samples": ["9", 0], "vae": ["3", 0]}}
    g["11"] = {"class_type": "SaveImage", "inputs": {"images": ["10", 0], "filename_prefix": prefix}}
    return g


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompt", default=None, help="正向提示词")
    ap.add_argument("--layout", default=None,
                    help="JSON layout 文件路径（多人用）。给了就用它当正向提示，忽略 --prompt")
    ap.add_argument("--negative", default=NEG_DEFAULT)
    ap.add_argument("--quality", action="store_true",
                    help="慢速档：25 步 / cfg 2.5 / er_sde，不挂 dmd2")
    ap.add_argument("--step", dest="steps", type=int, default=None)
    ap.add_argument("--cfg", type=float, default=None)
    ap.add_argument("--size", default="896x1344")
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--no-ba", dest="ba", action="store_false", default=True,
                    help="不挂 BA 风格 LoRA（出其他 IP 的原作画风时用）")
    ap.add_argument("--base", action="store_true", help="用 base 模型而不是 sft")
    ap.add_argument("--out-prefix", default="moss")
    ap.add_argument("--host", default=HOST_DEFAULT)
    a = ap.parse_args()

    if not a.prompt and not a.layout:
        ap.error("需要 --prompt 或 --layout")

    if a.layout:
        with open(a.layout, "r", encoding="utf-8") as f:
            prompt = f.read()
        if len(prompt) < 20:
            ap.error(f"layout 文件太短，不像 JSON: {a.layout}")
    else:
        prompt = a.prompt

    w, h = (int(x) for x in a.size.lower().split("x"))
    seed = a.seed if a.seed is not None else int(time.time()) % 1_000_000

    if a.quality:
        loras = [(ANIME, 0.7)]
        if a.ba:
            loras += [(BA_STYLE, 0.7), (BA_MUL, 0.4)]
        steps, cfg, sampler, sched = 25, 2.5, "er_sde", "sgm_uniform"
        steps = a.steps or steps
        cfg = a.cfg if a.cfg is not None else cfg
    else:
        loras = [(DMD2, 1.0), (ANIME, 0.7)]
        if a.ba:
            loras += [(BA_STYLE, 0.7), (BA_MUL, 0.4)]
        steps, cfg, sampler, sched = 8, 3.0, "euler", "simple"
        steps = a.steps or steps
        cfg = a.cfg if a.cfg is not None else cfg

    unet = UNET_BASE if a.base else UNET_SFT
    g = build(prompt, a.negative, seed, w, h, loras, steps, cfg, sampler, sched, a.out_prefix, unet)

    try:
        resp = post(a.host, "/prompt", {"prompt": g, "client_id": str(uuid.uuid4())})
    except urllib.error.HTTPError as e:
        print("HTTP", e.code, e.read().decode()[:600])
        return 1

    pid = resp["prompt_id"]
    t0 = time.time()
    while True:
        hist = get(a.host, "/history/" + pid)
        if pid in hist:
            status = hist[pid].get("status", {})
            if status.get("status_str") == "error":
                print("ERROR:", json.dumps(status.get("messages", [])[-1:])[:600])
                return 1
            files = [img["filename"] for node in hist[pid]["outputs"].values()
                     for img in node.get("images", [])]
            print(json.dumps({"files": files, "secs": round(time.time() - t0, 1),
                              "steps": steps, "cfg": cfg, "seed": seed},
                             ensure_ascii=False))
            return 0
        time.sleep(0.8)
        if time.time() - t0 > 1200:
            print("TIMEOUT")
            return 2


if __name__ == "__main__":
    raise SystemExit(main())
