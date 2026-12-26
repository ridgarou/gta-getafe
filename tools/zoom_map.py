"""Pack street-level zoom tiles on the game grid. No requests at runtime.

Source: PNOA / IGN, scne.es, CC BY 4.0, 2026. Preserve each original JPEG
without another lossy encode. A packed index allows lazy reads on Windows.
"""
import argparse
import hashlib
from pathlib import Path
import struct
import subprocess

from PIL import Image
from pnoa import BOUNDS, COLS, ROWS, SIDE, HOST, fetch


ROOT=Path(__file__).resolve().parents[1]
# Name, east, south, side in metres. The three older map levels remain intact.
PLACES={
    'universidad':(369,-1630,515),'perales':(6345,-2118,308),
    'bercial':(-465,-2186,819),'norte':(1191,-1910,840),
    'coliseum':(1363,-2335,352),'molinos':(2440,-1545,810),
    'casa':(1756,-1523,440),'sanmarcos':(2756,730,746),
    'sector':(-1416,1380,551),'buena':(-1899,489,640),
    'hospital':(-853,-875,465),'margaritas':(336,-1437,777),
    'juan':(962,-664,845),'isidro':(-172,310,350),
    'olivos':(4054,-1452,735),'ribera':(6220,-2430,721),'angeles':(2465,-500,810)
}
DETAILS={
    'c212':(6770.7,-2076.7,155),'saeta':(299.4,340.1,172),
    'ferial':(-320,-2054,213),'estadio':(1265.6,-2017,116),
    'fuentesbuena':(-1944,435,163),'arcoeste':(1976.52,-1436,165),
    'fuenteisidro':(-235.6,441.3,136),'parroquiaperales':(6353,-2164,194)
}
# These closer views of the new public venues use ~25-30 cm per output
# pixel. They follow the streets and include all eight pedestrian overpasses.
NEIGHBOURS={
    'carmen':(5876,-2124,330),'julian':(6270,-1926,316),
    'csperales':(6213,-2117,280),'csbercial':(-651,-2315,289),
    'csnorte':(1245,-1921,308),'cssector':(-1520,920,292),
    'csgreco':(-521,698,279),'csjuan':(464,-102,273),
    'csciudades':(1468,-1063,285),'csmorate':(705,-955,263),
    'csangeles':(1180,-541,278),'csmargas':(88,-1322,282),
    'alhondiga':(-578,196,296),'victoriakent':(377,-1621,310),
    'estudiantes':(-685,292,264),'lagos':(-768,-138,279),
    'pasarelagreco':(-604,610,278),'puentemolinos':(1808,-1830,310),
    'andalucia':(1879,-997,310),'pasarelabercial':(167,-2206,270),
    'pasarelaolivos':(3324,-674,270),'leganes':(-825,-976,265),
    'america':(1030,-1198,261),'goya':(951,-2259,278),
    'cerro':(3940,-447,327),'catedral':(146,69,265),'madrid':(-13,-176,289)
}
ENTRY=struct.Struct('<ffffIII')


def site(folder,filename,pixels,x,z,side):
    dst=folder/filename
    left=(x-.5*side)/85019-3.731
    right=(x+.5*side)/85019-3.731
    low=40.3047-(z+.5*side)/111041
    high=40.3047-(z-.5*side)/111041
    if not dst.exists():
        url=(f'{HOST}?SERVICE=WMS&VERSION=1.1.1&REQUEST=GetMap&LAYERS=OI.OrthoimageCoverage'
             f'&STYLES=&SRS=EPSG:4326&BBOX={left:.7f},{low:.7f},{right:.7f},{high:.7f}'
             f'&WIDTH={pixels}&HEIGHT={pixels}&FORMAT=image/jpeg')
        temp=dst.with_suffix('.tmp')
        subprocess.run(['curl','-fsSL','--proto','=https','--max-time','90','--retry','2',url,'-o',str(temp)],check=True)
        if not temp.read_bytes().startswith(b'\xff\xd8\xff'):raise ValueError(url)
        temp.replace(dst)
    return dst


def pack(cache,survey,details):
    dest=ROOT/'world/zoom.k13'
    frames=[]
    left,north,right,south=BOUNDS
    w,h=(right-left)/COLS,(south-north)/ROWS
    for z in range(ROWS):
        for x in range(COLS):
            path=cache/f'pnoa-{x}-{z}-{SIDE}.jpg'
            if not path.exists():path=fetch(cache,x,z)
            frames.append((path,left+w*x,north+h*z,w,h,SIDE))
    for group,folder,prefix,pixels in [(PLACES,survey,'ortho-',1024),(DETAILS,details,'mapa-',750),(NEIGHBOURS,details,'mapa-',1024)]:
        for name,(x,z,size) in group.items():
            path=site(folder,prefix+name+'.jpg',pixels,x,z,size)
            frames.append((path,x-size*.5,z-size*.5,size,size,pixels))
    frames.sort(key=lambda t:-t[3]/t[5])
    records=[]
    offset=8+len(frames)*ENTRY.size
    with dest.open('wb') as out:
        out.write(b'K13A'+struct.pack('<I',len(frames)))
        for path,x,z,w,h,px in frames:
            with Image.open(path) as frame:
                if frame.format!='JPEG' or frame.size!=(px,px):raise ValueError(f'Bad aerial tile {path.name} {frame.size}')
                frame.verify()
            length=path.stat().st_size
            out.write(ENTRY.pack(x,z,w,h,px,offset,length))
            offset+=length
        for path,*_ in frames:
            image=path.read_bytes()
            out.write(image)
            records.append(f'{hashlib.sha256(image).hexdigest()}  {path.name}\n')
    assert dest.stat().st_size==offset
    (ROOT/'tools/data/zoom.sha256').write_text(''.join(records))
    print(len(frames),'images,',dest.stat().st_size,'bytes')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cache',type=Path)
    parser.add_argument('--survey',type=Path)
    parser.add_argument('--details',type=Path)
    args=parser.parse_args()
    args.cache.mkdir(exist_ok=True,parents=True)
    pack(args.cache,args.survey or args.cache,args.details or args.cache)
