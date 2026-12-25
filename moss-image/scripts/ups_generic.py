# -*- coding: utf-8 -*-
r"""通用 2x 超分：把指定目录里的 png 用 RealESRGAN_x4plus_anime_6B 跑 4x 再 lanczos 压回 0.5
   用法: python ups_generic.py <SRC_DIR> <name1> <name2> ...
"""
import json, os, shutil, sys, time, urllib.request, uuid
from PIL import Image

BASE = "http://127.0.0.1:8189"
SRC_IN = r"%USERPROFILE%\Documents\ds\w\ComfyUI-moss\input"
SRC_OUT = r"%USERPROFILE%\Documents\ds\w\ComfyUI-moss\output"
MODEL = "RealESRGAN_x4plus_anime_6B.pth"
OUT = sys.argv[1]
NAMES = sys.argv[2:]


def run(name):
    src = os.path.join(OUT, name + ".png")
    staged = "big_" + name + ".png"
    shutil.copy2(src, os.path.join(SRC_IN, staged))
    w, h = Image.open(src).size
    g = {
        "1": {"class_type": "LoadImage", "inputs": {"image": staged}},
        "2": {"class_type": "UpscaleModelLoader", "inputs": {"model_name": MODEL}},
        "3": {"class_type": "ImageUpscaleWithModel",
              "inputs": {"upscale_model": ["2", 0], "image": ["1", 0]}},
        "4": {"class_type": "ImageScale",
              "inputs": {"image": ["3", 0], "upscale_method": "lanczos",
                         "width": w * 2, "height": h * 2, "crop": "disabled"}},
        "5": {"class_type": "SaveImage", "inputs": {"images": ["4", 0], "filename_prefix": "bigup_" + name}},
    }
    body = json.dumps({"prompt": g, "client_id": str(uuid.uuid4())}).encode()
    req = urllib.request.Request(BASE + "/prompt", data=body, headers={"Content-Type": "application/json"})
    t0 = time.time()
    try:
        pid = json.loads(urllib.request.urlopen(req, timeout=120).read())["prompt_id"]
    except urllib.error.HTTPError as e:
        print(name, "HTTP", e.code, e.read().decode()[:400], flush=True)
        return False
    while True:
        hist = json.loads(urllib.request.urlopen(BASE + "/history/" + pid, timeout=180).read())
        if pid in hist:
            st = hist[pid].get("status", {})
            if st.get("status_str") == "error":
                print(name, "ERR", json.dumps(st.get("messages", []))[-400:], flush=True)
                return False
            files = [im["filename"] for n in hist[pid]["outputs"].values() for im in n.get("images", [])]
            for f in files:
                p = os.path.join(SRC_OUT, f)
                if os.path.exists(p):
                    dst = os.path.join(OUT, name + "_2x.png")
                    shutil.copy2(p, dst)
                    print(name, "->", Image.open(dst).size, round(os.path.getsize(dst) / 1048576, 2), "MB",
                          round(time.time() - t0, 1), "s", flush=True)
            os.remove(os.path.join(SRC_IN, staged))
            return True
        time.sleep(1.5)


if __name__ == "__main__":
    for n in NAMES:
        if os.path.exists(os.path.join(OUT, n + ".png")):
            run(n)
        else:
            print("MISSING", n)
