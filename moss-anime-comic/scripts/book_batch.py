
# -*- coding: utf-8 -*-
import json, sys, time, urllib.request, uuid
sys.path.insert(0, r"%USERPROFILE%\.dsh\profiles\desktop")
import importlib.util
spec = importlib.util.spec_from_file_location("mg", r"%USERPROFILE%\.dsh\profiles\desktop\moss_gen.py")

def post(path, payload):
    req = urllib.request.Request("http://127.0.0.1:8188" + path, data=json.dumps(payload).encode(),
                                 headers={"Content-Type":"application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=60).read())

def get(path):
    return json.loads(urllib.request.urlopen("http://127.0.0.1:8188" + path, timeout=300).read())

def build(prompt, neg, seed, w, h, steps, cfg, anime, loras):
    g = {
     "1": {"class_type":"UNETLoader","inputs":{"unet_name":"moss_image_sft_int8_convrot.safetensors","weight_dtype":"default"}},
     "2": {"class_type":"CLIPLoader","inputs":{"clip_name":"qwen3.5_9b_w4a8_gptq.safetensors","type":"moss_image","device":"default"}},
     "3": {"class_type":"VAELoader","inputs":{"vae_name":"flux2-vae_small.safetensors"}},
     "5": {"class_type":"CLIPTextEncode","inputs":{"clip":["2",0],"text":prompt}},
     "6": {"class_type":"CLIPTextEncode","inputs":{"clip":["2",0],"text":neg}},
     "7": {"class_type":"EmptyFlux2LatentImage","inputs":{"width":w,"height":h,"batch_size":1}},
     "10":{"class_type":"VAEDecode","inputs":{"samples":["9",0],"vae":["3",0]}},
     "11":{"class_type":"SaveImage","inputs":{"images":["10",0],"filename_prefix":"book"}},
    }
    chain = ["1",0]; n = 20
    g["20"] = {"class_type":"LoraLoaderModelOnly","inputs":{"model":chain,"lora_name":"moss_anime_lora.safetensors","strength_model":anime}}
    chain = ["20",0]; n = 21
    for name, s in loras:
        g[str(n)] = {"class_type":"LoraLoaderModelOnly","inputs":{"model":chain,"lora_name":name,"strength_model":s}}
        chain = [str(n),0]; n += 1
    g["9"] = {"class_type":"KSampler","inputs":{"model":chain,"seed":seed,"steps":steps,"cfg":cfg,
          "sampler_name":"er_sde","scheduler":"simple","positive":["5",0],"negative":["6",0],
          "latent_image":["7",0],"denoise":1.0}}
    return g

jobs = json.load(open(sys.argv[1], encoding="utf-8"))
out = []
for j in jobs:
    w, h = (int(x) for x in j.get("size","832x1216").split("x"))
    g = build(j["prompt"], j["negative"], j["seed"], w, h, 25, 2.5, j.get("anime",0.7),
              [("ba\\moss_ba_style.safetensors", j.get("style",0.65))])
    pid = post("/prompt", {"prompt": g, "client_id": str(uuid.uuid4())})["prompt_id"]
    t0 = time.time()
    while True:
        hist = get("/history/" + pid)
        if pid in hist:
            st = hist[pid].get("status", {})
            if st.get("status_str") == "error":
                out.append({"tag": j["tag"], "error": "gen error"}); break
            files = [i["filename"] for v in hist[pid]["outputs"].values() for i in v.get("images", [])]
            out.append({"tag": j["tag"], "file": files[0] if files else None, "secs": round(time.time()-t0,1)})
            break
        time.sleep(1)
        if time.time()-t0 > 600:
            out.append({"tag": j["tag"], "error":"timeout"}); break
    print(json.dumps(out[-1], ensure_ascii=False), flush=True)

json.dump(out, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False)
