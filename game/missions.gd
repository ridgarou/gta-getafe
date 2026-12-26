extends RefCounted
## A stage is [action, east, south, instruction, optional requirement].
## Race and flight stages are passed at speed. Stops require slowing down.
const CHAPTERS=[
	["Llaves del sur","Inés","Te dejé el Furia naranja en la plaza. Lleva la primera maqueta de Radio 13 hasta el campus.",450,0,[
		["vehicle",-78.4,-61.5,"Sube al deportivo naranja o a otro vehículo","any"],
		["gate",-68.7,-83,"Sal de la plaza hacia la calle Madrid"],
		["gate",33.6,-235.1,"Sigue la calle Madrid por el centro"],
		["gate",166.4,-484,"Continúa hacia la universidad"],
		["gate",245.5,-743.8,"Sigue la calle Madrid hacia el norte"],
		["gate",311.53,-1039.74,"Pasa la zona de Kelvinator"],
		["gate",335.15,-1287.99,"Sigue hasta el campus"],
		["stop",353.08,-1550.29,"Frena junto a la universidad, en Las Margaritas"]]],
	["La cara B","Cris","El concierto del sábado sigue en pie. Necesitamos los carteles del Bercial y el permiso del estadio.",690,0,[
		["stop",-483.9,-2182.3,"Recoge los carteles de El Bercial"],
		["gate",821.45,-2302.8,"Sigue la avenida María Zambrano hasta la Fuente de Goya"],
		["stop",1290.1,-2251.5,"Deja los carteles junto al Coliseum"],
		["foot",1302,-2257,"Acércate a pie a la puerta del estadio"]]],
	["Cambio de marcha","Ali","Hemos montado un circuito que une Getafe Norte, Los Molinos y El Casar. Tu vuelta cuenta al cruzar la salida.",875,290,[
		["gate",1322.4,-2114.2,"Cruza la salida con un vehículo"],
		["gate",2450.1,-1547.2,"Entra en Los Molinos"],
		["gate",2217.6,-1467.5,"Dobla por la avenida del Casar"],
		["gate",1742.5,-1520,"Cruza El Casar"],
		["gate",1200.3,-1425.2,"Toma la avenida de España"],
		["gate",963,-665.3,"Cruza la meta"]]],
	["Turno de almacén","Juli","El equipo de sonido no cabe en un turismo. Busca la furgoneta de Los Ángeles y llévala a San Marcos.",980,0,[
		["vehicle",2469,-498.54,"Consigue una furgoneta de reparto","van"],
		["stop",4054,-1456.8,"Carga los altavoces en Los Olivos"],
		["gate",3255.1,25.9,"Toma la ronda hacia el sur"],
		["stop",2755.5,710.2,"Descarga en San Marcos"]]],
	["Ruido de barrio","Inés","Nos han cortado la emisión. Haz que se vea el color de Radio 13 en la plaza y vuelve a pie al barrio de San Isidro.",1140,0,[
		["stop",921,-655.3,"Vuelve a Juan de la Cierva"],
		["foot",905.6,-666.8,"Baja y entra en la plaza"],
		["paint",905.6,-666.8,"Lanza pintura con el botón izquierdo"],
		["escape",0,0,"Pierde la alerta antes de volver"],
		["foot",-150.2,426.6,"Encuentra a Inés en San Isidro"]]],
	["Por la A-42","Ali","Tu siguiente vuelta pasa por la zona oeste. Guarda el turbo para las rectas largas.",1470,580,[
		["gate",-518.3,-350.4,"Toma la salida en La Alhóndiga"],
		["gate",-630.3,-1450.1,"Pasa por Las Mezquitas"],
		["gate",-1908.1,494.2,"Entra en Buenavista"],
		["gate",-1755.2,1101.4,"Bordea las casas de Buenavista"],
		["gate",-1422.8,1392.8,"Cruza Sector 3"],
		["gate",-1206,1800,"Termina la vuelta en la calle Lira"]]],
	["Frecuencia industrial","Juli","Hay que devolver los cables de la gira. Los talleres de la zona sur siguen abiertos.",1540,0,[
		["stop",404.5,3365.7,"Entrega en TecnoGetafe"],
		["gate",2893,4178.3,"Cruza el Arroyo Culebro"],
		["stop",2612.5,1719.9,"Recoge un amplificador en La Carpetania"],
		["stop",1749.3,2982.5,"Entrega en El Lomo"],
		["stop",1926.9,3732.9,"Llega al Área Empresarial Andalucía"]]],
	["Orilla este","Cris","La mejor toma del festival está junto al Manzanares. Te dejé una lancha en el embarcadero de Perales.",1740,0,[
		["stop",6357.9,-1980.7,"Recoge la cámara en Perales del Río"],
		["vehicle",6262.83,-2505.1,"Embarca en una lancha del Manzanares","boat"],
		["river",7065,-2509,"Sigue la curva del río hacia el este"],
		["river",7620,-2257,"Pasa bajo la M-50"],
		["river",8079,-1963,"Llega al segundo embarcadero"]]],
	["Salto de pista","Alex","El aeroclub nos presta la pista de pruebas. Hay un buggy esperándote junto a la rampa.",1850,0,[
		["vehicle",484,1547,"Sube al buggy de la pista de saltos","buggy"],
		["jump",484,1480,"Acelera hacia el norte y aterriza tras el salto"],
		["gate",484,1250,"Cruza la baliza de salida"]]],
	["La ciudad en estéreo","Inés","Necesitamos una panorámica de Getafe desde el aire. Hay un helicóptero en el aeroclub.",2430,0,[
		["vehicle",661,1245,"Sube al helicóptero del aeroclub","heli"],
		["air",3956,-414,"Sobrevuela el Cerro de los Ángeles",107],
		["air",10967,104,"Pasa sobre La Aldehuela",35],
		["air",6364,-1991,"Sobrevuela Perales del Río",36],
		["air",-79,-67,"Regresa a la plaza del Ayuntamiento",48],
		["land",661,1494,"Aterriza en la plataforma sur de la base"]]],
	["Kilómetro 13","Radio 13","Estás en directo. Saca la avioneta a pista y cubre la ciudad antes del último tema.",3200,0,[
		["vehicle",786,1589,"Entra en la avioneta del extremo sur","plane"],
		["air",786,695,"Despega hacia el norte",44],
		["air",1363,-2335,"Saluda al Coliseum desde el aire",46],
		["air",-489,-2176,"Sobrevuela El Bercial",43],
		["air",-1899,489,"Cruza Buenavista",41],
		["air",786,2608,"Alinea la avioneta hacia el norte",30],
		["land",786,1420,"Aterriza y frena en la pista de la base"]]]
]
const WALK=9
const PERALES=10
const EXTRAS=[
	["La nocturna","Ali","Carrera urbana del Centro a Perales. El reloj comienza en el primer arco.",910,590,[
		["gate",166,-484,"Salida en la calle Madrid"],["gate",921,-655,"Entra en Juan de la Cierva"],
		["gate",2471,-493,"Sube por Los Ángeles"],["gate",4054,-1457,"Cruza Los Olivos"],
		["gate",4906,-1416,"Enfila el camino hacia Perales"],["gate",6358,-1981,"Meta en Perales"]]],
	["Servicio de taxi","Central","Recoge a una pasajera en la estación y déjala en el hospital.",490,0,[
		["vehicle",-234,-584,"Consigue un taxi junto a Getafe Central","taxi"],
		["stop",-229,-584,"Para en la parada de la estación"],
		["stop",-882.18,-841.27,"Lleva a la pasajera al hospital"]]],
	["Línea 441","Cocheras","Completa tres paradas en autobús. Detente por completo en cada una.",730,0,[
		["vehicle",-248,-549,"Sube al autobús de la estación","bus"],
		["stop",-229,-584,"Primera parada, Getafe Central"],["stop",353,-1550,"Segunda parada, universidad"],
		["stop",1742,-1520,"Fin del trayecto, El Casar"]]],
	["Entrega urgente","Juli","Entrega exprés de San Marcos a la nave del Bercial. Puedes usar cualquier vehículo.",930,512,[
		["gate",2755.51,710.2,"Recoge el paquete en San Marcos"],["gate",719.54,371.07,"Bordea el aeroclub"],
		["gate",-518.3,-350.4,"Cruza La Alhóndiga"],["gate",-483.9,-2182.3,"Entrega en El Bercial"]]],
	["Turno de urgencias","Hospital","Recoge a dos pacientes con una ambulancia y regresa al hospital.",840,0,[
		["vehicle",-870,-834,"Sube a la ambulancia del hospital","ambulance"],
		["stop",-1422.8,1392.8,"Recoge al primer paciente en Sector 3"],
		["stop",-518.3,-350.4,"Recoge al segundo paciente"],["stop",-882.2,-841.3,"Regresa al hospital"]]],
	["Derrape libre","Ali","Acumula 120 metros de derrape en las curvas. Utiliza el freno de mano con velocidad.",610,0,[
		["drift",0,0,"Derrapa en las curvas",120]]],
	["Canal pirata","Cris","Cruza las dos antenas y escapa de las patrullas. Usa cualquier vehículo de carretera.",1350,0,[
		["alarm",166.4,-484,"Activa el repetidor del Centro"],["gate",2471,-493,"Cruza el polígono Los Ángeles"],
		["gate",2613,1720,"Activa la segunda antena"],["escape",0,0,"Despista a las patrullas"]]],
	["Ruta del Manzanares","Cris","Contrarreloj en lancha desde el muelle norte hasta el embarcadero sur.",1240,365,[
		["vehicle",6263,-2505,"Recoge la lancha de Perales","boat"],
		["river",6625,-2476,"Pasa por la boya de Perales"],["river",7874,-2166,"Sigue la curva del río"],
		["river",9473,-723,"Pasa bajo el puente de los Abedules"],["river",11204,-481,"Llega al embarcadero sur"]]],
	["Circuito aéreo","Aeroclub","Completa tres pasos en el aire y regresa al aeródromo.",1900,290,[
		["vehicle",786,1589,"Sube a la avioneta","plane"],["air",1363,-2335,"Pasa por Getafe Norte",55],
		["air",4054,-1457,"Pasa sobre Los Olivos",40],["air",2617,1744,"Sobrevuela La Carpetania",41],
		["air",786,1420,"Cruza la meta en vuelo",38]]],
	["A pie de calle","Inés","Graba el ambiente del Centro para Radio 13. Recorre a pie nueve paradas desde la estación hasta la plaza de las Eras. No hay límite de tiempo.",725,0,[
		["foot",-213.,-564.4,"Empieza a pie en la entrada de Getafe Central"],
		["foot",-123.,-578.,"Pasa por el Teatro Federico García Lorca"],
		["foot",168.2,-458.8,"Busca los leones de la Cibelina"],
		["foot",2.,-251.35,"Acércate a la portada de las Escuelas Pías"],
		["foot",-48.,-111.,"Camina bajo los toldos de la calle Madrid"],
		["foot",-81.7,-38.9,"Llega a la plaza de la Constitución"],
		["foot",101.,80.,"Mira el chapitel de la Magdalena"],
		["foot",45.,-176.,"Pasa por el Hospitalillo de San José"],
		["foot",469.,-268.4,"Termina en la plaza de las Eras"]]],
	["La cinta de Perales","Cris","Olvidé la maqueta de Radio 13 en El Carmen. Pregunta en información, recoge la cinta en la galería de arriba y sal por la puerta norte.",825,0,[
		["foot",5842.58,-2117.06,"Empieza a pie en El Carmen, calle Groenlandia"],
		["gallery",5875.48,-2124.3,"Entra y pregunta en el kiosco de información",.07],
		["gallery",5877.14,-2116.47,"Gira a la derecha y busca la escalera sur",.07],
		["gallery",5882.78,-2116.38,"Acércate al pie de la escalera",.07],
		["gallery",5885.62,-2103.5,"Sube al primer piso por la escalera sur",4.62],
		["gallery",5889.19,-2104.29,"Gira hacia los escaparates",4.62],
		["gallery",5894.27,-2081.2,"Recoge la cinta en el extremo de la galería",4.62],
		["gallery",5878.35,-2077.7,"Cruza la pasarela interior sobre el vestíbulo",4.62],
		["gallery",5863.61,-2144.71,"Avanza hasta la escalera del lado norte",4.62],
		["gallery",5867.18,-2145.5,"Gira hacia el rellano de la escalera",4.62],
		["gallery",5869.95,-2132.91,"Baja a la planta de acceso",.07],
		["gallery",5873.36,-2133.66,"Ve hacia el centro del pasillo",.07],
		["gallery",5864.04,-2176.05,"Sal por la puerta norte con la maqueta",.07]]]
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
		var span=nav.nodes[q.a].distance_to(nav.nodes[q.b])
		var along=clampf(p.distance_to(nav.nodes[q.a]),minf(8.,span*.4),maxf(span-8.,span*.6))
		p=nav.nodes[q.a]+d*along
		var offset=d.rotated(PI*.5)*(q.width+1.55)
		for point in [p+offset,p-offset,p,q.p]:
			if nav.free_site(point,.62) and nav.area(point)[0]==z[0]:
				p=point
				break
		if z[0]=="centro":p=Vector2(-52.3,-107.8)
		if z[0]=="cerro":p=Vector2(3941.29,-418.45)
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
		"river":objective=game.nav.river_point(objective)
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
		if p.distance_squared_to(badge[0])<13.7 and !collected.has(badge[2]) and game.focus3().y-game.nav.ground(badge[0])<4.4:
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
		"gallery":done=v==null and distance<1.38 and absf(game.hero.position.y-current[4])<.43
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
