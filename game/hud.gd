extends "res://game/canvas.gd"
var chart
var distance_box:=0.

func _status():
	# Time, economy and wanted level.
	var box=Vector2(1164,37)
	panel(box.x,box.y,232,44,Color("07141fe6"),10.)
	symbol("time",box+Vector2(23,22),9.,MINT)
	txt(game_clock(),1205,66,21,PAPER,BLOCK)
	bg(1263,48,1.,22.,LINE)
	txt(euros(g.cash),1377,68,27,HONEY,BLOCK,2)
	if g.traffic.level>0:
		panel(1156,90,240,74,Color("111729ed"),11)
		var pulse=.55+.45*sin(anim*10.36)
		bg(1156,90,120,4,BLUE.lerp(CORAL,pulse))
		bg(1276,90,120,4,CORAL.lerp(BLUE,pulse))
		for i in 5:star(Vector2(1186+45*i,113),13,HONEY if i<g.traffic.level else Color("4a5964"))
		var arrested=g.traffic.arrest>0.
		var gap=g.traffic.escape
		txt("DETENCIÓN" if arrested else "PERDIENDO LA ALERTA" if gap>0 else "EN PERSECUCIÓN",1172,148,15,CORAL if arrested else PAPER,BLOCK)
		var progress=g.traffic.arrest/3.3 if arrested else gap/(6.+g.traffic.level*2.7)
		bg(1157,161,232*clampf(progress,0.,1.),3.,CORAL if arrested else MINT)
	if g.save_pulse>0.:
		symbol("save",Vector2(1411,57),8.,ink(MINT,g.save_pulse*.74))

func _mission():
	var j=g.jobs
	var custom=g.waypoint!=Vector2.INF
	var show_card=g.card_time>0. and g.card and g.subtitles
	if !custom and !j.active:
		if !show_card:
			panel(43,38,311,54,Color("061525d7"))
			symbol("phone",Vector2(69,65),13.,MINT)
			txt("TAB   ·   "+("Historias y encargos" if j.story<j.CHAPTERS.size() else "Encargos y colección"),94,72,17,PAPER,bold)
		return
	var color=MINT if custom else HONEY
	var timer=!custom and j.running and j.job[4]>0
	var h=111. if timer else 87.
	var x=44.
	var y=36.
	var w=410.
	panel(x+2,y+4,w,h,Color("09122159"),15.)
	panel(x,y,w,h,Color("081522ed"),15.)
	bg(x,y,4.,h,color)
	slash(x+16,y+14,36.,29,color,6.)
	symbol("pin" if custom else ("flag" if timer else "star"),Vector2(x+34,y+28),10.,INK)
	fit(marker_title().to_upper(),x+61,y+37,27,w-152,PAPER,BLOCK)
	var badge="GPS" if custom else "%02d / %02d"%[j.stage+1,j.job[5].size()]
	txt(badge,x+w-20,y+35,17,color,BLOCK,2)
	var detail="Sigue la ruta marcada" if custom else j.description()
	if !custom and j.current[0]=="stop" and g.vehicle and g.focus2().distance_to(j.objective)<16. and absf(g.vehicle.speed)>=3.05:
		detail="Frena hasta detenerte"
	if !custom and j.current[0]=="air" and g.driving.stalled:detail="Acelera para recuperar sustentación"
	fit(detail,x+19,y+69,18,w-36,PAPER,med)
	if timer:
		var ratio=j.remaining/j.job[4]
		var col=CORAL if ratio<.26 else HONEY
		txt("%01d:%04.1f"%[floori(j.remaining/60.),fmod(j.remaining,60.)],x+19,y+99,19,col,BLOCK)
		bg(x+86,y+88,w-109,5.,LINE)
		bg(x+86,y+88,(w-109)*ratio,5.,col)

func _objective():
	if g.destination==Vector2.INF:return
	var is_custom=g.waypoint!=Vector2.INF
	var col=MINT if is_custom else HONEY
	var d=g.focus2().distance_to(g.destination)
	if d<4.2:return
	var height=g.nav.ground(g.destination)+3.94
	if !is_custom and g.jobs.active:
		if g.jobs.current[0]=="air":height=g.jobs.current[4]+31.
		if g.jobs.current[0]=="gallery":height=g.jobs.current[4]+1.85
	var point=Vector3(g.destination.x,height,g.destination.y)
	var behind=g.camera.is_position_behind(point)
	var projected=g.camera.unproject_position(point)
	if behind:
		var right=Vector2(-g.camera.aim().y,g.camera.aim().x)
		projected=Vector2(1358 if right.dot(g.destination-g.focus2())>=0 else 82,381)
	var on_screen=Rect2(86,125,1268,546).has_point(projected)
	projected=projected.clamp(Vector2(84,163),Vector2(W-84,638))
	if projected.x<331 and projected.y>481:projected.y=481.
	if projected.y>532 and projected.x>1066:projected.y=532.
	if d>15 or !on_screen:
		var marker=projected+Vector2.UP*(19 if on_screen else 0)
		dot(marker,16.,INK)
		dot(marker,13.,col)
		if !on_screen:
			arrow(marker,8,0. if projected.x>728 else PI,INK,2.4)
		else:symbol("flag" if !is_custom else "pin",marker,9.,INK)
		var s=fmt_dist(d)
		var w=text_width(s,BLOCK,17)+18
		round_box(marker.x-w*.5,marker.y+18,w,24.,INK,5.)
		txt(s,marker.x,marker.y+36,17,PAPER,BLOCK,1)

func _radar():
	var x=44.
	var y=562.
	var w=259.
	round_box(x-5,y-6,w+10,197.,Color("05131de8"),7.)
	bg(x,y+163,w,10,Color("333f4d"))
	var a=g.health/100.
	bg(x,y+163,125*a,9,MINT if g.health>=32 else CORAL)
	for i in range(1,5):bg(x+25*i,y+162,1,11,INK)
	var amount=g.vehicle.nitro if g.vehicle else g.stamina
	bg(x+133,y+163,126*amount/100.,9,Color("57b1f4") if g.vehicle else HONEY)
	bg(x+125,y+161,8,15,INK)
	txt("SALUD",x,y+187,11,LIGHT,BLOCK)
	txt("TURBO" if g.vehicle else "ENERGÍA",x+w,y+187,11,LIGHT,BLOCK,2)
	var text=g.zone[1]
	if g.zone_timer>0.:
		var title_width=maxf(text_width(text.to_upper(),SPEED,32),text_width(g.street,bold,17))
		panel(x-4,y-75,clampf(title_width+28.,194.,453.),66,Color("05121dc5"))
		fit(text.to_upper(),x+8,y-42,32,425,PAPER,SPEED)
		fit(g.street,x+8,y-19,17,394,PAPER,bold)
	else:
		var s=text+"   /   "+g.street if g.street!="Getafe" else text
		var length=minf(434.,text_width(s,bold,16)+24.)
		panel(x-4,y-42,length,32,Color("07141fe4"),6.)
		fit(s,x+8,y-20,16,length-21.,PAPER,bold)
	if g.route_length>0:
		var goal=fmt_dist(g.route_length)
		var col=MINT if g.waypoint!=Vector2.INF else HONEY
		var w1=text_width(goal,BLOCK,19)+48
		panel(x+w+10,y+118,w1,37,Color("07141fec"),7.)
		symbol("gps",Vector2(x+w+30,y+136),9.,col)
		txt(goal,x+w+48,y+143,19,PAPER,BLOCK)
		if !g.turn_hint.is_empty():
			var hint=g.turn_hint
			var at=Vector2(x+w+32,y+82)
			var sign_turn=signf(hint.angle)
			panel(at.x-22,at.y-27,223.,55.,Color("07141fec"),7.)
			line(at+Vector2(0,12),at+Vector2(0,-6),col,3.)
			arrow(at+Vector2(sign_turn*6.,-6.),7.6,0. if sign_turn>0 else PI,col,3.)
			txt(fmt_dist(hint.distance),at.x+23,at.y-3,19,col,BLOCK)
			var next=hint.name.replace("Calle ","C/ ").replace("Avenida ","Av. ")
			fit(next,at.x+23,at.y+17,15,168,PAPER,bold)

func _speed():
	var car=g.vehicle
	if !car:return
	if car.indicator!=0 and !g.camera.cockpit.visible:
		for side in [-1,1]:
			if car.indicator!=2 and car.indicator!=side:continue
			var px=1263.+side*26.
			var flash=car.flash.x if side==-1 else car.flash.y
			var tone=MINT if flash>.5 else Color("506765")
			panel(px-19.,541.,38.,30.,Color("071522df"))
			arrow(Vector2(px,556.),7.,0. if side==1 else PI,tone,3.)
	if g.camera.cockpit.visible:
		# The instrument panel carries the live speed, gear and station.
		var tint_bar=MINT if car.health>31. else CORAL
		panel(1153,702,242,48,Color("071522df"))
		symbol("tool",Vector2(1179,725),11.,tint_bar)
		txt(car.spec.name.to_upper(),1200,727,18,PAPER,BLOCK)
		bg(1200,733,172,3,Color("566374"))
		bg(1200,733,172.*car.health/100.,3,tint_bar)
		return
	var x=1146.
	var y=629.
	var ratio=clampf(absf(car.speed)/car.spec.max,0.,1.16)
	var air=car.drive_type=="air"
	var bikes=car.code=="bike"
	var water=car.code=="boat"
	var bar=MINT if g.driving.boosting else HONEY
	slash(x-7,y,259,120,Color("071321e8"),22.)
	slash(x+227,y+9,23,111,bar,20.)
	var kmh=roundi(absf(car.speed)*3.6)
	var speed_text="%03d"%kmh
	var zeros=2 if kmh<10 else 1 if kmh<100 else 0
	txt(speed_text,x+37,y+87,84,PAPER,SPEED)
	if zeros:txt("0".repeat(zeros),x+37,y+87,84,Color("6b7480"),SPEED)
	txt("KM/H",x+174,y+84,19,LIGHT,BLOCK)
	var gear="R" if car.speed<-.5 else "N" if kmh<2 else str(clampi(1+floori(ratio*6.),1,6))
	if air:gear="A"
	if bikes or water:gear="D"
	slash(x+180,y+29,39,30,bar,5.)
	txt(gear,x+199,y+52,24,INK,SPEED,1)
	for i in 22:
		var c=bar if i<19 else CORAL
		slash(x+26+i*9.15,y+9,9.34,8.,c if i<ratio*22. else Color("344453"),2.)
	var hp=car.health/100.
	bg(x+26,y+102,171,5,Color("48515a"))
	bg(x+26,y+102,171*hp,5,MINT if hp>.31 else CORAL)
	symbol("tool",Vector2(x+211,y+103),8.,PAPER)
	var sub=car.spec.name.to_upper()
	if air:sub+="    /    ALT  %d M" % roundi(car.position.y)
	var panel_w=text_width(sub,BLOCK,19)+29.
	panel(x+249-panel_w,y-42,panel_w,36,PANEL)
	txt(sub,x+233,y-17,19,PAPER,BLOCK,2)
	if g.driving.stalled:
		txt("ACELERA",x+99,y-54,23,CORAL,BLOCK,1,-1,4)
	if g.music_time>0.:
		var y1=548.
		panel(1159,y1,237,36,Color("0c1d29e6"),9.)
		symbol("music",Vector2(1181,y1+17),10.,MINT)
		txt(g.sfx.CHANNELS[g.sfx.channel],1205,y1+24,18,PAPER,BLOCK)
		for i in 7:
			var size_bar=5.+sin(anim*9.+float(i))*4.
			bg(1350+i*4.64,y1+18-size_bar,2.7,size_bar*2,MINT)

func _hint():
	if !g.subtitles:return
	var primary=[]
	if g.closest_vehicle and is_instance_valid(g.closest_vehicle) and !g.vehicle:
		var id=g.closest_vehicle
		var label="Subir   ·   "+id.spec.name
		if id.role in ["traffic","patrol"]:label="Tomar   ·   "+id.spec.name
		primary=[["Y" if g.pad else "F",label]]
	elif g.garage_near>=0:primary=[["B" if g.pad else "E","Abrir taller"]]
	elif g.station_near>=0:primary=[["B" if g.pad else "E","Viaje rápido"]]
	elif g.viewpoint>=0 and !g.vehicle and !g.pad:
		primary=[["P","Postal   ·   "+g.Guide.VIEWS[g.viewpoint][0]]]
	elif g.camera.cockpit.visible:return
	elif g.vehicle and g.vehicle.drive_type=="air":
		primary=[["W","Acelerar"],["ESPACIO","Subir"],["CTRL","Bajar"]]
	elif g.vehicle and g.vehicle.code=="boat":primary=[["W A S D","Navegar"],["F","Desembarcar"]]
	elif g.vehicle and (g.music_time>0. or g.sim_time<24.):
		primary=[["W A S D","Conducir"],["ESPACIO","Derrapar"],["F","Bajar"]]
	elif !g.vehicle and g.sim_time<38:
		primary=[["W A S D","Moverte"],["SHIFT","Correr"],["F","Subir"]]
	elif !g.jobs.active and g.banner_time<=0:
		primary=[["TAB","Teléfono"],["M","Mapa"],["J","Encargos"]]
	if primary.is_empty():return
	var width=20.
	for pair in primary:
		width+=maxf(28.,text_width(pair[0],BLOCK,17)+16.)+text_width(pair[1],bold,16)+23.
	var x=720.-width*.5
	round_box(x,701,width,48,Color("06131eec"),8.)
	x+=16.
	for pair in primary:x=cap(x,731,pair[0],pair[1],PAPER)

func feedback():
	if g.msg_time>0. and g.state not in ["title","confirm"]:
		var size_x=minf(842.,text_width(g.msg,bold,18)+64.)
		var x=720.-size_x*.5
		var col=CORAL if g.msg_kind=="danger" else MINT if g.msg_kind=="good" else HONEY
		var y=82. if g.state=="play" else 641. if g.state=="photo" else 41.
		if g.state=="play" and g.banner_time>0.:y=572.
		panel(x,y,size_x,42,Color("061420ef"),7.)
		bg(x,y,4,42,col)
		fit(g.msg,720,y+27,18,size_x-26,col,bold,1)

func hud():
	if g.wetness>.05 and !g.camera.cockpit.visible:
		for i in 112:
			var q=Vector2(fposmod(i*193.97+anim*169.,1440.),fposmod(i*67.43+anim*827.,831.))
			line(q,q+Vector2(3.21,17.),ink(PAPER,.319*g.wetness),1.)
	if g.camera.quake>.27:bg(0,0,W,H,ink(CORAL,g.camera.quake*.12))
	_mission()
	_status()
	_radar()
	_speed()
	_objective()
	_hint()
	if g.aiming or g.camera.mode==2 and !g.vehicle:
		dot(Vector2(720,405),4,INK)
		dot(Vector2(720,405),2.34,PAPER)
	if g.card_time>0 and g.card and g.subtitles and g.banner_time<=0.:
		var x=1000.
		var y=182. if g.traffic.level else 99.
		panel(x,y,396,127,Color("071725eb"),14.)
		bg(x+1,y+1,3,121,MINT)
		dot(Vector2(x+34,y+29),15,MINT)
		txt(g.card[0].substr(0,1).to_upper(),x+34,y+36,19,INK,BLOCK,1)
		txt(g.card[0],x+60,y+35,20,PAPER,bold)
		txt("MENSAJE",x+373,y+34,14,MINT,BLOCK,2)
		paragraph(g.card[1],x+21,y+65,351,17,LIGHT,med,4)
	if g.banner_time>0:
		var y=164.+33.*pow(maxf(0.,(g.banner_time-4.54)/.46),2.)
		slash(421,y-3,603,152,Color("071522f2"),28.)
		slash(414,y-3,32,152,HONEY,28.)
		txt(g.banner[0],721,y+29,19,MINT,display,1)
		fit(g.banner[1].to_upper(),720,y+94,61,534,PAPER,SPEED,1)
		txt(g.banner[2],720,y+127,20,HONEY,bold,1)
	feedback()
