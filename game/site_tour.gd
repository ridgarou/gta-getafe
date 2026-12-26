extends RefCounted
## Foot-level, reversible previews for places with multiple possible heights
## at the same map point. Coordinates come from the playable decks and job.
var points:=PackedVector3Array()
var entry:=-1
var cursor:=-1
var indoor:=false

func _extend(to:Vector3):
	if !points.is_empty():
		var previous=points[-1]
		var count=ceili(previous.distance_to(to)/9.)
		for i in range(1,count):points.append(previous.lerp(to,float(i)/count))
	points.append(to)

func _gallery(game,view:int):
	indoor=true
	# Split at stair ends. Interpolation between a landing and the foot of
	# the next ramp would otherwise carry the lens through the stair treads.
	var stairs=[]
	for row in game.nav.data.decks:
		if row[7] or absf(row[4]-row[1])<2.:continue
		stairs.append([Vector3(row[0],row[1],row[2]),Vector3(row[3],row[4],row[5])])
	var stops=game.jobs.EXTRAS[game.jobs.PERALES][5]
	var entry_stop=6 if view==41 else 1 if view==67 else 0
	for i in stops.size():
		var stop=stops[i]
		var p=Vector3(stop[1],stop[4] if stop.size()>4 else .062,stop[2])
		if i>0 and absf(p.y-points[-1].y)>2.:
			for ramp in stairs:
				var upper=p.y>points[-1].y
				if p.distance_to(ramp[1 if upper else 0])>3.:continue
				_extend(ramp[0 if upper else 1])
				_extend(ramp[1 if upper else 0])
				break
		_extend(p)
		if i==entry_stop:entry=points.size()-1

func setup(game,view:int,landing:Vector2):
	points.clear()
	entry=-1
	cursor=-1
	indoor=false
	if view<0:return
	if view in [40,41,67]:
		_gallery(game,view)
		return
	var route=0
	for row in game.nav.data.decks:
		if !row[7]:continue
		var p=Vector2(row[0],row[2])
		if !route and landing.distance_squared_to(p)<.12:
			route=int(row[7])
			entry=0
			_extend(Vector3(p.x,row[1],p.y))
		if route==int(row[7]):_extend(Vector3(row[3],row[4],row[5]))

func step(direction:float)->bool:
	if points.is_empty():return false
	var next=entry if cursor<0 else cursor+int(signf(direction))
	if next<0 or next>=points.size():return false
	cursor=next
	return true

func forward()->Vector3:
	if cursor==points.size()-1:return points[cursor]-points[cursor-1]
	return points[cursor+1]-points[cursor]

func label()->String:
	if points.is_empty():return ""
	if cursor<0:return "Recorrer galería" if indoor else "Cruzar pasarela"
	var floor_name="PASARELA"
	if indoor:
		var y=points[cursor].y
		floor_name="PLANTA ALTA" if y>4.5 else "ESCALERA" if y>.28 else "PLANTA BAJA"
	return "%s    %d / %d" % [floor_name,cursor+1,points.size()]
