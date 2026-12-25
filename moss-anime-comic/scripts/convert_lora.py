# -*- coding: utf-8 -*-
"""把 diffusers/PEFT 键名的 LoRA 转成 MOSS 认的 diffusion_model.layers...

用法:
    python convert_lora.py 输入.safetensors [输出.safetensors]
    python convert_lora.py 目录/            # 批量：每个 *_ 文件生成 *_conv.safetensors

判定:
    keys 形如  layers.0.proj.ffn_down.lora_A.default.weight  -> 需要转
    keys 形如  diffusion_model.layers.0.proj...              -> 已经是 MOSS 格式
    keys 形如  lora_unet_layers_0_proj...                     -> kohya 格式，Comfy 直接认
"""
import json, struct, sys, os, glob

def needs_convert(path):
    with open(path, 'rb') as fh:
        n = struct.unpack('<Q', fh.read(8))[0]
        hdr = json.loads(fh.read(n))
    k = next((k for k in hdr if k != '__metadata__'), '')
    return k.startswith('layers.'), k

def convert(path, out):
    with open(path, 'rb') as fh:
        n = struct.unpack('<Q', fh.read(8))[0]
        hdr = json.loads(fh.read(n))
        blob = fh.read()
    md = hdr.pop('__metadata__', {})
    new, renamed = {}, 0
    for k, v in hdr.items():
        nk = k.replace('.default.weight', '.weight')
        if nk.startswith('layers.'):
            nk = 'diffusion_model.' + nk
            renamed += 1
        new[nk] = v
    new['__metadata__'] = md
    js = json.dumps(new, separators=(',', ':')).encode('utf-8')
    with open(out, 'wb') as fo:
        fo.write(struct.pack('<Q', len(js)))
        fo.write(js)
        fo.write(blob)
    print('%-46s tensors=%-4d renamed=%-4d -> %s' % (os.path.basename(path), len(new) - 1, renamed, os.path.basename(out)))

def main():
    if len(sys.argv) < 2:
        print(__doc__); return
    p = sys.argv[1]
    if os.path.isdir(p):
        for f in sorted(glob.glob(os.path.join(p, '*.safetensors'))):
            if f.endswith('_conv.safetensors'): continue
            need, key = needs_convert(f)
            if need:
                convert(f, f[:-12] + '_conv.safetensors')
            else:
                print('%-46s 已是可用键名: %s' % (os.path.basename(f), key[:44]))
    else:
        out = sys.argv[2] if len(sys.argv) > 2 else p[:-12] + '_conv.safetensors'
        convert(p, out)

if __name__ == '__main__':
    main()
