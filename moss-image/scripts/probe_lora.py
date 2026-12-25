# -*- coding: utf-8 -*-
"""Read safetensors LoRA headers without loading weights.

Usage:
    python probe_lora.py FILE_OR_DIRECTORY [FILE_OR_DIRECTORY ...]

Prints base-model metadata, tensor-key family, tensor count, and trigger hints.
Only *.safetensors files are inspected; directories are not searched recursively.
"""
import argparse
import glob
import json
import os
import struct


def classify(first_key, base):
    base_l = (base or "").lower()
    if first_key.startswith("diffusion_model.layers."):
        return "MOSS"
    if first_key.startswith("lora_unet_layers_"):
        return "MOSS-kohya"
    if first_key.startswith("diffusion_model.blocks."):
        return "krea2-or-blocks"
    if first_key.startswith("lora_unet_blocks_"):
        return "anima-or-unet-blocks"
    if "qwen" in base_l:
        return "qwen"
    if "h3" in base_l or "minimax" in base_l:
        return "H3"
    return first_key.split(".")[0] if first_key else "unknown"


def trigger_hint(meta):
    direct = meta.get("modelspec.trigger_phrase")
    if direct:
        return str(direct)
    raw = meta.get("ss_tag_frequency")
    if raw:
        try:
            freq = json.loads(raw)
            tags = []
            for group in freq.values():
                if isinstance(group, dict):
                    tags.extend(group)
            return ", ".join(sorted(set(tags))[:8])
        except (TypeError, ValueError):
            pass
    return str(meta.get("ss_output_name") or meta.get("name") or "")


def inspect(path):
    with open(path, "rb") as f:
        size_raw = f.read(8)
        if len(size_raw) != 8:
            raise ValueError("short safetensors header")
        header_size = struct.unpack("<Q", size_raw)[0]
        if header_size > 100 * 1024 * 1024:
            raise ValueError("header too large: %d" % header_size)
        header = json.loads(f.read(header_size).decode("utf-8"))
    meta = header.get("__metadata__", {}) or {}
    keys = [key for key in header if key != "__metadata__"]
    base = (meta.get("ss_base_model_version") or meta.get("modelspec.architecture")
            or meta.get("base_model") or "")
    first = keys[0] if keys else ""
    return {
        "file": path,
        "mb": round(os.path.getsize(path) / 1048576, 1),
        "base": base,
        "family": classify(first, base),
        "tensors": len(keys),
        "trigger": trigger_hint(meta),
    }


def collect(inputs):
    files = []
    for item in inputs:
        if os.path.isdir(item):
            files.extend(glob.glob(os.path.join(item, "*.safetensors")))
        else:
            files.append(item)
    return sorted(dict.fromkeys(os.path.abspath(p) for p in files))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+")
    parser.add_argument("--json", action="store_true", help="emit JSON instead of a table")
    args = parser.parse_args()
    rows = []
    for path in collect(args.paths):
        try:
            rows.append(inspect(path))
        except Exception as exc:
            rows.append({"file": path, "error": str(exc)})
    if args.json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
        return
    for row in rows:
        if "error" in row:
            print("ERROR\t%s\t%s" % (row["file"], row["error"]))
        else:
            print("%s\t%.1f MB\tbase=%s\tfamily=%s\ttensors=%d\ttrigger=%s" % (
                row["file"], row["mb"], row["base"] or "-", row["family"],
                row["tensors"], row["trigger"] or "-"))


if __name__ == "__main__":
    main()
