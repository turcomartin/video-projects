"""Make the motion evidence for critics who can only see stills.

For each cut: one strip of frames at FULL frame rate around the cut (6 before, 6 after).
Also a shot-length table. Critics judge rhythm, easing and repeated beats from these.

  python3 cut_strips.py out/reel.mp4 --cuts 5,10,15 --out critique/cuts
  python3 cut_strips.py out/reel.mp4 --detect --out critique/cuts      # find cuts (scene change)

Writes critique/cuts/cut_<t>.png and critique/cuts/shots.md.
"""
import argparse, json, os, re, subprocess


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=r_frame_rate,width,height:format=duration", "-of", "json", path],
                         capture_output=True, text=True, check=True).stdout
    j = json.loads(out); s = j["streams"][0]
    n, d = s["r_frame_rate"].split("/")
    return float(n) / float(d), float(j["format"]["duration"])


def detect(path, thr):
    p = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-vf", f"select='gt(scene,{thr})',showinfo",
                        "-an", "-f", "null", "-"], capture_output=True, text=True)
    return [round(float(m), 3) for m in re.findall(r"pts_time:([0-9.]+)", p.stderr)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--cuts", default="", help="comma list of cut times in seconds (from the shot list)")
    ap.add_argument("--detect", action="store_true", help="find cuts with ffmpeg scene detection")
    ap.add_argument("--thr", type=float, default=0.3)
    ap.add_argument("--before", type=int, default=6)
    ap.add_argument("--after", type=int, default=6)
    ap.add_argument("--width", type=int, default=180)
    ap.add_argument("--out", default="critique/cuts")
    a = ap.parse_args()
    fps, dur = probe(a.video)
    cuts = [float(c) for c in a.cuts.split(",") if c.strip()]
    if a.detect:
        cuts = sorted(set(cuts + detect(a.video, a.thr)))
    os.makedirs(a.out, exist_ok=True)
    n = a.before + a.after
    for c in cuts:
        f0 = max(0, int(round(c * fps)) - a.before)
        png = os.path.join(a.out, f"cut_{c:06.2f}.png")
        # label first, so the number is the frame number in the video
        vf = (f"drawtext=text='%{{n}}':x=6:y=6:fontsize=36:fontcolor=yellow:box=1:boxcolor=black@0.6,"
              f"select='between(n\\,{f0}\\,{f0 + n - 1})',scale={a.width}:-2,"
              f"tile={n}x1:padding=4:color=white")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.video, "-vf", vf, "-frames:v", "1", "-vsync", "vfr", png],
                       check=True)
        print("strip:", png, f"(frames {f0}-{f0 + n - 1}, cut after frame {f0 + a.before - 1})")
    bounds = [0.0] + cuts + [dur]
    rows = ["| Shot | Start s | End s | Length s | Frames |", "| --- | --- | --- | --- | --- |"]
    for i in range(len(bounds) - 1):
        ln = bounds[i + 1] - bounds[i]
        flag = "  <- under 1 s: can it be read?" if ln < 1.0 else ""
        rows.append(f"| {i + 1} | {bounds[i]:.2f} | {bounds[i + 1]:.2f} | {ln:.2f} | {round(ln * fps)} |{flag}")
    md = os.path.join(a.out, "shots.md")
    with open(md, "w") as fh:
        fh.write(f"fps {fps:.3f}, duration {dur:.2f} s, {len(cuts)} cuts\n\n" + "\n".join(rows) + "\n")
    print("\n".join(rows))
    print("table:", md)


if __name__ == "__main__":
    main()
