# -*- coding: utf-8 -*-
"""H3 本机管线 · 一键工具

用法（在任意目录）：
    python h3_tool.py status                     # 看 GPU 功耗/利用率/显存 + 引擎状态
    python h3_tool.py check <图.png>             # 检查首帧图是否符合 H3 要求
    python h3_tool.py stage <图.png> <名字>       # 把图转成 640x1120 8-bit 放进 h3in
    python h3_tool.py start                      # 启动 H3 引擎（8299）
    python h3_tool.py kill                       # 杀掉所有 H3/Krea 进程
    python h3_tool.py run <job.json>             # 跑单个作业（带功耗监控与重试）
    python h3_tool.py post <清单.json>           # 后期：拼接+放大+调色+字幕+混音

依赖：%USERPROFILE%\\测试\\.krea\\h3_guard.py / h3_runner.py 必须存在。
"""
import json
import os
import subprocess
import sys

KREA = r"%USERPROFILE%\测试\.krea"
H3DIR = r"%USERPROFILE%\测试\.h3"
H3IN = os.path.join(KREA, "h3in")
H3OUT = os.path.join(KREA, "h3out", "video")
OUT3 = os.path.join(KREA, "out3")
FF = r"C:\MiniMaxH3\venv\Lib\site-packages\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v7.1.exe"
PY = r"%USERPROFILE%\Documents\ds\w\local-sd\venv\Scripts\python.exe"
BASE = "http://127.0.0.1:8299"

sys.path.insert(0, KREA)


def smi():
    out = subprocess.run(["nvidia-smi",
                          "--query-gpu=power.draw,utilization.gpu,memory.used,memory.free",
                          "--format=csv,noheader,nounits"],
                         capture_output=True, text=True, timeout=10)
    line = out.stdout.strip().splitlines()[0]
    pw, util, used, free = [float(x.strip()) for x in line.split(",")]
    return pw, util, used, free


def cmd_status():
    pw, util, used, free = smi()
    print("功耗 %.1fW  利用率 %.0f%%  显存 已用%.0f/空闲%.0f MB" % (pw, util, used, free))
    if util >= 90 and pw < 45:
        print(">> 判定：在换页（假死）—— 建议 kill 后重跑")
    elif util >= 60 and pw >= 55:
        print(">> 判定：正常计算")
    elif util < 20:
        print(">> 判定：空闲")
    else:
        print(">> 判定：加载中或过渡态")
    try:
        import urllib.request
        urllib.request.urlopen(BASE + "/system_stats", timeout=3).read()
        print("引擎 8299：在线")
    except Exception:
        print("引擎 8299：离线")
    for name, d in [("h3in", H3IN), ("h3out/video", H3OUT), ("out3", OUT3)]:
        n = len(os.listdir(d)) if os.path.isdir(d) else -1
        print("  %-12s %s (%d 个文件)" % (name, d, n))


def cmd_check(path):
    from PIL import Image
    im = Image.open(path)
    w, h = im.size
    print("尺寸 %dx%d  模式 %s  格式 %s" % (w, h, im.mode, im.format))
    ok = True
    if im.mode != "RGB":
        print("  ✗ 模式必须是 RGB（当前 %s）——16-bit 或 P 模式会报 Invalid image file" % im.mode)
        ok = False
    if w % 2 or h % 2:
        print("  ✗ 宽高必须都是偶数（当前 %dx%d）" % (w, h))
        ok = False
    if (w, h) not in [(640, 1120), (480, 832)]:
        print("  ! 建议 640x1120 或 480x832，当前 %dx%d（H3 能跑但可能被拉伸）" % (w, h))
    print("  %s" % ("✓ 可以送进 H3" if ok else "✗ 需要先转换"))


def cmd_stage(src, name):
    from PIL import Image
    im = Image.open(src).convert("RGB")
    w, h = im.size
    nh = 1120
    nw = int(round(w * nh / h))
    im2 = im.resize((nw, nh), Image.LANCZOS)
    left = max(0, (nw - 640) // 2)
    im2 = im2.crop((left, 0, left + 640, nh))
    os.makedirs(H3IN, exist_ok=True)
    dst = os.path.join(H3IN, name + ".png")
    im2.save(dst, "PNG")
    print("已写入 %s (%dx%d, 8-bit RGB)" % (dst, *im2.size))


def cmd_start():
    import h3_guard
    if h3_guard.alive(BASE):
        print("引擎已在线")
        return
    print("启动 H3 引擎...")
    print("就绪" if h3_guard.restart_engine(BASE) else "启动失败")


def cmd_kill():
    subprocess.run(["powershell", "-NoProfile", "-Command",
                    "Get-Process python,node -ErrorAction SilentlyContinue | "
                    "Where-Object { $_.Path -match 'local-sd|MiniMaxH3|ComfyUI' } | "
                    "Stop-Process -Force -ErrorAction SilentlyContinue"],
                   capture_output=True)
    import time
    time.sleep(6)
    cmd_status()


def cmd_run(job_path):
    import h3_guard
    import h3_runner
    job = json.load(open(job_path, encoding="utf-8"))
    if not h3_guard.alive(BASE):
        print("引擎不在线，启动...")
        h3_guard.restart_engine(BASE)
    ok = h3_runner.run_job(job, job_path, os.path.join(KREA, "h3_tool_node.log"),
                           max_attempts=2, paging_limit_s=420)
    print("结果:", "成功" if ok else "失败")


def cmd_post(spec_path):
    """spec: {"shots":[{"src":"...","frames":124}], "srt":[...], "out":"...","music":"..."}"""
    spec = json.load(open(spec_path, encoding="utf-8"))
    shots = spec["shots"]
    out = spec["out"]
    total = 0.0
    segs = []
    for i, s in enumerate(shots):
        dur = s["frames"] / 24.0
        segs.append((s["src"], total, dur))
        total += dur
    print("总时长 %.2fs，%d 镜" % (total, len(shots)))

    lst = os.path.join(KREA, "_post_list.txt")
    with open(lst, "w", encoding="utf-8") as f:
        for src, a, d in segs:
            f.write("file '%s'\n" % src)

    grade = ("eq=contrast=1.06:saturation=1.05:brightness=-0.004,"
             "vignette=PI/5.5,noise=alls=4:allf=t+u,"
             "scale=1080:1920:flags=lanczos,setsar=1,"
             "unsharp=7:7:0.7:7:7:0.0,format=yuv420p")
    joined = os.path.join(KREA, "_post_joined.mp4")
    subprocess.run([FF, "-y", "-hide_banner", "-loglevel", "error",
                    "-f", "concat", "-safe", "0", "-i", lst,
                    "-vf", grade, "-c:v", "libx264", "-preset", "slow", "-crf", "18",
                    "-pix_fmt", "yuv420p", "-r", "24",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", joined], check=True)
    print("拼接+调色 -> %s" % joined)

    cmd = [FF, "-y", "-hide_banner", "-loglevel", "error", "-i", joined]
    if spec.get("music"):
        cmd += ["-i", spec["music"]]
        fc = ("[1:a]atrim=0:%.2f,asetpts=N/SR/TB,volume=%.2f,"
              "afade=t=in:st=0:d=2,afade=t=out:st=%.2f:d=3[bg];"
              "[0:a]volume=0.8[amb];[amb][bg]amix=inputs=2:duration=longest:dropout_transition=0,"
              "loudnorm=I=-17:TP=-2:LRA=10,aresample=48000[ao]"
              % (total, spec.get("music_volume", 0.45), total - 3))
        cmd += ["-filter_complex", fc, "-map", "0:v", "-map", "[ao]"]
    else:
        cmd += ["-map", "0:v", "-map", "0:a", "-af", "loudnorm=I=-17:TP=-2:LRA=10"]

    if spec.get("srt"):
        srt = spec["srt"]
        esc = srt.replace("\\", "/").replace(":", "\\:")
        vf = ("subtitles='%s':force_style='FontName=Microsoft YaHei,FontSize=16,"
              "PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=1,"
              "Outline=1.4,Shadow=0.8,Alignment=2,MarginV=26'" % esc)
        cmd += ["-vf", vf]

    cmd += ["-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p",
            "-r", "24", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
            "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    print("成片 -> %s" % out)

    # 自检：末尾能不能抽到帧
    import tempfile
    for t in [max(0, total - 1.0), total * 0.75]:
        p = os.path.join(tempfile.gettempdir(), "h3chk_%.1f.png" % t)
        subprocess.run([FF, "-y", "-hide_banner", "-loglevel", "error",
                        "-ss", "%.2f" % t, "-i", out, "-frames:v", "1", p],
                       capture_output=True)
        print("  抽帧 %.1fs -> %s" % (t, "OK" if os.path.exists(p) else "失败（该段无画面！）"))


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    c = sys.argv[1]
    if c == "status":
        cmd_status()
    elif c == "check":
        cmd_check(sys.argv[2])
    elif c == "stage":
        cmd_stage(sys.argv[2], sys.argv[3])
    elif c == "start":
        cmd_start()
    elif c == "kill":
        cmd_kill()
    elif c == "run":
        cmd_run(sys.argv[2])
    elif c == "post":
        cmd_post(sys.argv[2])
    else:
        print("未知命令:", c)
        print(__doc__)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
