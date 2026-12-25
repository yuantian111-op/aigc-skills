# -*- coding: utf-8 -*-
"""标准 H3 出片链：8 步 turbo + T8 双钟 + AVDecodeT8（h3-production 正式配方）

用法：
  python h3_t8_run.py --img first.png --prompt prompt.txt --len 362 --seed 20261207 [--size 512x896] [--loras loras.json]

IMG 会被居中裁到目标画幅后放进 ComfyUI/input；prompt.txt 是完整三段式/节拍表正文。
loras.json 形如 [["lora_a.safetensors", 1.0], ["sub\\lora_b.safetensors", 0.6]]，可省略。
"""
import argparse
import json
import os
import sys
import time
import urllib.request
import uuid

from PIL import Image

BASE_DEFAULT = 'http://127.0.0.1:8299'
H3IN_DEFAULT = r'C:\MiniMaxH3\ComfyUI\input'
TURBO8 = 'minimax_h3_fl2v_turbo_8step_v1.1_768p_comfyui_bf16.safetensors'


def build(img_name, prompt, w, h, length, seed, loras, prefix):
    g = {
        '1': {'class_type': 'UNETLoader', 'inputs': {'unet_name': 'minimax_h3_fl2va_pruned_int8_convrot.safetensors', 'weight_dtype': 'default'}},
        '3': {'class_type': 'CLIPLoader', 'inputs': {'clip_name': 'qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors', 'type': 'minimax', 'device': 'default'}},
        '4': {'class_type': 'VAELoader', 'inputs': {'vae_name': 'minimax_h3_video_vae_fp16.safetensors'}},
        '5': {'class_type': 'VAELoader', 'inputs': {'vae_name': 'minimax_h3_audio_vae_fp32.safetensors'}},
        '6': {'class_type': 'LoadImage', 'inputs': {'image': img_name}},
    }
    chain = ['1', 0]
    for i, (name, strength) in enumerate(loras):
        nid = str(20 + i)
        g[nid] = {'class_type': 'LoraLoaderModelOnly',
                  'inputs': {'model': chain, 'lora_name': name, 'strength_model': strength}}
        chain = [nid, 0]
    g['7'] = {'class_type': 'MiniMaxH3ImageToVideo',
              'inputs': {'clip': ['3', 0], 'vae': ['4', 0], 'prompt': prompt, 'width': w, 'height': h,
                         'length': length, 'first_frame': ['6', 0]}}
    g['8'] = {'class_type': 'MiniMaxH3DualClockSamplerT8',
              'inputs': {'model': chain, 'av_latent': ['7', 1], 'steps': 8,
                         'shift_video': 12.0, 'shift_audio': 3.0}}
    g['9'] = {'class_type': 'BasicGuider', 'inputs': {'model': ['8', 0], 'conditioning': ['7', 0]}}
    g['10'] = {'class_type': 'RandomNoise', 'inputs': {'noise_seed': seed}}
    g['11'] = {'class_type': 'SamplerCustomAdvanced',
               'inputs': {'noise': ['10', 0], 'guider': ['9', 0], 'sampler': ['8', 1], 'sigmas': ['8', 2],
                          'latent_image': ['7', 1]}}
    g['12'] = {'class_type': 'MiniMaxH3AVDecodeT8',
               'inputs': {'av_latent': ['11', 0], 'video_vae': ['4', 0], 'audio_vae': ['5', 0]}}
    g['13'] = {'class_type': 'CreateVideo', 'inputs': {'images': ['12', 0], 'fps': 24, 'audio': ['12', 1]}}
    g['14'] = {'class_type': 'SaveVideo',
               'inputs': {'video': ['13', 0], 'filename_prefix': prefix, 'format': 'mp4'}}
    return g


def post(base, payload):
    body = json.dumps(payload).encode()
    req = urllib.request.Request(base + '/prompt', data=body,
                                 headers={'Content-Type': 'application/json'})
    return json.loads(urllib.request.urlopen(req, timeout=120).read())


def wait(base, pid, timeout=7200):
    t0 = time.time()
    while True:
        hist = json.loads(urllib.request.urlopen(base + '/history/' + pid, timeout=180).read())
        if pid in hist:
            st = hist[pid].get('status', {})
            if st.get('status_str') == 'error':
                print(json.dumps(st.get('messages', []))[-2000:])
                return 1
            files = [im['filename'] for n in hist[pid]['outputs'].values() for im in n.get('images', [])]
            print('done', round(time.time() - t0, 1), 's', files)
            return 0
        if time.time() - t0 > timeout:
            print('TIMEOUT')
            return 2
        time.sleep(5)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--img', required=True)
    ap.add_argument('--prompt', required=True)
    ap.add_argument('--len', type=int, default=124)
    ap.add_argument('--seed', type=int, default=20261207)
    ap.add_argument('--size', default='512x896')
    ap.add_argument('--loras', default='')
    ap.add_argument('--prefix', default='video/h3_t8')
    ap.add_argument('--base', default=BASE_DEFAULT)
    ap.add_argument('--h3in', default=H3IN_DEFAULT)
    a = ap.parse_args()

    w, h = [int(x) for x in a.size.lower().split('x')]
    im = Image.open(a.img).convert('RGB')
    cw = int(im.height * w / h)
    cw -= cw % 2
    x0 = (im.width - cw) // 2
    im2 = im.crop((x0, 0, x0 + cw, im.height)).resize((w, h), Image.LANCZOS)
    name = 'h3_t8_%d_%d.png' % (a.len, a.seed)
    im2.save(os.path.join(a.h3in, name), 'PNG')

    prompt = open(a.prompt, encoding='utf-8').read()
    loras = [(TURBO8, 1.0)]
    if a.loras:
        loras += [tuple(x) for x in json.load(open(a.loras, encoding='utf-8'))]

    g = build(name, prompt, w, h, a.len, a.seed, loras, a.prefix)
    res = post(a.base, {'prompt': g, 'client_id': str(uuid.uuid4())})
    print('queued', res['prompt_id'], 'errors', res.get('node_errors'))
    return wait(a.base, res['prompt_id'])


if __name__ == '__main__':
    raise SystemExit(main())