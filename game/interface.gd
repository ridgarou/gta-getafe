extends "res://game/hud.gd"
## Keyboard, mouse and gamepad share the same focus targets as the drawn menu.
const Chart=preload("res://game/chart.gd")
const HELP=[
	["A PIE",[
		["W A S D","Moverte respecto a la cámara"],["RATÓN","Mirar alrededor"],["B / SHIFT","Pasear o trotar / Correr"],["ESPACIO","Saltar"],
		["CTRL","Agacharte"],["F","Subir o tomar un vehículo"],["X","Golpe corto"],["CLIC DER.","Apuntar"],["CLIC IZQ.","Lanzar pintura"],
		["E","Taller, estación o vehículo"],["V","Mirar atrás"]]],
	["AL VOLANTE",[
		["W / S","Acelerar, frenar o retroceder"],["A / D","Girar"],["ESPACIO","Freno de mano y derrape"],["SHIFT","Turbo"],
		["F","Bajar con el vehículo parado"],["H","Claxon o sirena"],["L","Luces"],["R","Cambiar de emisora"],
		["C / RUEDA","Cambiar de cámara y zoom"],["Z / X / I","Intermitentes y emergencia"],["RETROCESO","Volver a la carretera"]]],
	["CIUDAD Y VUELO",[
		["M","Mapa y navegación"],["TAB","Teléfono"],["J","Encargos"],["G","Garaje o taller"],
		["P","Modo foto"],["F5","Guardar partida"],["N / F6","Cambiar la hora o el tiempo"],["ESC","Pausa o volver"],
		["W / S","Acelerar o frenar en vuelo"],["ESPACIO / Q","Ganar altitud"],["CTRL / E","Descender"]]]
]
const SETTING_TITLES=["Calidad gráfica","Pantalla completa","Límite de fotogramas","Tráfico y peatones","Sensibilidad de cámara","Movimiento en choques","Volumen de efectos","Volumen de la radio","Ayudas en pantalla"]
const SETTING_HELP=[
	"El ajuste ligero reduce la distancia de visión y desactiva las sombras. El alto aumenta el detalle lejano y el suavizado.",
	"Alterna entre ventana y pantalla completa. También puedes pulsar F11 durante el juego.",
	"Limita la velocidad de dibujo a 30, 60 o 120 fotogramas por segundo.",
	"Cambia el número de peatones y vehículos que circulan a tu alrededor.",
	"Ajusta la velocidad de giro del ratón y de la palanca derecha.",
	"Desactívalo si prefieres que la cámara se mantenga estable al chocar.",
	"Controla el sonido de motores, tráfico, ciudad, pasos y avisos.",
	"Controla las tres emisoras originales y la música del menú.",
	"Muestra mensajes y recordatorios de controles mientras juegas."
]
var selection_id:=""
var selected_data=null
var directory=preload("res://game/map_search.gd").new()
var searching:=false
var search_query:=""
var search_rows:=[]
var map_area:=0
var map_filter:=Chart.ZONES
var postcards:ImageTexture
var browse_postcards:=false
var paint_preview:=0
var dealer_list=[]
var showing_resume:=false
var cur_list_count:=0
var current_detail=null
var cursor_flash:=0.
var charm:=0.
var start_over:=false

func setup(game):
	initialize(game)
	chart=Chart.new()
	add_child(chart)
	chart.setup(game)
	chart.hide()
	dealer_list=g.fleet.types.keys()

func change(mode:String):
	searching=false
	since=0.
	scroll=0
	selected=0
	hover=-1
	mouse_nav=false
	page=0
	old_mode=mode
	tab=0
	items.clear()
	if mode in ["play","map"]:
		chart.use(mode=="map")
	else:chart.hide()
	if mode=="map":
		map_filter=Chart.ZONES
		browse_postcards=false
		map_area=g.nav.data.areas.find(g.zone)
		scroll=clampi(map_area-3,0,g.nav.data.areas.size()-9)
		selected=map_area-scroll
	if mode=="shop":paint_preview=g.vehicle.paint if g.vehicle else 0
	if mode=="confirm":selected=1
	queue_redraw()

func redraw(_game,dt):
	anim+=dt
	since+=dt
	if chart.visible:chart.update_view()
	queue_redraw()

func _draw():
	if !g or !g.booted:return
	items.clear()
	cur_list_count=0
	if g.state=="play":
		hud()
		return
	if g.street_view.active:
		_street_panorama()
		feedback()
		return
	if g.state=="photo":
		# Suppress feedback as well as the controls in the frame sent to disk.
		if !g.can_capture:return
		if g.photo_hud:
			var scene_name="MODO FOTO"
			if g.camera.lens:
				scene_name="POSTAL   /   "+g.Guide.VIEWS[g.camera.portrait][0].to_upper() if g.camera.portrait>=0 else "VISTA LIBRE"
			panel(44,37,text_width(scene_name,BLOCK,23)+78,44,Color("07141edc"))
			symbol("photo",Vector2(70,59),13.,HONEY)
			txt(scene_name,94,67,23,PAPER,BLOCK)
			round_box(235,733,970,49,Color("07141ee6"))
			var x=cap(257,764,"RS" if g.pad else "RATÓN","Mirar" if g.camera.lens else "Orbitar")
			x=cap(x,764,"LT / RT" if g.pad else "RUEDA","Zoom")
			x=cap(x,764,"↓" if g.pad else "C","Con Álex" if g.camera.lens and !g.vehicle else "Exterior" if g.camera.lens else "Postal" if g.camera.portrait>=0 else "Vista libre")
			x=cap(x,764,"A" if g.pad else "ESPACIO","Guardar foto")
			x=cap(x,764,"←" if g.pad else "H","Ocultar controles")
			cap(x,764,"B" if g.pad else "ESC","Volver")
		feedback()
		return
	draw_texture_rect(cover if g.state=="title" else muted if g.state in ["pause","phone"] else shade,Rect2(0,0,W,H),false)
	draw_texture_rect(bottom,Rect2(0,0,W,H),false)
	match g.state:
		"title":_title()
		"pause":_pause()
		"phone":_phone()
		"settings":_settings()
		"help":_help()
		"credits":_credits()
		"map":_map()
		"jobs":_jobs()
		"travel":_travel()
		"dealer":_dealer()
		"shop":_shop()
		"wardrobe":_wardrobe()
		"confirm":_confirm()
	if items.size()>0:selected=clampi(selected,0,items.size()-1)
	if g.state not in ["title","pause","phone","confirm"]:
		if g.state=="map":
			var x=cap(53,778,"CLIC","Marcar ruta")
			x=cap(x,778,"RUEDA","Zoom")
			x=cap(x,778,"F","Viajar")
			x=cap(x,778,"SUPR","Borrar GPS")
			cap(x,778,"ESC","Volver")
		else:
			var x=cap(53,778,"↑ ↓","Elegir")
			if g.state=="settings":x=cap(x,778,"← →","Ajustar")
			if g.state in ["jobs","travel","dealer"]:x=cap(x,778,"RUEDA","Desplazar")
			x=cap(x,778,"INTRO","Aceptar")
			cap(x,778,"ESC","Volver")
	feedback()

func _title():
	var x=77.
	var y=86.
	var drift=sin(anim*1.6)*2.1
	slash(x+3,y-31,39,23,MINT,5)
	txt("M-45",x+22,y-14,15,INK,BLOCK,1)
	txt("MADRID   /   SUR",x+58,y-13,17,PAPER,display)
	bg(x+249,y-21,78,2,ink(PAPER,.47))
	var logo="GETAFE"
	var width=text_width(logo,SPEED,166)
	txt(logo,x-2,y+149,166,Color("081823"),SPEED)
	txt(logo,x-6,y+143,166,Color("0f9f92"),SPEED)
	txt(logo,x-9,y+137,166,PAPER,SPEED)
	slash(x-1,y+157,width-9,58,HONEY,12)
	txt("KILÓMETRO",x+23,y+201,47,INK,display)
	slash(x+width-115,y+157,105,58,CORAL,12)
	txt("13",x+width-66,y+204,61,PAPER,SPEED,1)
	var can_continue=!g.saved.is_empty()
	var rows=[["Jugar","start","play"],["Controles","help","gamepad"],["Ajustes","settings","gear"],["Salir","quit","exit"]]
	if can_continue:
		rows[0]=["Continuar","resume","play"]
		rows.insert(1,["Nueva partida","confirm","flag"])
		var data=g.saved
		fit(str(data.get("area","Getafe"))+"   /   "+euros(int(data.cash))+"   /   Capítulo "+str(mini(11,int(data.story)+1)),x+2,341,17,422,LIGHT,med)
	var top=368. if can_continue else 360.
	for i in rows.size():
		var pair=rows[i]
		var y1=top+60*i
		var sel=hit(Rect2(x-4,y1,353,54),pair[1])==selected
		if sel:
			slash(x-6,y1,357,54,HONEY,11.)
			slash(x+355,y1,18.,54,HONEY,11.)
			slash(x+372,y1,15.,54,HONEY,11.)
			arrow(Vector2(x+314+drift,y1+27),11.,0.,INK,2.9)
		else:slash(x-4,y1,350,54,Color("0918259f"),11.)
		symbol(pair[2],Vector2(x+27,y1+27),12.,INK if sel else LIGHT)
		txt(pair[0].to_upper(),x+55,y1+37,28,INK if sel else PAPER,BLOCK)
	var hot=hit(Rect2(x,687,155,33),"credits")==selected
	txt("CRÉDITOS",x+1,710,17,HONEY if hot else LIGHT,display)
	var y2=766.
	if g.pad:
		var end=cap(x,y2,"A","Aceptar")
		cap(end,y2,"B","Volver")
	else:
		var end=cap(x,y2,"INTRO","Aceptar")
		cap(end,y2,"↑ ↓","Elegir")
	txt("K13   /   V. "+ProjectSettings.get_setting("application/config/version"),1373,765,15,ink(PAPER,.85),display,2)
	bg(1331,741,43,3,HONEY)

func _pause():
	var x=71.
	txt("EN PAUSA",x,144,84,PAPER,SPEED)
	txt(g.zone[1].to_upper()+"     /     "+game_clock(),x+5,181,21,MINT,display)
	var options=[["Continuar","play","play"],["Mapa","map","map"],["Guardar partida","save","save"],["Controles","help","help"],
		["Ajustes","settings","gear"],["Menú principal","title","exit"],["Salir del juego","quit","exit"]]
	for i in options.size():
		var q=options[i]
		button(x,236+63*i,369,54,q[0],q[1],null,q[2])
	_profile(946,448)
	cap(x,761,"ESC","Seguir jugando")

func _profile(x:float,y:float):
	panel(x,y,431,257,PANEL,16)
	slash(x+21,y+21,69,32,HONEY,6)
	txt("K 13",x+56,y+46,27,INK,SPEED,1)
	txt("ÁLEX",x+104,y+47,28,PAPER,BLOCK)
	txt(euros(g.cash),x+403,y+47,25,MINT,BLOCK,2)
	var items0=[["Historia",g.jobs.story,g.jobs.CHAPTERS.size()],["Zonas",g.visited.size(),g.nav.data.areas.size()],["Casetes",g.jobs.collected.size(),g.jobs.badges.size()]]
	for i in items0.size():
		var item=items0[i]
		var fy=y+92+i*42.
		txt(item[0],x+26,fy,17,PAPER,bold)
		bg(x+137,fy-11,179,6,LINE)
		bg(x+137,fy-11,179.*item[1]/item[2],6,MINT)
		txt("%02d / %02d"%[item[1],item[2]],x+403,fy,18,PAPER,BLOCK,2)
	bg(x+24,y+198,383,1,LINE)
	txt("DISTANCIA   "+fmt_dist(g.distance_total),x+27,y+229,16,LIGHT,BLOCK)
	txt("TIEMPO   %02d h  %02d min"%[int(g.total_time/3600),int(fmod(g.total_time/60.,60.))],x+404,y+229,16,LIGHT,BLOCK,2)

func _phone():
	var x=74.
	var y=46.
	round_box(x,y,432,710,Color("050a12f8"),28.)
	round_box(x+7,y+7,418,696,Color("112637"),22.)
	bg(x+27,y+85,379,1.3,LINE)
	slash(x+26,y+28,62,33,HONEY,8.)
	txt("13",x+56,y+55,32,INK,SPEED,1)
	txt("ÁLEX",x+101,y+55,26,PAPER,BLOCK)
	txt(game_clock(),x+399,y+54,22,MINT,BLOCK,2)
	var rows=[["Historia y encargos","jobs","flag"],["Mapa y GPS","map","map"],["Viaje rápido","travel","travel"],
		["Mi garaje","dealer","car"],["Vestuario","wardrobe","wardrobe"],["Modo foto","photo","photo"],
		["Cambiar hora","hour","time"],["Clima","weather","gear"],["Radio","station","radio"]]
	for i in rows.size():
		var row=rows[i]
		var note=""
		if i==6:note="+ 4 h"
		if i==7:note=g.WEATHER[g.weather]
		if i==8:note=g.sfx.CHANNELS[g.sfx.channel]
		button(x+25,y+104+i*56,382,50,row[0],row[1],null,row[2],note)
	fit(g.zone[1],x+28,y+649,18,238,LIGHT,bold)
	txt(euros(g.cash),x+397,y+649,22,HONEY,BLOCK,2)
	round_box(x+149,y+676,134,5,LIGHT)
	cap(x+460,736,"TAB","Cerrar")
	if g.jobs.active:
		var j=g.jobs
		panel(913,84,451,204,Color("071522f2"),18)
		txt("EN CURSO",943,122,17,MINT,display)
		fit(j.job[0].to_upper(),942,177,49,397,PAPER,SPEED)
		paragraph(j.description(),944,217,374,19,LIGHT,med)

func _settings():
	header("AJUSTES","Preferencias locales   /   Se guardan al volver")
	var yes_no=["No","Sí"]
	var labels=[["Ligera","Media","Alta"][g.detail],yes_no[int(g.fullscreen)],str([30,60,120][g.limit_fps])+" FPS",
		["Bajo","Normal","Denso"][g.density],"%d %%"%roundi(g.camera.sensitivity*100.),yes_no[int(g.shake)],
		"%d %%"%roundi(g.sfx.volume*100.),"%d %%"%roundi(g.sfx.music*100.),yes_no[int(g.subtitles)]]
	for i in SETTING_TITLES.size():
		button(55,151+61*i,675,53,SETTING_TITLES[i],"setting",i,"","‹    "+labels[i]+"    ›")
	panel(767,151,616,333,PANEL)
	var k=clampi(selected,0,SETTING_TITLES.size()-1)
	txt("OPCIÓN  %02d"%[k+1],801,203,19,MINT,display)
	fit(SETTING_TITLES[k].to_upper(),798,273,54,547,PAPER,SPEED)
	paragraph(SETTING_HELP[k],801,332,524,22,LIGHT,med,9)
	button(769,510,295,54,"Restablecer","defaults",null,"gear")
	button(1087,510,296,54,"Volver","back",null,"exit")

func _help():
	header("CONTROLES","Teclado y ratón   /   Mando compatible con Xbox")
	for i in 3:
		var col=HELP[i]
		var x=54.+450*i
		panel(x,153,430,489,PANEL)
		txt(col[0],x+23,197,28,HONEY,BLOCK)
		bg(x+24,211,382,1,LINE)
		for j in col[1].size():
			var item=col[1][j]
			var y=247.+j*36.
			round_box(x+19,y-22,97,28,PANEL2,4.)
			txt(item[0],x+67,y-2,15,MINT,BLOCK,1)
			fit(item[1],x+128,y-1,16,289,PAPER,med)
	panel(54,655,1330,78,PANEL)
	txt("MANDO",77,701,22,MINT,BLOCK)
	txt("Palancas para moverte y mirar   ·   Y subir o bajar   ·   RT / LT acelerar y frenar   ·   A saltar o derrapar   ·   LB correr o turbo",183,685,17,PAPER,med)
	txt("Cruceta arriba para el teléfono   ·   Vista abre el mapa   ·   Menú pausa la partida   ·   En vuelo, A sube y B baja",182,712,17,LIGHT,med)
	button(1174,746,211,44,"Volver","back",null,"exit")

func _credits():
	header("CRÉDITOS","Getafe · Kilómetro 13    /    Edición "+ProjectSettings.get_setting("application/config/version"))
	panel(54,154,1332,536,PANEL)
	txt("KILÓMETRO 13",88,245,80,PAPER,SPEED)
	paragraph("Mundo abierto ambientado en Getafe. Los personajes, la historia, los vehículos y el aeroclub son ficticios.",91,289,782,22,LIGHT,med,7)
	txt("CARTOGRAFÍA",92,383,21,MINT,display)
	paragraph("© OpenStreetMap contributors  ·  ODbL 1.0\nopenstreetmap.org/copyright\nVolúmenes adaptados de la Dirección General del Catastro, 2026.\nObra derivada de MDT05 y PNOA, consulta 2026 · CC BY 4.0 ign.es y scne.es.",92,410,806,17,PAPER)
	txt("IMAGEN, SONIDO Y TECNOLOGÍA",92,542,21,MINT,display)
	paragraph("Modelos propios y música original de Radio 13. Materiales CC0 de Poly Haven. Godot Engine 4.7.2 bajo licencia MIT. Barlow Condensed y Outfit bajo licencia SIL OFL. Créditos y licencias en la carpeta del juego.",92,578,796,18,LIGHT)
	slash(943,246,326,258,HONEY,43)
	txt("13",1105,464,248,INK,SPEED,1)
	txt("GETAFE   /   MADRID",1102,553,22,PAPER,display,1)
	button(1169,701,213,50,"Volver","back",null,"exit")

func _confirm():
	panel(366,237,712,332,PANEL)
	bg(366,237,712,5,HONEY)
	txt("NUEVA PARTIDA",410,323,57,PAPER,SPEED)
	paragraph("La partida actual se sustituirá al guardar el nuevo recorrido. Se conservarán tus ajustes.",414,379,611,22,LIGHT)
	button(413,465,286,57,"Empezar","new",null,"play")
	button(723,465,299,57,"Cancelar","back",null,"exit")

func _list_top(title:String,amount:int,amount_viewed:int):
	bg(54,149,531,2,LINE)
	txt(title,57,180,18,MINT,display)
	txt("%02d  /  %02d"%[mini(scroll+selected+1,amount),amount],585,180,18,LIGHT,BLOCK,2)
	cur_list_count=amount
	if amount>amount_viewed:
		bg(596,198,3,511,LINE)
		bg(596,198+511.*scroll/amount,3,511.*amount_viewed/amount,MINT)

func _jobs():
	header("ENCARGOS","Historia de Radio 13 y actividades repetibles")
	var j=g.jobs
	# Keep saved job IDs stable but make the walking route easy to find.
	var order=range(-1,j.EXTRAS.size())
	order.erase(j.WALK)
	order.insert(1,j.WALK)
	order.erase(j.PERALES)
	order.insert(2,j.PERALES)
	var n=order.size()
	_list_top("AGENDA",n,9)
	var finished=j.story>=j.CHAPTERS.size()
	var k=mini(j.story,j.CHAPTERS.size()-1)
	for i in mini(9,n-scroll):
		var id=order[i+scroll]
		var record=j.CHAPTERS[k] if id<0 else j.EXTRAS[id]
		var current=j.active and j.index==id
		var done=finished if id<0 else j.rewards.has(id)
		var title="Historia" if id<0 else record[0]
		var note="EN CURSO" if current else "COMPLETADO" if done else euros(record[3])
		button(55,197+58*i,529,52,title,"job",id,"story" if id<0 else "flag",note,current)
	var id=order[clampi(scroll+selected,0,n-1)]
	var record=j.CHAPTERS[k] if id<0 else j.EXTRAS[id]
	var chapter=id==-1
	var current=j.active and j.index==id
	panel(623,150,760,565,PANEL)
	var x=661.
	txt("HISTORIA    /    CAPÍTULO   %02d  DE  %02d"%[k+1,j.CHAPTERS.size()] if chapter else "ENCARGO    /    "+record[1].to_upper(),x,203,19,MINT,display)
	fit(record[0].to_upper(),x-3,287,68,682,PAPER,SPEED)
	var y=paragraph(record[2],x,346,657,23,LIGHT,med,10)
	bg(x,452,684,1.3,LINE)
	txt("RECOMPENSA",x,489,16,FADE,display)
	txt(euros(record[3]),x,535,38,HONEY,BLOCK)
	txt("ETAPAS",x+263,489,16,FADE,display)
	txt(str(record[5].size()),x+263,535,38,PAPER,BLOCK)
	txt("TIEMPO",x+461,489,16,FADE,display)
	txt("Libre" if record[4]==0 else "%d s"%record[4],x+461,535,38,PAPER,BLOCK)
	if j.records.has(record[0]):txt("Mejor marca   %.1f s"%j.records[record[0]],x,577,18,MINT,bold)
	if chapter and finished:
		txt("Historia completada. Explora la ciudad o elige otro encargo.",x,628,20,MINT,bold)
	else:
		var action="Dejar encargo y explorar" if current else "Cambiar de encargo" if j.active else "Aceptar el encargo"
		txt(action+"     /     INTRO",x,638,22,HONEY,BLOCK)
		fit(j.description() if current else record[5][0][3],x,676,19,670,PAPER)
	button(1186,742,198,48,"Volver","back",null,"exit")

func _travel():
	header("VIAJE RÁPIDO","Elige una zona para llegar a pie. El vehículo quedará donde lo aparcaste.")
	var n=g.nav.data.areas.size()
	_list_top("DESTINOS",n,9)
	for i in mini(9,n-scroll):
		var record=g.nav.data.areas[i+scroll]
		button(55,197+58*i,529,52,record[1],"district",i+scroll,"pin",fmt_dist(g.focus2().distance_to(Vector2(record[2],record[3]))))
	var area=g.nav.data.areas[mini(selected+scroll,n-1)]
	panel(622,150,761,565,PANEL)
	var x=659
	txt("ZONA    /    %02d"%(mini(selected+scroll+1,n)),x,204,21,MINT,display)
	fit(area[1].to_upper(),x,278,67,683,PAPER,SPEED)
	txt("VISITADO" if g.visited.has(area[0]) else "POR DESCUBRIR",x,331,21,HONEY,display)
	var target=Vector2(area[2],area[3])
	var chart_origin=Vector2(673,349)
	var factor=.0392
	var half=Vector2(g.nav.bounds.size.x*.5,g.nav.bounds.size.y)*Vector2(factor,.036)
	for j in 2:
		draw_texture_rect(Chart.PAGES[j],Rect2(chart_origin+Vector2(half.x*j,0),half),false)
	var here=chart_origin+(g.focus2()-g.nav.bounds.position)*Vector2(factor,.036)
	var there=chart_origin+(target-g.nav.bounds.position)*Vector2(factor,.036)
	line(here,there,ink(HONEY,.66),2.)
	dot(here,8,INK)
	dot(here,5,MINT)
	dot(there,11,INK)
	dot(there,7,HONEY)
	txt("Viajar sin coste   /   INTRO",x,685,22,HONEY,BLOCK)
	button(1185,742,198,48,"Volver","back",null,"exit")

func _dealer():
	header("MI GARAJE","Compra o recibe un vehículo en la carretera más cercana")
	var n=dealer_list.size()
	_list_top("CATÁLOGO",n,9)
	for i in mini(9,n-scroll):
		var id=dealer_list[scroll+i]
		var spec=g.fleet.types[id]
		var tag="GPS" if spec.price<=0. else "EN PROPIEDAD" if g.owned.has(id) else euros(int(spec.price))
		button(55,197+58*i,529,52,spec.name,"deliver",id,"air" if spec.category=="Aire" else "car",tag)
	var id=dealer_list[mini(scroll+selected,n-1)]
	var s=g.fleet.types[id]
	var x=659.
	panel(622,150,761,565,PANEL)
	txt(s.category.to_upper()+"    /    "+("MEJORADO" if g.tuned.has(id) else "DE SERIE"),x,204,19,MINT,display)
	fit(s.name.to_upper(),x,277,65,688,PAPER,SPEED)
	var stats=[["Velocidad",s.max,94],["Aceleración",s.accel,17],["Frenada",s.brake,26],["Giro",s.turn,3]]
	for i in 4:
		var bar=stats[i]
		var y=334.+51*i
		txt(bar[0],x,y,19,PAPER,bold)
		for j in 17:
			slash(x+205+j*27,y-15,26.,16.,MINT if j<17*bar[1]/bar[2] else Color("20394a"),5.)
	bg(x,521,677,1,LINE)
	var offroad=s.price<=0.
	txt("INCLUIDO" if offroad else "EN PROPIEDAD" if g.owned.has(id) else euros(int(s.price)),x,578,36,HONEY,BLOCK)
	var desc="Marca en el GPS el lugar donde puedes recogerlo." if offroad else "Entrega gratuita. Aparecerás al volante en la calle más cercana." if g.owned.has(id) else "Confirma la compra con INTRO o seleccionando el vehículo. Incluye la entrega y se añade a tu garaje."
	paragraph(desc,x,622,658,18,LIGHT)
	txt("Marcar ubicación" if offroad else "Pedir vehículo" if g.owned.has(id) else "Comprar y conducir",x,688,22,PAPER,BLOCK)
	button(1184,742,198,48,"Volver","back",null,"exit")

func _shop():
	header("TALLER K13","Pintura, reparaciones y mejoras de motor")
	var v=g.vehicle
	if v==null:
		panel(55,151,729,237,PANEL)
		txt("TRAE UN VEHÍCULO",86,228,48,PAPER,SPEED)
		paragraph("Conduce hasta el taller para reparar, personalizar o mejorar tu vehículo.",87,279,571,22,LIGHT)
		button(56,421,346,55,"Mi garaje","dealer",null,"car")
		button(416,421,311,55,"Volver","play",null,"exit")
		return
	button(55,153,548,62,"Reparar","fix",null,"tool","80 €")
	button(55,221,548,62,"Mejorar motor","tune",null,"gear","INSTALADO" if v.tuned else "650 €")
	txt("PINTURA   /   65 €",60,334,17,MINT,display)
	for i in g.fleet.PALETTE.size():
		var x=56+(i%4)*140
		var y=363+floori(i/4.)*102
		var n=hit(Rect2(x,y,128,92),"paint",i)
		var bg_color=HONEY if n==selected else PANEL
		panel(x,y,128,92,bg_color)
		bg(x+6,y+6,116,53,Color(g.fleet.PALETTE[i]))
		txt(g.fleet.NAMES[i],x+64,y+81,16,INK if n==selected else PAPER,bold,1)
		if v.paint==i:
			dot(Vector2(x+99,y+29),11,INK)
			symbol("check",Vector2(x+99,y+29),7,MINT)
	panel(645,152,737,402,PANEL)
	fit(v.spec.name.to_upper(),686,241,61,678,PAPER,SPEED)
	txt("ESTADO   /   %d %%"%roundi(v.health),686,317,22,LIGHT,display)
	bg(686,347,632,13,LINE)
	bg(686,347,632*v.health/100.,13,MINT)
	paragraph("La mejora de motor añade aceleración y velocidad punta al modelo. El color queda guardado para tus próximas entregas.",686,428,624,21,PAPER)
	button(645,590,381,54,"Volver a la calle","play",null,"play")

func _wardrobe():
	header("VESTUARIO","Elige una chaqueta para Álex")
	var colors=[Color("ffa629"),Color("19877e"),Color("bf374f"),Color("272936")]
	for i in 4:
		var x=54+i*337
		var n=hit(Rect2(x,157,316,465),"outfit",i)
		var focused=selected==n
		panel(x,157,316,465,PANEL)
		bg(x,157,316,6,HONEY if focused else LINE)
		dot(Vector2(x+158,321),112.,Color("193445"))
		symbol("wardrobe",Vector2(x+158,318),96,colors[i])
		panel(x+126,295,65,48,INK,4)
		txt("13",x+158,334,45,PAPER,SPEED,1)
		txt(g.OUTFITS[i].to_upper(),x+158,496,32,HONEY if focused else PAPER,BLOCK,1)
		txt("EQUIPADO" if g.hero.costume==i else "PONER" if g.outfits.has(i) else "140 €",x+158,553,21,MINT,BLOCK,1)
	button(1082,659,301,52,"Volver","play",null,"exit")

func list_capacity()->int:
	return 5 if g.state=="map" and map_filter==Chart.PLACES else 9

func _show_view(index:int):
	browse_postcards=true
	chart.preview=clampi(index,0,g.Guide.VIEWS.size()-1)
	var point=g.Guide.VIEWS[chart.preview][1]
	if !Rect2(Vector2(84,74),chart.size-Vector2(168,148)).has_point(chart.project(point)):
		chart.center=point
	chart.limit()

func _postcard():
	if !postcards and !g.headless and FileAccess.file_exists(g.Guide.SHEET):
		var im=Image.new()
		if im.load_jpg_from_buffer(FileAccess.get_file_as_bytes(g.Guide.SHEET))==OK:
			im.generate_mipmaps()
			postcards=ImageTexture.create_from_image(im)
	var index=clampi(chart.preview,0,g.Guide.VIEWS.size()-1)
	var card=Rect2(68,425,307,172.6875)
	draw_rect(card,INK)
	if postcards:draw_texture_rect_region(postcards,card,g.Guide.thumbnail(index))
	panel(76,434,88,26,Color("061525e8"),5.)
	symbol("photo",Vector2(91,447),8.,MINT)
	txt("%02d / %02d"%[index+1,g.Guide.VIEWS.size()],108,452,15,PAPER,BLOCK)

func _search_text(value:String):
	search_query=value.left(48)
	search_rows=directory.find_places(search_query)
	scroll=0
	selected=0
	mouse_nav=false
	items.clear()
	chart.preview=-1
	queue_redraw()

func _begin_search():
	directory.build(g)
	searching=true
	map_filter=Chart.ZONES
	chart.show_layers=Chart.ZONES
	browse_postcards=false
	_search_text("")

func _end_search():
	searching=false
	selected=0
	scroll=0
	items.clear()
	queue_redraw()

func _pick_result(row):
	_end_search()
	browse_postcards=false
	chart.preview=-1
	chart.selected_point=row[1]
	chart.selected_name=row[0]
	chart.selected_area=g.nav.area(row[1])[0]
	chart.center=row[1]
	chart.zoom=13. if row[3]==0 else 21.
	chart.update_view()
	g.waypoint_to(row[1],row[0])

func search_key(event)->bool:
	if !searching or !(event is InputEventKey) or !event.pressed:return false
	match event.keycode:
		KEY_ESCAPE:_end_search()
		KEY_ENTER,KEY_KP_ENTER:
			var id=scroll+selected
			if id>=0 and id<search_rows.size():_pick_result(search_rows[id])
		KEY_DOWN,KEY_UP:
			var index=clampi(scroll+selected+(1 if event.keycode==KEY_DOWN else -1),0,maxi(search_rows.size()-1,0))
			scroll=clampi(scroll,maxi(index-8,0),index)
			selected=index-scroll
			mouse_nav=false
		KEY_BACKSPACE:_search_text(search_query.left(maxi(search_query.length()-1,0)))
		KEY_DELETE:_search_text("")
		_:
			if event.unicode>=32 and event.unicode!=127 and !event.ctrl_pressed and !event.meta_pressed:
				_search_text(search_query+String.chr(event.unicode))
	get_viewport().set_input_as_handled()
	return true


func _map():
	var guide=map_filter==Chart.PLACES
	header("MAPA","Escribe un nombre. Usa ↑ ↓ para elegir, Intro para marcar la ruta y Esc para cancelar." if searching else "Intro marca la ruta, F viaja y P abre la cámara al llegar." if guide else "Arrastra para mover el plano. Inicio te centra y Fin muestra todo el municipio.")
	draw_rect(Chart.FULL.grow(3.),Color("7896a0a9"),false,1.5)
	panel(53,144,337,593,PANEL)
	txt("RESULTADOS" if searching else Chart.LAYERS[map_filter].to_upper(),74,182,21,MINT,display)
	var map_rows=_map_rows()
	var n=map_rows.size()
	var visible_count=list_capacity()
	cur_list_count=n
	scroll=clampi(scroll,0,maxi(0,n-visible_count))
	txt("%02d / %02d"%[mini(n,scroll+mini(visible_count,selected+1)),n],363,182,20,LIGHT,BLOCK,2)
	for i in mini(n-scroll,visible_count):
		var row=map_rows[i+scroll]
		button(63,198+44*i,313,39,row[0],"map_point",row,"","",row[1].distance_to(chart.selected_point)<.51)
	if n>visible_count:
		var track=44.*visible_count-5.
		bg(381,198,3,track,LINE)
		bg(381,198+track*scroll/n,3,track*visible_count/n,MINT)
	elif n==0:txt("Sin resultados" if searching else "Colección completa",74,236,19,HONEY,bold)
	if guide:_postcard()
	bg(74,608,291,1,LINE)
	var label=g.Guide.VIEWS[chart.preview][0] if guide and browse_postcards and chart.preview>=0 else chart.selected_name
	fit(label,74,639,20,284,PAPER,bold)
	txt("BUSCAR EN GETAFE" if searching else "CAPA    /    %d DE %d"%[map_filter+1,Chart.LAYERS.size()],75,663,14,FADE,display)
	button(67,678,141,42,"Capa","filter")
	button(222,678,151,42,"Viajar","go",null,"travel")
	button(1174,746,211,44,"Volver","back",null,"exit")
	var hint=(search_query+"▏") if searching else "Buscar calle, barrio o lugar"
	button(294,40,468,45,hint,"search" if !searching else "cancel_search",null,"pin","B" if !searching else "ESC",searching)
	if !searching:button(787,40,218,45,"Vista 3D","panorama",null,"photo","X" if g.pad else "V")
	var upcoming=Chart.LAYERS[(map_filter+1)%Chart.LAYERS.size()]
	cap(687,777,"O","Callejero" if chart.aerial else "Vista aérea",PAPER)
	cap(894,777,"RB" if g.pad else "TAB","Ver "+upcoming.to_lower(),MINT)

func _map_rows():
	if searching:return search_rows
	var rows=[]
	if map_filter==Chart.ZONES:
		for area in g.nav.data.areas:rows.append([area[1],Vector2(area[2],area[3])])
	if map_filter==Chart.PLACES:
		for view in g.Guide.VIEWS:rows.append([view[0],view[1]])
	if map_filter in [Chart.SHOPS,Chart.TRANSIT]:
		for v in g.nav.data.points:
			if map_filter==Chart.SHOPS and v[0]!="garage":continue
			if map_filter==Chart.TRANSIT and v[0] not in ["metro","dock","air","jump"]:continue
			var loc=Vector2(v[1],v[2])
			rows.append([g.nav.area(loc)[1] if map_filter==Chart.SHOPS else v[3]+" · "+g.nav.area(loc)[1],loc])
	if map_filter==Chart.TAPES:
		for entry in g.jobs.badges:
			if !g.jobs.collected.has(entry[2]):rows.append([entry[1],entry[0]])
	return rows

func _setting(i:int,d:int):
	match i:
		0:g.detail=posmod(g.detail+d,3)
		1:g.fullscreen=!g.fullscreen
		2:g.limit_fps=posmod(g.limit_fps+d,3)
		3:g.density=posmod(g.density+d,3)
		4:g.camera.sensitivity=clampf(snappedf(g.camera.sensitivity+.1*d,.1),.3,2.)
		5:g.shake=!g.shake
		6:g.sfx.volume=clampf(snappedf(g.sfx.volume+.1*d,.1),0.,1.)
		7:g.sfx.music=clampf(snappedf(g.sfx.music+.1*d,.1),0.,1.)
		8:g.subtitles=!g.subtitles
	g.apply_options()

func _activate(id:int,d:=1):
	if id<0 or id>=items.size():return
	var entry=items[id]
	var action=entry[1]
	var value=entry[2]
	g.sfx.play("click",.55)
	match action:
		"start","new":g.start_game(false)
		"resume":g.start_game(true)
		"title":g.return_title()
		"back":g.back()
		"quit":g.quit_game()
		"save":
			g.set_state("play")
			g.save_game()
		"setting":_setting(value,d)
		"defaults":
			g.detail=1
			g.fullscreen=false
			g.limit_fps=1
			g.density=1
			g.camera.sensitivity=1.
			g.shake=true
			g.subtitles=true
			g.sfx.volume=.78
			g.sfx.music=.48
			g.apply_options()
			g.notify_user("Ajustes restablecidos","good")
		"hour":
			g.hour=fposmod(g.hour+4,24.)
			g.city.update_sun(g.hour,g.sim_time,g.wetness)
		"weather":g.weather=(g.weather+1)%3
		"station":g.next_radio()
		"job":
			if g.jobs.active and g.jobs.index==value:
				g.jobs.cancel(g)
				g.notify_user("Encargo aplazado")
			else:g.jobs.start(value,g)
			g.set_state("play")
			g.update_route()
		"deliver":g.deliver(value)
		"district":
			var z=g.nav.data.areas[value]
			g.travel(Vector2(z[2],z[3]),z[1])
		"paint","outfit":g.customize(action,int(value))
		"tune","fix":g.customize(action)
		"filter":_filter(d)
		"search":_begin_search()
		"cancel_search":_end_search()
		"map_point":
			if searching:
				_pick_result(value)
				return
			if map_filter==Chart.PLACES:_show_view(scroll+id)
			chart.selected_point=value[1]
			chart.selected_name=value[0]
			chart.selected_area=g.nav.area(value[1])[0]
			if chart.zoom>1.12:chart.center=value[1]
			g.waypoint_to(value[1],value[0])
		"panorama":_panorama()
		"go":_map_travel()
		_:g.set_state(action)

func _move(delta:int):
	if items.is_empty():return
	mouse_nav=false
	var seen=mini(list_capacity(),cur_list_count)
	var target=selected+delta
	if selected<seen and target>=seen and scroll+seen<cur_list_count:
		scroll+=1
		selected=seen-1
	elif selected==0 and target<0 and scroll>0:
		scroll-=1
		selected=0
	else:selected=posmod(target,items.size())
	if g.state=="map" and map_filter==Chart.PLACES and selected<seen:_show_view(scroll+selected)
	g.sfx.play("click",.24,1.27)

func _clear_gps():
	browse_postcards=false
	g.waypoint=Vector2.INF
	g.destination_name=""
	chart.selected_point=g.focus2()
	chart.selected_name=g.zone[1]
	chart.selected_area=g.zone[0]
	g.update_route()
	g.notify_user("GPS restablecido")

func _filter(d:=1):
	searching=false
	map_filter=posmod(map_filter+d,Chart.LAYERS.size())
	chart.show_layers=map_filter
	scroll=0
	selected=0
	mouse_nav=false
	browse_postcards=false
	chart.preview=-1
	if map_filter==Chart.PLACES:_show_view(0)
	items.clear()
	queue_redraw()

func _panorama():
	if searching or g.state!="map":return
	if map_filter==Chart.PLACES and browse_postcards and chart.preview>=0:
		var row=g.Guide.VIEWS[chart.preview]
		g.street_view.start(g,row[1],row[0])
	else:g.street_view.start(g,chart.selected_point,chart.selected_name)

func _street_panorama():
	var view=g.street_view
	var width=clampf(text_width(view.title,bold,27)+58.,384.,689.)
	panel(46,38,width,96,PANEL)
	bg(46,38,5,96,MINT)
	symbol("photo",Vector2(79,67),11.,MINT)
	fit("VISTA 3D   /   "+view.district.to_upper(),102,74,19,width-75,MINT,BLOCK)
	fit(view.title,72,112,27,width-47,PAPER,bold)
	if !view.tour.points.is_empty():
		panel(46,137,width,42,PANEL)
		var caption=view.tour.label() if view.tour.cursor>=0 else ("↑ ↓" if g.pad else "W / S")+"    "+view.tour.label()
		fit(caption,72,165,18,width-43,HONEY,BLOCK)
		if view.tour.cursor>=0:bg(46,176,width*(view.tour.cursor+1)/view.tour.points.size(),3,MINT)
	var centre=Vector2(1334,98)
	dot(centre,58.,PANEL)
	draw_arc(centre,39.,0.,TAU,64,ink(LIGHT,.51),1.6,true)
	for j in 4:
		var pt=centre+Vector2.UP.rotated(j*PI*.5)*44.
		var label=["N","E","S","O"][j]
		dot(pt,11.,INK)
		txt(label,pt.x,pt.y+5.,15,HONEY if j==0 else LIGHT,BLOCK,1)
	var angle=-view.yaw
	var fan=PackedVector2Array([centre])
	for j in 19:fan.append(centre+Vector2.UP.rotated(angle+deg_to_rad(view.fov)*(j/18.-.5))*38.)
	draw_colored_polygon(fan,ink(MINT,.36))
	triangle(centre,15.,angle,PAPER)
	triangle(centre,10.,angle,MINT)
	round_box(142,729,1156,55,PANEL,8.)
	var x=cap(163,763,"RS" if g.pad else "RATÓN","Mirar")
	x=cap(x,763,"↑ ↓" if g.pad else "W / S","Avanzar o volver")
	x=cap(x,763,"LT / RT" if g.pad else "RUEDA","Zoom")
	x=cap(x,763,"A" if g.pad else "INTRO","Marcar ruta",MINT)
	x=cap(x,763,"Y" if g.pad else "F","Viajar",HONEY)
	cap(x,763,"B" if g.pad else "ESC","Volver al mapa")

func _map_travel():
	if searching and selected+scroll<search_rows.size():_pick_result(search_rows[selected+scroll])
	if map_filter==Chart.PLACES and browse_postcards and chart.preview>=0:
		var row=g.Guide.VIEWS[chart.preview]
		g.travel(row[1],row[0])
	else:g.travel(chart.selected_point,chart.selected_name)

func handle(event,key):
	if event is InputEventMouse:
		cursor=event.position
		if g.state=="map":
			var local=cursor-chart.position
			if event is InputEventMouseMotion and chart.drag:
				if cursor.distance_to(chart.drag_start)>5.:chart.moved=true
				if chart.moved:
					chart.center=chart.center_start-(cursor-chart.drag_start)/chart.mag
					chart.limit()
				return
			if event is InputEventMouseButton and event.button_index==MOUSE_BUTTON_LEFT and !event.pressed and chart.drag:
				chart.drag=false
				if !chart.moved and chart.over_map(cursor):
					if searching:_end_search()
					chart.select_pos(local)
					if map_filter==Chart.PLACES:
						var view=g.Guide.nearest(chart.selected_point,.5)
						browse_postcards=view>=0
						if view>=0:
							scroll=clampi(view-2,0,g.Guide.VIEWS.size()-list_capacity())
							selected=view-scroll
							_show_view(view)
				return
			if chart.over_map(cursor) and event is InputEventMouseButton and event.pressed:
				match event.button_index:
					MOUSE_BUTTON_WHEEL_UP:chart.zoom_in(1.25,local)
					MOUSE_BUTTON_WHEEL_DOWN:chart.zoom_in(.8,local)
					MOUSE_BUTTON_LEFT:
						chart.drag=true
						chart.moved=false
						chart.drag_start=cursor
						chart.center_start=chart.center
					MOUSE_BUTTON_RIGHT:_clear_gps()
				return
		var idx=-1
		for i in items.size():
			if items[i][0].has_point(cursor):
				idx=i
				break
		hover=idx
		if idx>=0:
			mouse_nav=true
			if idx!=selected:g.sfx.play("click",.16,1.41)
			selected=idx
			if g.state=="map" and map_filter==Chart.PLACES and idx<list_capacity():_show_view(scroll+idx)
		if event is InputEventMouseButton and event.pressed:
			match event.button_index:
				MOUSE_BUTTON_LEFT:
					if idx>=0:
						var d=-1 if items[idx][1]=="setting" and cursor.x<items[idx][0].get_center().x else 1
						_activate(idx,d)
				MOUSE_BUTTON_RIGHT:g.back()
				MOUSE_BUTTON_WHEEL_UP:
					if cur_list_count>list_capacity():scroll=maxi(0,scroll-1)
					else:_move(-1)
				MOUSE_BUTTON_WHEEL_DOWN:
					if cur_list_count>list_capacity():scroll=mini(cur_list_count-list_capacity(),scroll+1)
					else:_move(1)
			if event.button_index in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN] and g.state=="map" and map_filter==Chart.PLACES and selected<list_capacity():
				_show_view(scroll+selected)
	if key==0:return
	match key:
		KEY_V:
			if g.state=="map":_panorama()
		KEY_B:
			if g.state=="map":_begin_search()
		KEY_HOME:
			if g.state=="map":chart.follow_player()
		KEY_END:
			if g.state=="map":chart.frame_city()
		KEY_O:
			if g.state=="map":chart.aerial=!chart.aerial
		KEY_M:
			if g.state=="map":g.set_state("play")
			elif g.playing:g.set_state("map")
		KEY_TAB,KEY_T:
			if g.state=="map":_filter()
			elif g.playing:g.set_state("play")
		KEY_J,KEY_G:
			if g.playing:g.set_state("play")
		KEY_DELETE,KEY_BACKSPACE:
			if g.state=="map":_clear_gps()
		KEY_F:
			if g.state=="map":_map_travel()
		KEY_DOWN,KEY_S:_move(1)
		KEY_UP,KEY_W:_move(-1)
		KEY_LEFT,KEY_A,KEY_RIGHT,KEY_D:
			var d=-1 if key in [KEY_LEFT,KEY_A] else 1
			if g.state=="settings" and selected<SETTING_TITLES.size():_activate(selected,d)
			elif g.state=="map":chart.zoom_in(1.25 if d>0 else .8,chart.size*.5)
			else:_move(d)
		KEY_ENTER,KEY_KP_ENTER,KEY_SPACE:_activate(selected)
