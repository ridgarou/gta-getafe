"""Query the PNOA orthophoto service on the exact game grid (no runtime network).
Only needed to refresh the redistributable offline map assets. Requires GDAL.
Obra derivada de PNOA, consulta 2026. CC BY 4.0 scne.es, ign.es.
"""
from pathlib import Path
import argparse
import hashlib
import json
import subprocess
from urllib.parse import urlencode

HOST="https://www.ign.es/wms-inspire/pnoa-ma"
BOUNDS=(-2830.,-3510.,13840.,4560.)
COLS,ROWS=8,4
SIDE=2048
# Axis order in WMS 1.1.1 is longitude, latitude for EPSG:4326.


def query(x,z,size=SIDE):
    left,north,right,south=BOUNDS
    lon=lambda value: -3.731+(left+(right-left)*value/COLS)/85019
    lat=lambda value: 40.3047-(north+(south-north)*value/ROWS)/111041
    bbox=','.join(f'{v:.9f}' for v in (lon(x),lat(z+1),lon(x+1),lat(z)))
    return HOST+'?'+urlencode(dict(SERVICE='WMS',VERSION='1.1.1',REQUEST='GetMap',
        LAYERS='OI.OrthoimageCoverage',STYLES='',SRS='EPSG:4326',BBOX=bbox,
        WIDTH=size,HEIGHT=size,FORMAT='image/jpeg'),safe=':,/')


def fetch(folder,x,z,pixels=SIDE):
    url=query(x,z,pixels)
    dst=folder/f"pnoa-{x}-{z}-{pixels}.jpg"
    if not dst.exists():
        temp=dst.with_suffix('.tmp')
        subprocess.run(['curl','-fsSL','--max-time','90','--retry','2',url,'-o',str(temp)],check=True)
        if temp.read_bytes()[:3]!=b'\xff\xd8\xff':raise ValueError(f'Not a JPEG from {url}')
        temp.replace(dst)
    info=json.loads(subprocess.check_output(['gdalinfo','-json',str(dst)]))
    if info['size']!=[pixels,pixels] or len(info['bands'])!=3:raise ValueError(str(dst))
    print(dst.name,dst.stat().st_size,flush=True)
    return dst


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cache',type=Path)
    parser.add_argument('--size',type=int,default=SIDE,choices=(2048,4096))
    parser.add_argument('--tiles',nargs='*')
    args=parser.parse_args()
    args.cache.mkdir(exist_ok=True,parents=True)
    tiles=args.tiles or [f'{x}-{z}' for z in range(ROWS) for x in range(COLS)]
    for name in tiles:
        x,z=map(int,name.split('-'))
        if not (0<=x<COLS and 0<=z<ROWS):raise ValueError(name)
        fetch(args.cache,x,z,args.size)
    if not args.tiles: bake(args.cache,args.size)


def bake(cache,size):
    """Two 4096 px pages keep the base map within the GL texture limit."""
    world=Path(__file__).resolve().parents[1]/'world'
    records=[]
    for page in range(2):
        parts=['<VRTDataset rasterXSize="4096" rasterYSize="4096">']
        for band in [1,2,3]:
            parts.append(f'<VRTRasterBand dataType="Byte" band="{band}">')
            for z in range(4):
                for i in range(4):
                    x=i+page*4
                    f=f'pnoa-{x}-{z}-{size}.jpg'
                    if band==1:records.append((f,hashlib.sha256((cache/f).read_bytes()).hexdigest()))
                    parts.append(f'<SimpleSource resampling="average"><SourceFilename relativeToVRT="1">{f}</SourceFilename><SourceBand>{band}</SourceBand><SrcRect xOff="0" yOff="0" xSize="{size}" ySize="{size}"/><DstRect xOff="{i*1024}" yOff="{z*1024}" xSize="1024" ySize="1024"/></SimpleSource>')
            parts.append('</VRTRasterBand>')
        vrt=cache/f'page{page}.vrt'
        vrt.write_text(''.join(parts)+'</VRTDataset>')
        dest=world/f'aerial{page}.webp'
        subprocess.run(['gdal_translate','-q','-of','WEBP','-co','QUALITY=77','-co','METHOD=5',str(vrt),str(dest)],check=True)
        dest.with_suffix('.webp.import').write_text('[remap]\n\nimporter="keep"\n')
    (world.parent/'tools/data/pnoa.sha256').write_text(''.join(f'{v}  {k}\n' for k,v in records))

if __name__=="__main__":main()
