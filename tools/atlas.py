"""Original cartographic rendering for the HUD from the same shapes as the 3D view."""
from PIL import Image, ImageDraw
from streets import BOUNDS, AIRFIELD, HILL, STADIUM
from mesh import GRASS, ROAD, FIELD, WATER, CEMENT, TILE


def bake(m,root):
    W,H=6144,3072
    ss=2
    l,t,r,south=BOUNDS
    image=Image.new("RGB",(W*ss,H*ss),"#162e33")
    g=ImageDraw.Draw(image)
    def pt(x,y):return round((x-l)/(r-l)*W*ss),round((y-t)/(south-t)*H*ss)
    def path(seq):return [pt(x,y) for x,y in seq]
    def width(w):return max(1,round(w*W*ss/(r-l)))
    def rect(f,c):g.rectangle((pt(*f[:2]),pt(*f[2:])),fill=c)
    g.polygon(path(m.g.boundary),fill='#1d3940',outline='#57777a',width=3)
    for outline in m.g.districts.values():
        g.polygon(path(outline),fill='#253e4a',outline='#385461',width=2)
    for p,k in m.map_hues:
        hue={GRASS:'#315d4f',ROAD:'#384e5b',TILE:'#415764',FIELD:'#27433e',
             WATER:'#287897',CEMENT:'#2e4653'}.get(k,'#465968')
        g.polygon(path(p),fill=hue)
    rect(AIRFIELD,'#324d52')
    rect((758,690,814,2350),'#657781')
    rect((784,703,788,2334),'#d0d6da')
    rect((490,1126,728,1691),'#405765')
    rect((1300,-2413,1424,-2265),'#527088')
    rect((1321,-2397,1405,-2283),'#427361')
    g.line(path(m.g.river.coords),fill='#316359',width=width(78),joint='curve')
    g.line(path(m.g.river.coords),fill='#2d87a7',width=width(38),joint='curve')
    for xy,h in m.polygons:
        g.polygon(path(zip(xy[::2],xy[1::2])),fill='#445b67' if h<11 else '#4c626f')
    edges=sorted(m.g.edges,key=lambda e:0 if e[4] in (3,4) else 2 if e[4]==2 else 1)
    for color in (False,True):
        for a,b,w,name,k,one,circle in edges:
            c=['#778b99','#5d7480','#adbac4','#a99381','#596f65'][k]
            ww=width(w*2.15+(2.2 if k==2 else 0.))
            g.line((pt(*m.g.nodes[a]),pt(*m.g.nodes[b])),fill=c if color else '#162d37',width=ww if color else ww+3)
    # Separate 3K pages avoid a hardware dependency on textures wider than 4096.
    for j in range(2):
        tile=image.crop((j*W,0,(j+1)*W,H*ss)).resize((W//2,H),Image.Resampling.LANCZOS)
        tile.save(root/f'atlas{j}.png',compress_level=7)
