"""Close-up of the centre for the paper and aerial navigation layers.
© PNOA, Instituto Geográfico Nacional, scne.es, CC BY 4.0, 2026.
The local frame is the same one as in extract_osm.py.
"""
from pathlib import Path
import argparse
import hashlib
import subprocess

from pnoa import HOST, urlencode

EXTENT = -576, -944, 704, 336
PIXELS = 4096
ROOT = Path(__file__).resolve().parents[1]


def centre_url():
    left, top, right, bottom = EXTENT
    bbox = [-3.731 + left / 85019, 40.3047 - bottom / 111041,
            -3.731 + right / 85019, 40.3047 - top / 111041]
    return HOST + '?' + urlencode(dict(
        SERVICE='WMS', VERSION='1.1.1', REQUEST='GetMap',
        LAYERS='OI.OrthoimageCoverage', STYLES='', SRS='EPSG:4326',
        BBOX=','.join(f'{v:.9f}' for v in bbox),
        WIDTH=PIXELS, HEIGHT=PIXELS, FORMAT='image/jpeg'), safe=':,/')


def main(cache):
    cache.mkdir(exist_ok=True, parents=True)
    photo = cache / 'centro-4096.jpg'
    if not photo.exists():
        temp = photo.with_suffix('.tmp')
        subprocess.run(['curl', '-fsSL', '--max-time', '100', '--retry', '2',
                        centre_url(), '-o', str(temp)], check=True)
        if not temp.read_bytes().startswith(b'\xff\xd8\xff'):
            raise RuntimeError('Expected JPEG from IGN')
        temp.replace(photo)
    dest = ROOT / 'world' / 'aerial_centre.webp'
    subprocess.run(['gdal_translate', '-q', '-of', 'WEBP', '-co', 'QUALITY=78',
                    '-co', 'METHOD=5', str(photo), str(dest)], check=True)
    dest.with_suffix('.webp.import').write_text('[remap]\n\nimporter="keep"\n')
    digest = hashlib.sha256(photo.read_bytes()).hexdigest()
    (ROOT / 'tools/data/centre.sha256').write_text(f'{digest}  {photo.name}\n')
    print(photo.name, digest, dest.stat().st_size)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cache', type=Path)
    main(parser.parse_args().cache)
