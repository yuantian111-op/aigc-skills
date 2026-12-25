# -*- coding: utf-8 -*-
"""量视频有没有在动：抽 5 帧，算与首帧的平均绝对差。

用法:
    python motion_probe.py <video.mp4> [--marks 0,0.25,0.5,0.75,0.98] [--thresh 1.5]

判读:
    diff < thresh 且连续多个采样点 => 该区间静止（H3 的典型病：前紧后松）
"""
import argparse
import os
import shutil
import subprocess
import sys
import tempfile

from PIL import Image, ImageChops, ImageStat

FFMPEG_HINTS = [
    r"%USERPROFILE%\.dsh\drawai-ffmpeg\win32-x64",
    r"%USERPROFILE%\Documents\ds\w\bin-shim",
]


def find_tool(name):
    p = shutil.which(name)
    if p:
        return p
    for d in FFMPEG_HINTS:
        cand = os.path.join(d, name + ".exe")
        if os.path.exists(cand):
            return cand
    sys.exit("找不到 %s：装一份或把目录加进 FFMPEG_HINTS" % name)


def probe(mp4, marks, thresh):
    ffmpeg = find_tool("ffmpeg")
    ffprobe = find_tool("ffprobe")
    dur = float(subprocess.check_output(
        [ffprobe, "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", mp4]).decode().strip())
    tmp = tempfile.mkdtemp(prefix="motionprobe_")
    frames = []
    for i, m in enumerate(marks):
        out = os.path.join(tmp, "p%d.png" % i)
        # -ss 必须放在 -i 之后：放在前面是"快速 seek"，会落到最近的关键帧，
        # 不同采样点抽到同一帧 → 假的 0 差。放在后面逐帧解码，精确但慢一点。
        subprocess.run([ffmpeg, "-v", "error", "-y",
                        "-i", mp4,
                        "-ss", "%.3f" % min(dur * m, max(dur - 0.05, 0)),
                        "-frames:v", "1", out], check=True)
        frames.append(Image.open(out).convert("L"))

    base = frames[0]
    static = 0
    print("duration %.3fs  marks %s" % (dur, marks))
    prev = base
    deltas = []
    for i, (m, f) in enumerate(zip(marks, frames)):
        d_base = ImageStat.Stat(ImageChops.difference(base, f)).mean[0]
        d_prev = ImageStat.Stat(ImageChops.difference(prev, f)).mean[0]
        # 判静止只看"与上一个采样点"的差：整帧对比首帧时，
        # 呼吸/镜头微晃会把 diff 一直抬高，掩盖末端真的不动。
        flag = "STATIC" if (i > 0 and d_prev < thresh) else ""
        if flag:
            static += 1
        if i > 0:
            deltas.append(d_prev)
        print("  t=%5.1f%%  %6.2fs  vs_first=%6.2f  vs_prev=%6.2f  %s"
              % (m * 100, dur * m, d_base, d_prev, flag))
        prev = f

    # 衰减比：后半段平均动作量 / 前半段。H3 的典型病是首段猛、尾部软。
    half = max(1, len(deltas) // 2)
    early = sum(deltas[:half]) / half
    late = sum(deltas[half:]) / max(1, len(deltas) - half)
    ratio = late / early if early > 1e-6 else 1.0

    print("static_intervals=%d/%d  early=%.2f late=%.2f decay=%.2f"
          % (static, len(marks) - 1, early, late, ratio))
    if static >= 3:
        print("VERDICT: 该片中间空转 —— 按 refs/12 §6 砍拍或加中段锚")
    elif static:
        print("VERDICT: 局部静止 —— 上面标 STATIC 的区间就是，回该段的拍里找")
    elif ratio < 0.4:
        print("VERDICT: 前紧后松（动作量掉到前半的 %.0f%%）—— 拍数超预算，按 refs/12 §6 砍拍"
              % (ratio * 100))
    else:
        print("VERDICT: 全程有动作")
    return static


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--marks", default="0,0.25,0.5,0.75,0.98")
    ap.add_argument("--thresh", type=float, default=1.5)
    a = ap.parse_args()
    marks = [float(x) for x in a.marks.split(",")]
    if not os.path.exists(a.video):
        sys.exit("not found: " + a.video)
    probe(a.video, marks, a.thresh)


if __name__ == "__main__":
    main()
