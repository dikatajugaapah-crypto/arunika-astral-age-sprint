#!/usr/bin/env python3
"""Build ASTRAL AGE — a 60s vertical pilot video from 8 original stills.

Pipeline (all original work, no borrowed footage/music):
  1. Generate an original synth-pad score procedurally (stdlib only):
     slow sine-chord pads + a soft chime arpeggio, written as score.wav.
  2. Turn each still in shots/shot-N.jpg into an ~8.375s slow-zoom clip
     (zoompan, 30 fps, 1080x1920) and join the 8 clips with 1s crossfades,
     for a 60s total.
  3. Mux video (H.264) + score (AAC) into video.mp4 at the repo root.

Run:  python3 build_video.py   (needs ffmpeg/ffprobe on PATH)
"""
import math
import os
import struct
import subprocess
import wave

HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS_DIR = os.path.join(HERE, "shots")
OUT_MP4 = os.path.join(HERE, "video.mp4")
SCORE_WAV = os.path.join(HERE, "score.wav")

FPS = 30
W, H = 1080, 1920
SEG = 8.375          # seconds per shot clip (before crossfade overlap)
XFADE = 1.0          # seconds of crossfade between shots
N_SHOTS = 8
DURATION = N_SHOTS * SEG - (N_SHOTS - 1) * XFADE  # 60.0 s
SR = 44100

# Four slow pad chords (Hz), one per 15 s quarter of the video.
CHORDS = [
    [110.00, 164.81, 220.00, 261.63, 329.63],  # Am9
    [87.31, 174.61, 220.00, 261.63, 349.23],   # Fmaj7
    [130.81, 164.81, 196.00, 246.94, 329.63],  # Cmaj7
    [98.00, 146.83, 220.00, 293.66, 246.94],   # Gadd9
]
# Soft chime arpeggio (A minor pentatonic, Hz), one note every 1.875 s.
CHIMES = [440.00, 523.25, 587.33, 659.25, 783.99, 880.00, 1046.50, 783.99]


def make_score(path):
    """Write a 60 s stereo 16-bit WAV: sine-chord pads + chime arpeggio."""
    total = int(DURATION * SR)
    frames = [0.0] * total
    quarter = DURATION / 4.0
    for n in range(total):
        t = n / SR
        # Pad: current chord, slow attack/release across its 15 s quarter.
        qi = min(3, int(t / quarter))
        local = (t - qi * quarter) / quarter
        env = min(1.0, local / 0.25) * min(1.0, (1.0 - local) / 0.25)
        pad = 0.0
        for f in CHORDS[qi]:
            pad += math.sin(2 * math.pi * f * t)
            pad += 0.35 * math.sin(2 * math.pi * f * 1.005 * t)  # shimmer
        pad *= 0.055 * env
        # Chime: one note every 1.875 s, exponential decay + 2nd harmonic.
        chime = 0.0
        step = 1.875
        idx = int(t / step)
        lt = t - idx * step
        f = CHIMES[idx % len(CHIMES)]
        decay = math.exp(-lt * 1.6)
        chime = (math.sin(2 * math.pi * f * t)
                 + 0.4 * math.sin(2 * math.pi * f * 2 * t)) * 0.16 * decay
        # Global fade in/out over the whole minute.
        g = min(1.0, t / 2.0) * min(1.0, (DURATION - t) / 3.0)
        frames[n] = (pad + chime) * g
    peak = max(abs(v) for v in frames) or 1.0
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        buf = bytearray()
        for v in frames:
            s = max(-1.0, min(1.0, v / peak * 0.9))
            iv = int(s * 32767)
            buf += struct.pack("<hh", iv, iv)
        wf.writeframes(bytes(buf))
    print(f"wrote {path} ({DURATION:.1f}s)")


def run(cmd):
    print("+ " + " ".join(cmd))
    subprocess.run(cmd, check=True)


def build_video():
    seg_files = []
    frames = int(SEG * FPS)
    for i in range(1, N_SHOTS + 1):
        seg = os.path.join(HERE, f"_seg{i}.mp4")
        seg_files.append(seg)
        run([
            "ffmpeg", "-v", "error", "-y", "-loop", "1",
            "-i", os.path.join(SHOTS_DIR, f"shot-{i}.jpg"),
            "-vf", (f"scale=1080:1920:force_original_aspect_ratio=increase,"
                    f"crop=1080:1920,"
                    f"zoompan=z='min(zoom+0.00045,1.12)':d={frames}:"
                    f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:"
                    f"fps={FPS}"),
            "-frames:v", str(frames), "-c:v", "libx264", "-pix_fmt", "yuv420p",
            seg,
        ])
    # Chain 1 s crossfades. Each segment is frames/FPS seconds long, so the
    # k-th join sits at k * (seg_len - XFADE); offset + duration must not
    # exceed the first input's length (251 frames @ 30 fps = 8.3667 s,
    # not 8.375 s — the earlier 7.375 s offsets overran it and ffmpeg
    # failed with exit 234).
    seg_len = frames / FPS
    filt = f"[0:v][1:v]xfade=transition=fade:duration={XFADE}:offset={seg_len - XFADE:.3f}[x1]"
    cur = "[x1]"
    for k in range(2, N_SHOTS):
        off = k * (seg_len - XFADE)
        filt += (f";{cur}[{k}:v]xfade=transition=fade:duration={XFADE}:"
                 f"offset={off:.3f}[x{k}]")
        cur = f"[x{k}]"
    inputs = []
    for s in seg_files:
        inputs += ["-i", s]
    inputs += ["-i", SCORE_WAV]
    run(["ffmpeg", "-v", "error", "-y"] + inputs +
        ["-filter_complex", filt, "-map", cur,
         "-map", f"{N_SHOTS}:a", "-t", f"{DURATION:.3f}",
         "-c:v", "libx264", "-crf", "20", "-preset", "medium",
         "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
         "-movflags", "+faststart", OUT_MP4])
    for s in seg_files:
        os.remove(s)
    print(f"wrote {OUT_MP4}")


if __name__ == "__main__":
    missing = [f"shots/shot-{i}.jpg" for i in range(1, N_SHOTS + 1)
               if not os.path.exists(os.path.join(SHOTS_DIR, f"shot-{i}.jpg"))]
    if missing:
        raise SystemExit(f"missing stills: {', '.join(missing)}")
    if not os.path.exists(SCORE_WAV):
        make_score(SCORE_WAV)
    else:
        print(f"reusing existing {SCORE_WAV}")
    build_video()
