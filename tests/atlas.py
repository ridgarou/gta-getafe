"""Check map projection against the road graph, independent of generator math."""
from pathlib import Path
import json
from PIL import Image

world=Path(__file__).resolve().parents[1]/"world"
data=json.loads((world/"city.json").read_text())
left,top,right,bottom=data["bounds"]
maps=[Image.open(world/f"atlas{i}.png").convert("RGB") for i in range(2)]
w,h=maps[0].size
for i in range(2):
    with Image.open(world/f"aerial{i}.webp") as aerial:
        assert aerial.size==(4096,4096)
        aerial.load()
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
