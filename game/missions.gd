extends RefCounted
## A stage is [action, east, south, instruction, optional requirement].
## Race and flight stages are passed at speed. Stops require slowing down.
const CHAPTERS=[
	["Llaves del sur","Inés","Te dejé el Furia naranja en la plaza. Lleva la primera maqueta de Radio 13 hasta el campus.",450,0,[
		["vehicle",20,1,"Sube al deportivo naranja o a otro vehículo","any"],
		["gate",0,30,"Sal de la plaza y gira a la izquierda"],
		["gate",-210,30,"Gira hacia Getafe Central"],
		["gate",-210,-70,"Pasa junto a la estación"],
		["stop",-210,-270,"Frena junto a la universidad, en Las Margaritas"]]],
	["La cara B","Cris","El concierto del sábado sigue en pie. Necesitamos los carteles del Bercial y el permiso del estadio.",690,0,[
		["stop",-660,-390,"Recoge los carteles de El Bercial"],
		["gate",-425,-780,"Cruza la avenida del norte"],
		["stop",0,-650,"Deja los carteles junto al Coliseum"],
		["foot",45,-663,"Acércate a pie a la puerta del estadio"]]],
	["Cambio de marcha","Ali","Hemos montado un circuito que une Getafe Norte, Los Molinos y El Casar. Tu vuelta cuenta al cruzar la salida.",875,94,[
		["gate",100,-650,"Cruza la salida con un vehículo"],
		["gate",435,-650,"Entra en Los Molinos"],
		["gate",565,-520,"Dobla por la avenida del Casar"],
		["gate",316,-390,"Cruza El Casar"],
		["gate",316,-160,"Baja hasta Juan de la Cierva"],
		["gate",100,-160,"Cruza la meta"]]],
	["Turno de almacén","Juli","El equipo de sonido no cabe en un turismo. Busca la furgoneta de Los Ángeles y llévala a San Marcos.",980,0,[
		["vehicle",501,10,"Consigue una furgoneta de reparto","van"],
		["stop",700,-390,"Carga los altavoces en Los Olivos"],
		["gate",844,130,"Toma la ronda hacia el sur"],
		["stop",700,350,"Descarga en San Marcos"]]],
	["Ruido de barrio","Inés","Nos han cortado la emisión. Haz que se vea el color de Radio 13 en la plaza y vuelve a pie al centro cultural.",1140,0,[
		["stop",206,30,"Vuelve a Juan de la Cierva"],
		["foot",221,16,"Baja y entra en la plaza"],
		["paint",221,16,"Lanza pintura con el botón izquierdo"],
		["escape",0,0,"Pierde la alerta antes de volver"],
		["foot",100,236,"Encuentra a Inés en San Isidro"]]],
	["Por la A-42","Ali","Tu siguiente vuelta pasa por la zona oeste. Guarda el turbo para las rectas largas.",1470,146,[
		["gate",-310,130,"Toma la salida en La Alhóndiga"],
		["gate",-660,130,"Pasa por Las Mezquitas"],
		["gate",-1050,350,"Entra en Buenavista"],
		["gate",-920,620,"Bordea las casas de Buenavista"],
		["gate",-540,620,"Cruza Sector 3"],
		["gate",-310,480,"Termina la vuelta en la avenida de Europa"]]],
	["Frecuencia industrial","Juli","Hay que devolver los cables de la gira. Los talleres de la zona sur siguen abiertos.",1540,0,[
		["stop",-310,1040,"Entrega en TecnoGetafe"],
		["gate",197,1230,"Cruza el Arroyo Culebro"],
		["stop",565,1040,"Recoge un amplificador en La Carpetania"],
		["stop",990,900,"Entrega en El Lomo"],
		["stop",1150,480,"Llega al Área Empresarial Andalucía"]]],
	["Orilla este","Cris","La mejor toma del festival está junto al Manzanares. Te dejé una lancha en el embarcadero de Perales.",1740,0,[
		["stop",1710,-650,"Recoge la cámara en Perales del Río"],
		["vehicle",1385,-604,"Embarca en una lancha del Manzanares","boat"],
		["river",0,-260,"Sigue el río hacia el sur"],
		["river",0,37,"Pasa bajo el puente de La Aldehuela"],
		["river",0,181,"Atraca junto a la orilla oeste"]]],
	["Salto de pista","Alex","El aeroclub nos presta la pista de pruebas. Hay un buggy esperándote junto a la rampa.",1850,0,[
		["vehicle",-96,747,"Sube al buggy de la pista de saltos","buggy"],
		["jump",-96,680,"Acelera hacia el norte y aterriza tras el salto"],
		["gate",-96,450,"Cruza la baliza de salida"]]],
	["La ciudad en estéreo","Inés","Necesitamos una panorámica de Getafe desde el aire. Hay un helicóptero en el aeroclub.",2430,0,[
		["vehicle",81,445,"Sube al helicóptero del aeroclub","heli"],
		["air",1070,27,"Sobrevuela el Cerro de los Ángeles",57],
		["air",1720,135,"Pasa sobre La Aldehuela",35],
		["air",1664,-654,"Sobrevuela Perales del Río",36],
		["air",48,-28,"Regresa a la plaza del Ayuntamiento",48],
		["land",81,694,"Aterriza en la plataforma sur de la base"]]],
	["Kilómetro 13","Radio 13","Estás en directo. Saca la avioneta a pista y cubre la ciudad antes del último tema.",3200,0,[
		["vehicle",206,789,"Entra en la avioneta del extremo sur","plane"],
		["air",206,-161,"Despega hacia el norte",44],
		["air",0,-788,"Saluda al Coliseum desde el aire",46],
		["air",-851,-465,"Sobrevuela El Bercial",43],
		["air",-960,475,"Cruza Buenavista",41],
		["air",206,996,"Alinea la avioneta hacia el norte",30],
		["land",206,600,"Aterriza y frena en la pista de la base"]]]
]
const EXTRAS=[
	["La nocturna","Ali","Carrera urbana del Centro a Perales. El reloj comienza en el primer arco.",910,129,[
		["gate",0,-70,"Salida en la calle Madrid"],["gate",316,-70,"Entra en Juan de la Cierva"],
		["gate",565,-390,"Sube por Los Ángeles"],["gate",844,-390,"Cruza Los Olivos"],
		["gate",1260,-390,"Enfila el puente"],["gate",1710,-390,"Meta en Perales"]]],
	["Servicio de taxi","Central","Recoge a una pasajera en la estación y déjala en el hospital.",490,0,[
		["vehicle",-166,4,"Consigue un taxi junto a Getafe Central","taxi"],
		["stop",-210,30,"Para en la parada de la estación"],
		["stop",-420,124,"Lleva a la pasajera al hospital"]]],
	["Línea 441","Cocheras","Completa tres paradas en autobús. Detente por completo en cada una.",730,0,[
		["vehicle",-139,1,"Sube al autobús de la estación","bus"],
		["stop",-210,-70,"Primera parada, Getafe Central"],["stop",-210,-390,"Segunda parada, universidad"],
		["stop",206,-390,"Fin del trayecto, El Casar"]]],
	["Entrega urgente","Juli","Entrega exprés de San Marcos a la nave del Bercial. Puedes usar cualquier vehículo.",930,138,[
		["gate",700,350,"Recoge el paquete en San Marcos"],["gate",316,350,"Sigue el paseo de la Aviación"],
		["gate",-425,130,"Cruza La Alhóndiga"],["gate",-660,-390,"Entrega en El Bercial"]]],
	["Turno de urgencias","Hospital","Recoge a dos pacientes con una ambulancia y regresa al hospital.",840,0,[
		["vehicle",-379,101,"Sube a la ambulancia del hospital","ambulance"],
		["stop",-540,350,"Recoge al primer paciente en Sector 3"],
		["stop",-310,130,"Recoge al segundo paciente"],["stop",-420,124,"Regresa al hospital"]]],
	["Derrape libre","Ali","Acumula 120 metros de derrape en las curvas. Utiliza el freno de mano con velocidad.",610,0,[
		["drift",0,0,"Derrapa en las curvas",120]]],
	["Canal pirata","Cris","Cruza las dos antenas y escapa de las patrullas. Usa cualquier vehículo de carretera.",1350,0,[
		["alarm",100,30,"Activa el repetidor del Centro"],["gate",565,130,"Cruza el polígono Los Ángeles"],
		["gate",1150,350,"Activa la segunda antena"],["escape",0,0,"Despista a las patrullas"]]],
	["Ruta del Manzanares","Cris","Contrarreloj en lancha desde el muelle norte hasta el embarcadero sur.",1240,148,[
		["vehicle",1385,-604,"Recoge la lancha de Perales","boat"],
		["river",0,-444,"Pasa por la boya de Perales"],["river",0,-76,"Sigue la curva del río"],
		["river",0,375,"Cruza el tercer paso"],["river",0,710,"Llega al embarcadero sur"]]],
	["Circuito aéreo","Aeroclub","Completa tres pasos en el aire y regresa al aeródromo.",1900,115,[
		["vehicle",206,789,"Sube a la avioneta","plane"],["air",206,-650,"Pasa por Getafe Norte",55],
		["air",1060,-420,"Pasa sobre Los Olivos",40],["air",700,900,"Sobrevuela La Carpetania",41],
		["air",206,700,"Cruza la meta en vuelo",38]]]
]
var story:=0
var index:=-1
var stage:=0
var remaining:=0.
var elapsed:=0.
var running:=false
var active:=false
var objective:=Vector2.INF
var job:=[]
var current:=[]
var counter:=0.
var collected:=[]
var records:={}
var badges:=[]
var rewards:=[]
var timer_retry:=0.
var last_stage:=0.
var initial_vehicle=""
var passed:=false

func setup(nav):
	for z in nav.data.areas:
		var q=nav.near_street(Vector2(z[2],z[3]))
		var p:Vector2=q.p
		var d=nav.direction(q.a,q.b)
		if p.distance_to(nav.nodes[q.a])<15:p=nav.nodes[q.a]+d*22
		if p.distance_to(nav.nodes[q.b])<15:p=nav.nodes[q.b]-d*22
		var offset=d.rotated(PI*.5)*(q.width+2.35)
		if nav.free_site(p+offset,.61) and nav.area(p+offset)[0]==z[0]:p+=offset
		elif nav.free_site(p-offset,.61):p-=offset
		badges.append([p,z[1],z[0]])

func start(id:int,game):
	if id<0 and story>=CHAPTERS.size():
		game.notify_user("Historia terminada. Los encargos siguen disponibles.","good")
		return
	job=CHAPTERS[story] if id<0 else EXTRAS[id]
	active=true
	index=id
	stage=0
	running=false
	elapsed=0.
	remaining=float(job[4])
	passed=false
	initial_vehicle=""
	game.waypoint=Vector2.INF
	game.destination_name=""
	_select(game)
	game.call_card(job[1],job[2])

func _select(game):
	current=job[5][stage]
	counter=0.
	var code=current[0]
	objective=Vector2(current[1],current[2])
	match code:
		"vehicle":
			if current[4]!="any":
				var best=INF
				var choice=objective
				for v in game.traffic.all:
					if v.code==current[4] and v.role in ["park","driver"]:
						var d=v.flat().distance_to(objective)
						if d<best:
							best=d
							choice=v.flat()
				objective=choice
		"river":objective.x=game.nav.river(objective.y)
		"escape","drift":objective=Vector2.INF
	game.route_tick=0.
	last_stage=game.sim_time

func description()->String:
	if !active:return ""
	var line=current[3]
	if current[0]=="drift":line+="  ·  %d / %d m" % [int(counter),current[4]]
	if current[0]=="air":line+="  ·  +%d m"%current[4]
	return line

func cancel(game):
	active=false
	job=[]
	current=[]
	running=false
	objective=Vector2.INF
	game.route_tick=0.

func _complete(game):
	var total=job[3]
	var name=job[0]
	var text="+"+str(total)+" €"
	if job[4]>0:
		if !records.has(name) or records[name]>elapsed:
			records[name]=elapsed
			text+="   ·   Récord personal   %.1f s"%elapsed
	if index<0:story+=1
	elif !rewards.has(index):rewards.append(index)
	game.cash+=total
	game.last_finished=name
	game.big_banner("HISTORIA COMPLETADA" if index<0 and story==CHAPTERS.size() else "ENCARGO COMPLETADO",name,text)
	game.sfx.play("reward")
	cancel(game)
	game.save_game(false)

func step(game,dt:float):
	var p=game.focus2()
	var v=game.vehicle
	for badge in badges:
		if p.distance_squared_to(badge[0])<13.7 and !collected.has(badge[2]) and game.focus3().y<4.4:
			collected.append(badge[2])
			game.cash+=125
			game.notify_user("Casete de "+badge[1]+"   ·   +125 €","good")
			game.sfx.play("coin")
			if collected.size()==badges.size():
				game.cash+=2500
				game.big_banner("COLECCIÓN COMPLETA","Radio 13","Premio extra   +2500 €")
			game.save_game(false)
	if !active:return
	if running:
		elapsed+=dt
		if job[4]>0:
			remaining-=dt
			if remaining<=0.:
				game.notify_user("Tiempo agotado. Vuelve a cruzar la salida.","danger")
				game.sfx.play("alert")
				stage=0
				remaining=job[4]
				elapsed=0.
				running=false
				_select(game)
				return
	var distance=p.distance_to(objective)
	var done=false
	match current[0]:
		"vehicle":
			done=v!=null and (current[4]=="any" or v.code==current[4])
			if done:initial_vehicle=v.code
		"gate","alarm":
			done=v!=null and distance<12. and v.height<3.
			if done and current[0]=="alarm":game.traffic.vandalism(2,game,"Interferencia")
		"stop":
			done=v!=null and distance<13. and absf(v.speed)<3.05 and v.height<2.
			if done and !initial_vehicle.is_empty() and initial_vehicle in ["taxi","bus","ambulance","van"]:
				done=v.code==initial_vehicle
				if !done:game.notify_user("Necesitas el vehículo del encargo","danger")
		"foot":done=v==null and distance<5.4
		"paint":
			done=v==null and distance<9. and game.paint_time>=last_stage
			if done:game.traffic.vandalism(1,game,"Pintura en la plaza")
		"escape":done=game.traffic.level==0 and game.sim_time-last_stage>1.
		"jump":done=v!=null and game.driving.landed>.42
		"river":done=v!=null and v.code=="boat" and distance<35.
		"air":done=v!=null and v.drive_type=="air" and distance<89. and v.position.y>=current[4]
		"land":done=v!=null and v.drive_type=="air" and distance<(121. if v.code=="plane" else 23.) and v.height<1.6 and absf(v.speed)<10.
		"drift":
			if v and game.driving.drift>1.99:counter+=absf(v.speed)*dt
			done=counter>=current[4]
	if !done:return
	running=true
	stage+=1
	if stage>=job[5].size():
		_complete(game)
		return
	game.sfx.play("gate")
	_select(game)
