#!/usr/bin/env python3
"""QA medido: probe + congelado + loudness. Stdlib + ffmpeg/ffprobe."""
import json, re, subprocess, sys

def run(cmd): return subprocess.run(cmd, capture_output=True, text=True)

def main():
    args = sys.argv[1:]
    freeze = 0.5
    if "--freeze" in args:
        i = args.index("--freeze")
        try: freeze = float(args[i + 1])
        except (IndexError, ValueError):
            print("uso: qa_video.py arquivo.mp4 [--freeze 0.5]"); return 2
        args = args[:i] + args[i + 2:]
    if len(args) != 1:
        print("uso: qa_video.py arquivo.mp4 [--freeze 0.5]"); return 2
    path = args[0]
    probe = run(["ffprobe", "-v", "quiet", "-print_format", "json",
                 "-show_format", "-show_streams", path])
    if probe.returncode != 0:
        print(f"Failed: ffprobe nao leu {path}"); return 1
    data = json.loads(probe.stdout); fmt = data.get("format", {})
    v = next((s for s in data.get("streams", []) if s["codec_type"] == "video"), {})
    a = next((s for s in data.get("streams", []) if s["codec_type"] == "audio"), {})
    dur = float(fmt.get("duration", 0)); size_mb = int(fmt.get("size", 0)) / 1e6
    num, _, den = (v.get("avg_frame_rate") or "0/1").partition("/")
    fps = float(num) / float(den or 1)
    print(f"video: {v.get('width')}x{v.get('height')} {v.get('codec_name')} "
          f"fps={fps:.1f} duracao={dur:.2f}s tamanho={size_mb:.2f}MB")
    print(f"audio: {a.get('codec_name', 'SEM AUDIO')} {a.get('sample_rate', '-')}Hz")
    fr = run(["ffmpeg", "-i", path, "-vf", f"freezedetect=n=-60dB:d={freeze}",
              "-map", "0:v", "-f", "null", "-"])
    events = re.findall(r"freeze_(start|end|duration): ([\d.]+)", fr.stderr)
    freezes, start = [], None
    for kind, val in events:
        if kind == "start": start = float(val)
        elif kind == "duration" and start is not None:
            freezes.append((start, float(val))); start = None
    if start is not None:  # congelado ate o fim: ffmpeg nao emite duration
        freezes.append((start, max(dur - start, 0)))
    for s, d in freezes: print(f"CONGELADO: inicio={s:.2f}s duracao={d:.2f}s")
    if not freezes: print(f"freeze: nenhum trecho >= {freeze}s")
    loud_ok, loud = False, "sem audio"
    if a:
        ln = run(["ffmpeg", "-i", path, "-map", "0:a", "-af",
                  "loudnorm=print_format=json", "-f", "null", "-"])
        m = re.search(r'"input_i"\s*:\s*"([-\d.]+)"', ln.stderr)
        tp = re.search(r'"input_tp"\s*:\s*"([-\d.]+)"', ln.stderr)
        if m and tp:
            lufs, peak = float(m.group(1)), float(tp.group(1))
            loud = f"{lufs:.2f} LUFS, true-peak {peak:.2f} dBTP"
            loud_ok = -15.0 <= lufs <= -13.0 and peak <= -1.5
    print(f"loudness: {loud} (alvo -14+-1 LUFS, TP <= -1.5)")
    ok = bool(v) and not freezes and loud_ok
    print("Done: QA medido e dentro do alvo." if ok
          else "Failed: corrigir o item acima e remediar.")
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
