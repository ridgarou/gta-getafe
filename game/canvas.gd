extends Control
## Canvas helpers in the logical 1440 × 810 frame. Vector symbols keep the HUD font-independent.
const FACE=preload("res://assets/fonts/Outfit.ttf")
const BLOCK=preload("res://assets/fonts/BarlowCondensed-Bold.ttf")
const SPEED=preload("res://assets/fonts/BarlowCondensed-BlackItalic.ttf")
const W=1440.
const H=810.
const PAPER=Color("f7f5e9")
const HONEY=Color("ffcc46")
const MINT=Color("50e5c4")
const CORAL=Color("ff654c")
const BLUE=Color("479ef0")
const LIGHT=Color("b8cad0")
const FADE=Color("8da5b3")
const INK=Color("091420")
const NIGHT=Color("06101a")
const SHADOW=Color("040b13a4")
const PANEL=Color("081522ed")
const PANEL2=Color("122533f5")
const LINE=Color("9dcbdd32")
var g
var bold:FontVariation
var med:FontVariation
var display:FontVariation
var cover:GradientTexture2D
var muted:GradientTexture2D
var shade:GradientTexture2D
var bottom:GradientTexture2D
var items=[]
var hover:=-1
var selected:=0
var cursor=Vector2.ZERO
var mouse_nav:=false
var anim:=0.0
var since:=0.
var scroll:=0
var tab:=0
var page:=0
var hotmap=false
var old_mode=""

func make_gradient(colors:PackedColorArray,offsets:PackedFloat32Array,vertical:=false):
	var grad=Gradient.new()
	grad.colors=colors
	grad.offsets=offsets
	var texture=GradientTexture2D.new()
	texture.gradient=grad
	texture.width=4 if vertical else 512
	texture.height=256 if vertical else 4
	texture.fill_from=Vector2.ZERO
	texture.fill_to=Vector2.DOWN if vertical else Vector2.RIGHT
	return texture

func initialize(game):
	g=game
	mouse_filter=Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	bold=FontVariation.new()
	bold.base_font=FACE
	bold.variation_opentype={TextServerManager.get_primary_interface().name_to_tag("wght"):700}
	med=FontVariation.new()
	med.base_font=FACE
	med.variation_opentype={TextServerManager.get_primary_interface().name_to_tag("wght"):510}
	display=FontVariation.new()
	display.base_font=BLOCK
	display.spacing_glyph=4
	cover=make_gradient([Color("051120f9"),Color("061525e8"),Color("0c1c3119"),Color("10223108")],[0.,.31,.514,1.])
	muted=make_gradient([Color("051120f9"),Color("061525e8"),Color("0c1c3159"),Color("10223118")],[0.,.31,.65,1.])
	shade=make_gradient([Color("04101ef2"),Color("041122d5"),Color("0a192daf"),Color("0c203489")],[0.,.28,.6,1.])
	bottom=make_gradient([Color("080f1c00"),Color("05101a30"),Color("040913ae")],[.0,.62,1.],true)

func ink(c:Color,a:float)->Color:
	return Color(c.r,c.g,c.b,a)

func text_width(s:String,font:Font,n:int)->float:
	return font.get_string_size(s,HORIZONTAL_ALIGNMENT_LEFT,-1,n).x

func txt(s:String,x:float,y:float,n:=20,color:=PAPER,font:Font=null,align:=0,max_width:float=-1.,outline:=0):
	if !font:font=med
	var pos=Vector2(x,y)
	if align!=0:pos.x-=text_width(s,font,n)*(.5 if align==1 else 1.)
	if outline>0:draw_string_outline(font,pos,s,HORIZONTAL_ALIGNMENT_LEFT,max_width,n,outline,Color("060d16bf"))
	draw_string(font,pos,s,HORIZONTAL_ALIGNMENT_LEFT,max_width,n,color)

func fit(s:String,x:float,y:float,n:int,max_w:float,color:=PAPER,font:Font=null,align:=0,min_size:=12):
	if !font:font=med
	var size_px=n
	while size_px>min_size and text_width(s,font,size_px)>max_w:size_px-=1
	txt(s,x,y,size_px,color,font,align,max_w+2.)

func paragraph(s:String,x:float,y:float,w:float,n:=19,color:=PAPER,font:Font=null,gap:=5)->float:
	if !font:font=med
	var line=""
	for word in s.split(" "):
		if text_width(line+" "+word,font,n)>w and line!="":
			txt(line,x,y,n,color,font)
			y+=n+gap
			line=""
		line+=(" " if line!="" else "")+word
	if line!="":txt(line,x,y,n,color,font)
	return y+n+gap

func bg(x:float,y:float,w:float,h:float,color:Color):
	draw_rect(Rect2(x,y,w,h),color)
func line(a:Vector2,b:Vector2,c:Color,width:=2.):
	draw_line(a,b,c,width,true)
func slash(x:float,y:float,w:float,h:float,c:Color,s:=11.):
	draw_colored_polygon([Vector2(x+s,y),Vector2(x+w,y),Vector2(x+w-s,y+h),Vector2(x,y+h)],c)
func panel(x:float,y:float,w:float,h:float,color:=PANEL,r:=12.):
	draw_colored_polygon([Vector2(x,y),Vector2(x+w,y),Vector2(x+w,y+h-r),Vector2(x+w-r,y+h),Vector2(x,y+h)],color)
func round_box(x:float,y:float,w:float,h:float,c:Color,r:=8.):
	r=minf(minf(w,h)*.5,r)
	if r<.5:
		bg(x,y,w,h,c)
		return
	var corners=PackedVector2Array()
	for j in 4:
		var center=[Vector2(x+w-r,y+r),Vector2(x+w-r,y+h-r),Vector2(x+r,y+h-r),Vector2(x+r,y+r)][j]
		for k in 6:corners.append(center+Vector2.RIGHT.rotated((j-1+k*.2)*PI*.5)*r)
	draw_colored_polygon(corners,c)

func dot(p:Vector2,r:float,c:Color):
	draw_circle(p,r,c,true,-1.,true)

func triangle(p:Vector2,rad:float,heading:float,c:Color):
	draw_colored_polygon([p+Vector2(0,-rad).rotated(heading),p+Vector2(rad*.773,rad*.754).rotated(heading),
		p+Vector2(0,rad*.41).rotated(heading),p+Vector2(-rad*.773,rad*.754).rotated(heading)],c)

func star(p:Vector2,rad:float,c:Color):
	var points=PackedVector2Array()
	for i in 10:points.append(p+Vector2.UP.rotated(i*PI/5.)*rad*(1. if i%2==0 else .44))
	draw_colored_polygon(points,c)

func arrow(p:Vector2,rad:float,angle:float,c:Color,weight:=2.):
	var a=Vector2(1,0).rotated(angle)
	line(p-a*rad,p+a*rad,c,weight)
	line(p+a*rad,p+a.rotated(PI*.57)*rad*.71,c,weight)
	line(p+a*rad,p+a.rotated(-PI*.57)*rad*.71,c,weight)

func symbol(kind:String,p:Vector2,r:float,c:Color):
	var w=maxf(1.65,r*.155)
	match kind:
		"play":draw_colored_polygon([p+Vector2(-.55,-.84)*r,p+Vector2(.86,0)*r,p+Vector2(-.55,.84)*r],c)
		"pause":
			for s in [-1,1]:line(p+Vector2(s*.31,-.74)*r,p+Vector2(s*.31,.74)*r,c,r*.36)
		"star","story":star(p,r,c)
		"clinic":
			for v in [Vector2.RIGHT,Vector2.DOWN]:
				line(p-v*r*.89,p+v*r*.89,c,r*.61)
		"culture":
			draw_colored_polygon([p+Vector2(-1.,-.39)*r,p+Vector2(0,-.96)*r,p+Vector2(1.,-.39)*r],c)
			for i in [-1,0,1]:
				line(p+Vector2(i*.566,-.26)*r,p+Vector2(i*.566,.613)*r,c,w)
			line(p+Vector2(-.93,.79)*r,p+Vector2(.93,.79)*r,c,w)
		"retail":
			round_box(p.x-.8*r,p.y-.33*r,1.6*r,1.17*r,c,.14*r)
			draw_arc(p+Vector2.UP*r*.32,r*.44,PI,TAU,13,c,w,true)
		"bridge":
			draw_arc(p+Vector2.DOWN*r*.46,r*.839,PI,TAU,18,c,w,true)
			line(p+Vector2(-.98,.42)*r,p+Vector2(.98,.42)*r,c,w)
			for i in [-1,1]:
				line(p+Vector2(i*.48,-.17)*r,p+Vector2(i*.48,.6)*r,c,w*.74)
		"flag":
			line(p+Vector2(-.6,.86)*r,p+Vector2(-.6,-.87)*r,c,w)
			for i in 3:
				for j in 2:
					if (i+j)%2==0:bg(p.x+(-.56+.445*i)*r,p.y+(-.817+.42*j)*r,r*.457,r*.44,c)
		"pin","gps","custom":
			draw_arc(p+Vector2.UP*r*.262,r*.54,PI*.73,PI*2.27,30,c,w,true)
			for s in [-1,1]:line(p+Vector2(s*.42,.071)*r,p+Vector2.DOWN*r*.876,c,w)
			dot(p+Vector2.UP*r*.272,r*.152,c)
		"map","travel":
			for i in 4:
				var a=p+Vector2(-.88+.587*i,-.731+(i%2)*.24)*r
				var b=a+Vector2(0,r*1.24)
				line(a,b,c,w)
				if i<3:
					var d=Vector2(.587,.24*(1-i%2*2))*r
					line(a,a+d,c,w)
					line(b,b+d,c,w)
		"gear","settings":
			draw_arc(p,r*.556,0.,TAU,24,c,w,true)
			dot(p,.211*r,c)
			for j in 8:line(p+Vector2.UP.rotated(j*PI/4)*r*.573,p+Vector2.UP.rotated(j*PI/4)*r*.898,c,w*1.37)
		"garage","tool","shop":
			var q=p+Vector2(.35,-.35)*r
			line(p+Vector2(-.71,.71)*r,q,c,w*1.8)
			draw_arc(q,r*.434,-.38,4.,19,c,w*1.81,true)
		"car","dealer":
			round_box(p.x-r,p.y-r*.31,2*r,.79*r,c,r*.159)
			for s in [-1,1]:
				line(p+Vector2(.781*s,-.241)*r,p+Vector2(.49*s,-.759)*r,c,w)
				line(p+Vector2(.682*s,.381)*r,p+Vector2(.682*s,.743)*r,c,w*1.76)
				dot(p+Vector2(.641*s,.047)*r,r*.163,INK if c!=INK else HONEY)
			line(p+Vector2(-.55,-.77)*r,p+Vector2(.55,-.77)*r,c,w)
		"exit":
			line(p+Vector2(-.65,-.748)*r,p+Vector2(-.65,.748)*r,c,w)
			for s in [-1,1]:line(p+Vector2(-.7,.7*s)*r,p+Vector2(.019,.7*s)*r,c,w)
			arrow(p+Vector2(.298,0)*r,r*.627,0.,c,w)
		"help","gamepad":
			draw_arc(p,r*.852,0.,TAU,36,c,w,true)
			txt("?",p.x,p.y+r*.49,int(r*1.5),c,BLOCK,1)
		"cash":
			txt("€",p.x,p.y+r*.6,int(r*1.72),c,BLOCK,1)
		"music","radio":
			dot(p+Vector2(-.48,.45)*r,.29*r,c)
			dot(p+Vector2(.438,.271)*r,.29*r,c)
			line(p+Vector2(-.25,.44)*r,p+Vector2(-.25,-.64)*r,c,w)
			line(p+Vector2(.664,.284)*r,p+Vector2(.664,-.8)*r,c,w)
			line(p+Vector2(-.32,-.617)*r,p+Vector2(.727,-.79)*r,c,w*1.79)
		"time":
			draw_arc(p,.86*r,0,TAU,34,c,w,true)
			line(p,p+Vector2.UP*.53*r,c,w)
			line(p,p+Vector2(.395,.194)*r,c,w)
		"plus","health":
			bg(p.x-.257*r,p.y-.77*r,.514*r,1.54*r,c)
			bg(p.x-.77*r,p.y-.257*r,1.54*r,.514*r,c)
		"photo":
			draw_rect(Rect2(p.x-r,p.y-r*.55,r*2,r*1.28),c,false,w,true)
			draw_arc(p+Vector2.DOWN*.058*r,.413*r,0,TAU,24,c,w,true)
			bg(p.x-.482*r,p.y-.866*r,.964*r,.318*r,c)
		"wardrobe":
			var vertices=PackedVector2Array()
			for q in [Vector2(-.36,-.84),Vector2(-.99,-.454),Vector2(-.747,-.015),Vector2(-.516,-.131),Vector2(-.516,.806),Vector2(.516,.806),Vector2(.516,-.131),Vector2(.747,-.015),Vector2(.99,-.454),Vector2(.36,-.84),Vector2(0,-.52)]:vertices.append(p+q*r)
			draw_colored_polygon(vertices,c)
		"save":
			draw_rect(Rect2(p.x-r*.77,p.y-r*.77,r*1.54,r*1.54),c,false,w,true)
			bg(p.x-r*.41,p.y-r*.698,r*.82,r*.61,c)
			bg(p.x-r*.445,p.y+r*.268,r*.89,r*.49,c)
		"badge":
			draw_rect(Rect2(p.x-r,p.y-r*.66,r*2,r*1.32),c,false,w,true)
			for s in [-1,1]:dot(p+Vector2(s*r*.423,-r*.074),r*.185,c)
		"air":
			for side in [-1,1]:
				line(p+Vector2(0,-.3)*r,p+Vector2(side*.9,.12)*r,c,w*1.54)
				line(p+Vector2(0,.61)*r,p+Vector2(side*.34,.84)*r,c,w*1.18)
			line(p+Vector2.UP*r,p+Vector2.DOWN*r*.7,c,w*1.6)
		"close":
			for i in [-1,1]:line(p+Vector2(-.6,-.6*i)*r,p+Vector2(.6,.6*i)*r,c,w)
		"check":
			line(p+Vector2(-.8,0)*r,p+Vector2(-.26,.62)*r,c,w*1.42)
			line(p+Vector2(-.26,.62)*r,p+Vector2(.87,-.57)*r,c,w*1.42)
		"phone":
			draw_rect(Rect2(p.x-r*.52,p.y-r*.875,r*1.04,r*1.75),c,false,w,true)
			dot(p+Vector2.DOWN*.521*r,r*.12,c)
		_:arrow(p,r*.91,0.,c,w)

func fmt_dist(d:float)->String:
	return ("%d m"%maxi(0,roundi(d))) if d<999.5 else ("%.1f km"%(d*.001)).replace(".",",")
func euros(value:int)->String:
	if value>=1000:return "%d.%03d €"%[floori(value/1000.),value%1000]
	return "%d €"%value
func game_clock()->String:
	return "%02d:%02d" % [floori(g.hour),floori(fmod(g.hour,1.)*60.)]
func marker_title()->String:
	if g.waypoint!=Vector2.INF:return g.destination_name
	if g.jobs.active:return g.jobs.job[0]
	return "Destino"
func cap(x:float,y:float,key:String,label:="",fg:=PAPER,size_px:=16)->float:
	var key_width=maxf(28.,text_width(key,BLOCK,size_px+1)+16.)
	round_box(x,y-20,key_width,27.,fg,5.)
	txt(key,x+key_width*.5,y+0.,size_px+1,INK,BLOCK,1)
	var next=x+key_width+8.
	if !label.is_empty():
		txt(label,next,y,size_px,fg,bold)
		next+=text_width(label,bold,size_px)+15.
	return next

func header(title:String,subtitle:String,accent:=MINT):
	slash(53,44,12,37,accent,7)
	txt(title,81,82,57,PAPER,SPEED)
	txt(subtitle,52,111,17,LIGHT,med)
	txt(euros(g.cash),1384,69,32,HONEY,BLOCK,2)
	txt(g.zone[1].to_upper()+"   /   "+game_clock(),1383,98,17,PAPER,BLOCK,2)
	bg(52,127,1335,1.45,LINE)

func hit(r:Rect2,action:String,data=null)->int:
	var index=items.size()
	items.append([r,action,data])
	return index

func button(x:float,y:float,w:float,h:float,title:String,action:String,value=null,icon:="",small:="",selected_flag:=false,flat:=false)->bool:
	var n=hit(Rect2(x,y,w,h),action,value)
	var focus=n==selected or (mouse_nav and n==hover)
	var main=INK if focus else PAPER
	if focus:
		slash(x-3,y,w+6,h,HONEY,9)
		slash(x-12,y,5+8,h,HONEY,9)
	elif !flat:panel(x,y,w,h,PANEL2 if !selected_flag else Color("185359"),7.)
	if selected_flag and !focus:bg(x,y+5,4,h-10,MINT)
	var pad=21.
	if !icon.is_empty():
		symbol(icon,Vector2(x+31,y+h*.51),minf(13.,h*.28),main if focus else MINT)
		pad=59.
	var room=w-pad-19.
	if !small.is_empty():room-=text_width(small,BLOCK,18)+18
	var size_px=23 if h>=54 else 19 if h>=42 else 17
	fit(title,x+pad,y+h*.5+size_px*.34,size_px,room,main,bold)
	if !small.is_empty():txt(small,x+w-21,y+h*.5+6,18,main if focus else LIGHT,BLOCK,2)
	return focus
