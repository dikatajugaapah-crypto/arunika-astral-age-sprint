"""ASTRAL AGE entrypoint (make.fun program/v1).

Copies the entry's still sheet (keyframes.jpg, made from video.mp4 with
the exact commands in the competition RULES) to /output/entry.png and
prints that path. Standard library only.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "keyframes.jpg")


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "entry.png")
    if not os.path.exists(SRC):
        raise SystemExit(f"missing still sheet: {SRC}")
    shutil.copyfile(SRC, out)
    print(out)


if __name__ == "__main__":
    main()
