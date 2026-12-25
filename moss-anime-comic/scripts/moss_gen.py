# -*- coding: utf-8 -*-
import argparse, json, time, urllib.request, uuid, sys

def post(base, path, payload):
    req = urllib.request.Request(base + path, data=json.dumps(payload).encode(), headers={"Content-Type":"application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=60).read())

def get(base, path):
    return json.loads(urllib.request.urlopen(base + path, timeout=300).read())

def build(prompt, neg, seed, w, h, steps, cfg, anime, turbo, loras):
    g = {
     "1": {"class_type":"UNETLoader","inputs":{"unet_name":"moss_image_sft_int8_convrot.safetensors","weight_dtype":"default"}},
     "2": {"class_type":"CLIPLoader","inputs":{"clip_name":"qwen3.5_9b_w4a8_gptq.safetensors","type":"moss_image","device":"default"}},
     "3": {"class_type":"VAELoader","inputs":{"vae_name":"flux2-vae_small.safetensors"}},
     "5": {"class_type":"CLIPTextEncode","inputs":{"clip":["2",0],"text":prompt}},
     "6": {"class_type":"CLIPTextEncode","inputs":{"clip":["2",0],"text":neg}},
     "7": {"class_type":"EmptyFlux2LatentImage","inputs":{"width":w,"height":h,"batch_size":1}},
     "10":{"class_type":"VAEDecode","inputs":{"samples":["9",0],"vae":["3",0]}},
     "11":{"class_type":"SaveImage","inputs":{"images":["10",0],"filename_prefix":"mosstest"}},
    }
    chain = ["1",0]; n = 20
    if turbo:
        g[str(n)] = {"class_type":"LoraLoaderModelOnly","inputs":{"model":chain,"lora_name":"moss_sft_4step_v2.safetensors","strength_model":1.0}}
        chain = [str(n),0]; n += 1
    if anime and anime > 0:
        g[str(n)] = {"class_type":"LoraLoaderModelOnly","inputs":{"model":chain,"lora_name":"moss_anime_lora.safetensors","strength_model":anime}}
        chain = [str(n),0]; n += 1
    for name, s in loras:
        g[str(n)] = {"class_type":"LoraLoaderModelOnly","inputs":{"model":chain,"lora_name":name,"strength_model":s}}
        chain = [str(n),0]; n += 1
    g["9"] = {"class_type":"KSampler","inputs":{"model":chain,"seed":seed,"steps":steps,"cfg":cfg,
          "sampler_name":"er_sde","scheduler":"simple","positive":["5",0],"negative":["6",0],
          "latent_image":["7",0],"denoise":1.0}}
    return g

ap = argparse.ArgumentParser()
ap.add_argument("--prompt", required=True)
ap.add_argument("--negative", default="worst quality, bad anatomy, watermark, text, extra fingers")
ap.add_argument("--steps", type=int, default=25)
ap.add_argument("--cfg", type=float, default=2.5)
ap.add_argument("--anime", type=float, default=0.7)
ap.add_argument("--size", default="832x1216")
ap.add_argument("--seed", type=int, default=1)
ap.add_argument("--loras", default="")
ap.add_argument("--turbo", action="store_true", default=False)
ap.add_argument("--prefix", default="moss")
a = ap.parse_args()
w,h = (int(x) for x in a.size.split("x"))
loras = []
for part in a.loras.split(","):
    if not part.strip(): continue
    n,_,s = part.partition(":")
    loras.append((n.strip(), float(s or 1.0)))
g = build(a.prompt, a.negative, a.seed, w, h, a.steps, a.cfg, a.anime, a.turbo, loras)
g["11"]["inputs"]["filename_prefix"] = a.prefix
pid = post("http://127.0.0.1:8188","/prompt",{"prompt":g,"client_id":str(uuid.uuid4())})["prompt_id"]
t0=time.time()
while True:
    h2 = get("http://127.0.0.1:8188","/history/"+pid)
    if pid in h2:
        st = h2[pid].get("status",{})
        if st.get("status_str")=="error":
            print("ERROR", json.dumps(st.get("messages",[]))[-400:]); sys.exit(1)
        files=[i["filename"] for n2 in h2[pid]["outputs"].values() for i in n2.get("images",[])]
        print(json.dumps({"files":files,"secs":round(time.time()-t0,1)})); break
    time.sleep(1)
    if time.time()-t0>900: print("TIMEOUT"); break
