"""Bundle the 40 captured scenes and gameplay map as a local, standalone HTML guide."""
import argparse
from base64 import b64encode
from hashlib import sha256
from html import escape
import json
import math
from pathlib import Path
from PIL import Image, ImageStat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FONTS = ROOT / "assets/fonts"
WORLD = ROOT / "world"
GENERIC = {"", "Vía urbana", "Zona peatonal", "Vía de servicio", "Camino rural", "Calle sin nombre"}


def read(path):
    return path.read_text(encoding="utf-8")


def as_json(item):
    # A name in OpenStreetMap may contain markup, including a closing script tag.
    return (json.dumps(item, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
            .replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
            .replace("\u2028", "\\u2028").replace("\u2029", "\\u2029"))


def b64(path):
    return b64encode(path.read_bytes()).decode("ascii")


def layers(work):
    city = json.loads(read(WORLD / "city.json"))
    layer = json.loads(read(WORLD / "detail.json"))
    nav = json.loads(read(work / "nav.json"))
    search = json.loads(read(work / "search.json"))
    if len(nav["places"]) != 40 or len(search) != 1291 or len(city["areas"]) != 32:
        raise ValueError("Update the text and route indices for the new build")
    names = {}
    edges = []
    for a, b, width, street, kind, _, _ in city["edges"]:
        key = -1 if street in GENERIC else names.setdefault(street, len(names))
        edges.append([a, b, round(width, 2), key, kind])
    gis = {key: city[key] for key in ("bounds", "nodes", "perimeter", "lakes", "river", "airfield")}
    gis.update(areas=[v[1:4] for v in city["areas"]], districts=list(city["districts"].values()),
               names=list(names), edges=edges, buildings=city["polygons"], features=layer["features"],
               stripes=layer["stripes"], walk=nav["missions"][0]["legs"])
    return gis, search, nav["places"]


def read_faces(work, places):
    metadata = []
    frames = []
    sizes = set()
    fingerprints = {}
    cube = work / "cube"
    for i, (name, x, y) in enumerate(places, 1):
        info = json.loads(read(cube / f"{i:02}.json"))
        if info["name"] != name or math.dist(info["location"], (x, y)) > .01:
            raise ValueError(f"Wrong place {i}: {name}")
        metadata.append(info)
        face = []
        for j in range(6):
            pic = cube / f"{i:02}-{j}.webp"
            with Image.open(pic) as img:
                sizes.add(img.size)
                if img.format != "WEBP" or img.width != img.height or img.width < 512:
                    raise ValueError(f"Bad face size {pic}")
                if max(ImageStat.Stat(img).stddev) < 1:
                    raise ValueError(f"Empty face {pic}")
            # Two unobstructed zeniths at the same hour legitimately share the same sky.
            fingerprint = sha256(pic.read_bytes()).digest()
            if fingerprint in fingerprints:
                previous, face_id, hour = fingerprints[fingerprint]
                if j != 4 or face_id != j or hour != info["time"]:
                    raise ValueError(f"Duplicated face in {i} and {previous}")
            fingerprints[fingerprint] = (i, j, info["time"])
            face.append("data:image/webp;base64," + b64(pic))
        frames.append(face)
    if len(sizes) != 1 or len(frames) != len(places):
        raise ValueError(f"Repeated or inconsistent faces: {sizes}, {len(fingerprints)} frames")
    print(f"{len(places)} landmarks, {len(places)*6} faces, {len(fingerprints)} unique at {sizes.pop()}", flush=True)
    return metadata, frames


def main(work, out):
    gis, search, places = layers(work)
    metadata, frames = read_faces(work, places)
    photos = []
    for suffix in ("0", "1", "_centre"):
        photo = WORLD / f"aerial{suffix}.webp"
        with Image.open(photo) as img:
            if img.size != (4096, 4096):
                raise ValueError(f"Missing aerial tile {photo}")
        photos.append("data:image/webp;base64," + b64(photo))
    html = read(HERE / "atlas.html")
    css = (read(HERE / "atlas.css").replace("FONT_OUTFIT", b64(FONTS / "Outfit.ttf"))
           .replace("FONT_BARLOW", b64(FONTS / "BarlowCondensed-BlackItalic.ttf"))
           .replace("POSTALES", b64(ROOT / "assets/postales.jpg")))
    licenses = "\n\n".join(read(FONTS / f"{f}-OFL.txt") for f in ("Outfit", "Barlow"))
    js = "\n".join(read(HERE / f"{f}.js") for f in ("camera", "map", "places", "atlas"))
    body = '(()=>{\n"use strict";\n' + js + "\n})();"
    info = {"GIS": gis, "SEARCH": search, "PLACES": metadata, "ORTHO": photos, "CUBES": frames}
    html = html.replace("FONT_NOTICES", escape(licenses)).replace("/*VISOR_CSS*/", css)
    html = html.replace("/*VISOR_JS*/", body)
    # Stream the large payload separately. Keep the final directory free of any temporary data.
    before, after = html.split("/*VISOR_DATA*/")
    out.mkdir(parents=True, exist_ok=True)
    path = out / "Getafe-360-0.4.0.html"
    tmp = path.with_suffix(".html.tmp")
    with tmp.open("w", encoding="utf-8", newline="\n") as f:
        f.write(before)
        for key, value in info.items():
            f.write("const " + key + "=" + as_json(value) + ";\n")
        f.write(after)
    tmp.replace(path)
    print(path, f"{path.stat().st_size/1048576:.1f} MiB", sha256(path.read_bytes()).hexdigest())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work", type=Path, default=ROOT / "build/guia")
    parser.add_argument("--out", type=Path, default=ROOT / "dist")
    args = parser.parse_args()
    main(args.work, args.out)
