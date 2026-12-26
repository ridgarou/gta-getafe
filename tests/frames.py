"""Fail the graphical job for empty, frozen or mixed-resolution capture sets."""
from pathlib import Path
import sys
from itertools import combinations
from PIL import Image, ImageChops, ImageStat

def check(folder):
    samples = {}
    resolution = None
    for path in sorted(folder.glob("*.png")):
        with Image.open(path) as frame:
            resolution = resolution or frame.size
            if frame.size != resolution or frame.width < 1024 or frame.height < 576:
                raise ValueError(f"{path.name} unexpected resolution {frame.size}")
            sample = frame.convert("L").resize((192,108), Image.Resampling.BOX)
            if sample.entropy() < 3.2 or ImageStat.Stat(sample).stddev[0] < 8:
                raise ValueError(f"{path.name} is blank or lacks contrast")
            samples[path.stem] = sample
    if len(samples) < 2:
        raise ValueError("Too few frames")
    for a,b in combinations(samples, 2):
        delta = ImageChops.difference(samples[a],samples[b])
        if delta.getextrema()[1] < 4:
            raise ValueError(f"{a} and {b} show the same frame")
    print(f"Verified {len(samples)} distinct frames at {resolution[0]} x {resolution[1]}")

if __name__ == "__main__":
    check(Path(sys.argv[1]))
