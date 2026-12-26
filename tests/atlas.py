"""Check map projection against the road graph, independent of generator math."""
from pathlib import Path
import json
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
    assert category in {"park","garden","pitch","rail","walk","bike"}
    assert len(xy)%2==0 and len(xy)>=(6 if category in ("park","garden","pitch") else 4)
    assert all(left<=x<=right and top<=z<=bottom for x,z in zip(xy[::2],xy[1::2]))
print(f"Verified {len(detail['features'])} local features, {len(detail['stripes'])} mapped crossings")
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
guide=(world.parent/"game/guide.gd").read_text(encoding="utf-8")
count=guide.count('["')
with Image.open(world.parent/"assets/postales.jpg") as sheet:
    assert count>=40 and sheet.size==(1600,180*((count+4)//5)), (count,sheet.size)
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
