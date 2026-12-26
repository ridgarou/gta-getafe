"""Check map projection against the road graph, independent of generator math."""
from pathlib import Path
import json
import hashlib
import io
import math
import struct
from PIL import Image

world=Path(__file__).resolve().parents[1]/"world"
data=json.loads((world/"city.json").read_text())
left,top,right,bottom=data["bounds"]
detail=json.loads((world/"detail.json").read_text("utf-8"))
assert len(data["crossings"])==len(detail["stripes"])
for stripe,p in zip(detail["stripes"],data["crossings"]):
    assert stripe[:2]==p and 1.<stripe[2]**2+stripe[3]**2<145.
assert len(detail["parks"])>40 and sum(1 for s in detail["stripes"] if s[4])>70
for category,xy in detail["features"]:
    assert category in {"park","garden","pitch","rail","walk","bike","carpark","business","square","play","water","campus","plot","field"}
    assert len(xy)%2==0 and len(xy)>=(6 if category in ("park","garden","pitch") else 4)
    assert all(left<=x<=right and top<=z<=bottom for x,z in zip(xy[::2],xy[1::2]))
for name in ("carpark","business","square","play","water","campus","plot","field"):
    assert any(v[0]==name and len(v[1])>=6 for v in detail["features"]), name
print(f"Verified {len(detail['features'])} local features, {len(detail['stripes'])} mapped crossings")
boundaries=data["boundaries"]
assert {int(v[7]) for v in boundaries}==set(range(6))
assert all(math.hypot(u-x,v-z)>.002 and 0<h<=3 for x,z,u,v,a,b,h,k in boundaries)
decks=data["decks"]
assert len({int(v[7]) for v in decks})==9
assert sum(math.hypot(v[0]-v[3],v[2]-v[5]) for v in decks if v[7])>1200
assert all(1.3<row[6]<5 for row in decks)
assert len(data["islands"])>=140
print(f"Verified {len(boundaries)} barrier sections, {len(decks)} elevated surfaces and {len(data['islands'])} islands")
maps=[Image.open(world/f"atlas{i}.png").convert("RGB") for i in range(2)]
w,h=maps[0].size
for i in range(2):
    with Image.open(world/f"aerial{i}.webp") as aerial:
        assert aerial.size==(4096,4096)
        aerial.load()
with Image.open(world/"aerial_centre.webp") as centre:
    assert centre.size==(4096,4096)
    centre.load()
    assert centre.convert("L").entropy()>5, "Central aerial image missing detail"
with (world/"zoom.k13").open("rb") as pack:
    assert pack.read(4)==b"K13A"
    count,=struct.unpack("<I",pack.read(4))
    records=(world.parent/"tools/data/zoom.sha256").read_text().splitlines()
    assert count==len(records)==84
    header=struct.Struct("<ffffIII")
    tiles=[header.unpack(pack.read(header.size)) for _ in range(count)]
    names=set()
    sizes=[row[2]/row[4] for row in tiles]
    assert all(a>=b for a,b in zip(sizes,sizes[1:])), "Render coarser imagery first"
    for kind,px,pz,title in data["points"]:
        if kind in {"clinic","culture","retail"}:
            assert any(x<px<x+w and y<pz<y+h and w/res<.34 for x,y,w,h,res,*_ in tiles), title
    for (x,z,tw,th,pixels,start,n),record in zip(tiles,records):
        assert pack.tell()==start and 0<n<4*1024*1024
        raster=pack.read(n)
        digest,filename=record.split()
        assert hashlib.sha256(raster).hexdigest()==digest
        with Image.open(io.BytesIO(raster)) as frame:
            assert frame.size==(pixels,pixels) and frame.format=="JPEG"
            frame.load()
            assert frame.convert("L").entropy()>3.
        if filename.startswith("pnoa-"):
            _,a,b,_=filename.split("-")
            names.add((int(a),int(b)))
            assert abs(left+tw*int(a)-x)<.001 and abs(top+th*int(b)-z)<.001
            assert abs(tw*8-(right-left))<.001 and abs(th*4-(bottom-top))<.001
    assert len(names)==32 and not pack.read(1)
print(f"Verified the index, projection, source hashes and decoding of {count} zoom tiles")
guide=(world.parent/"game/guide.gd").read_text(encoding="utf-8")
count=guide.count('["')
with Image.open(world.parent/"assets/postales.jpg") as sheet:
    assert count>=70 and sheet.size==(1600,180*((count+4)//5)), (count,sheet.size)
    for n in range(count):
        x,y=320*(n%5),180*(n//5)
        assert sheet.crop((x,y,x+320,y+180)).convert("L").entropy()>3, ("Empty postcard", n)
print(f"Verified the three aerial maps and {count} in-engine postcards")
hits=total=0
for a,b,r,name,kind,*_ in data["edges"]:
    if kind!=2 or r<4:continue
    u,v=data["nodes"][a],data["nodes"][b]
    x=round(((u[0]+v[0])/2-left)*2*w/(right-left))
    y=round(((u[1]+v[1])/2-top)*h/(bottom-top))
    if not (1<=x<2*w-1 and 1<=y<h-1):continue
    total+=1
    if max(maps[i//w].getpixel((i%w,j))[0] for i in range(x-1,x+2) for j in range(y-1,y+2))>=152:
        hits+=1
print(f"Roads with a mapped centreline within one pixel: {hits}/{total}")
assert total>100 and hits/total>.975
