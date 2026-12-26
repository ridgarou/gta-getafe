extends Node3D
## Streams local traffic, pedestrians, encounters and pursuits around the player.
const Actor=preload("res://game/actor.gd")
const Crosswalks=preload("res://game/crosswalks.gd")
var zebras=Crosswalks.new()
const CARS=["sedan","compact","suv","taxi","coupe","van","compact","pickup","police","bus","truck","moto","sport","bike","ambulance"]
var all=[]
var moving=[]
var nearby=[]
var people=[]
var cops=[]
var nav
var fleet
var avatars:Dictionary
var rng=RandomNumberGenerator.new()
var tick:=0.
var level:=0
var escape:=0.
var arrest:=0.
var delay:=0.
var crime_wait:=0.
var scan:=0.
var police_spawn:=0.
var min_cop_distance:=INF
var pursuit_time:=0.
var density:=1
var local_edges=[]
var walkable=[]
var previous_area:=Vector2.INF
var recent_car=null
var contact_count:=0
# A bay only owns a vehicle until a player takes it. The car then retains
# its identity across streaming boundaries, including after getting out.
const CURB_CELL = 128.
var curb_grid:={}
var curb_live:={}
var used_curb:={}
var curb_origin:=Vector2.INF

func setup(graph,manager,skins):
	nav=graph
	fleet=manager
	avatars=skins
	zebras.setup(nav)
	rng.seed=210289
	for i in nav.data.parking.size():
		var r=nav.data.parking[i]
		var cell=Vector2i((Vector2(r[1],r[2])/CURB_CELL).floor())
		if !curb_grid.has(cell):curb_grid[cell]=[]
		curb_grid[cell].append(i)
	for s in nav.data.parked:
		var p=Vector2(s[1],s[2])
		var car=spawn(s[0],p,s[3],s[4])
		if s[0]=="sport" and p.distance_to(nav.sport)<.2:
			car.owned=true
			car.set_registration(0)

func spawn(id:String,p:Vector2,yaw:float,color:int=-1):
	var v=fleet.spawn(self,id,Vector3(p.x,nav.ground(p),p.y),yaw,color)
	v.align_road(nav)
	if id=="boat":v.position.y=.046
	all.append(v)
	return v

func _bay_clear(s:Array,p:Vector2)->bool:
	var spec=fleet.types[s[0]]
	var radius=spec.width*.46
	var f=Vector2(-sin(s[3]),-cos(s[3]))
	var end=f*(spec.length*.5-radius)
	for q in [p,p-end,p+end]:
		if !nav.free_site(q,radius):return false
	for other in all:
		var d=p.distance_squared_to(other.flat())
		if d<40. and d<pow((other.spec.length+spec.length)*.5+1.,2):return false
	for person in people:
		if p.distance_squared_to(person.flat())<8.:return false
	return true

func _stream_parking(focus:Vector2,initial:bool):
	if !initial and curb_origin.distance_squared_to(focus)<18.*18.:return
	curb_origin=focus
	var cap=[12,23,33][density]
	var limit=[103.,128.,149.][density]
	for index in curb_live.keys():
		var car=curb_live[index]
		if focus.distance_squared_to(car.flat())>pow(limit+26.,2):
			remove(car)
	if curb_live.size()>=cap:return
	var near=Vector2.ONE*limit
	var start=Vector2i(((focus-near)/CURB_CELL).floor())
	var stop=Vector2i(((focus+near)/CURB_CELL).floor())
	var candidates=[]
	for x in range(start.x,stop.x+1):
		for y in range(start.y,stop.y+1):
			for i in curb_grid.get(Vector2i(x,y),[]):
				if curb_live.has(i) or used_curb.has(i):continue
				var s=nav.data.parking[i]
				var p=Vector2(s[1],s[2])
				var d=p.distance_squared_to(focus)
				if d>limit*limit or d<(36. if initial else 52.*52.):continue
				candidates.append([d,i,p])
	candidates.sort_custom(func(a,b):return a[0]<b[0])
	for row in candidates:
		if curb_live.size()>=cap:break
		var s=nav.data.parking[row[1]]
		if !_bay_clear(s,row[2]):continue
		var car=spawn(s[0],row[2],s[3],s[4])
		car.curb_index=row[1]
		curb_live[row[1]]=car

func remove(v):
	if v.curb_index>=0:curb_live.erase(v.curb_index)
	moving.erase(v)
	cops.erase(v)
	nearby.erase(v)
	all.erase(v)
	if recent_car==v:recent_car=null
	if v.pilot:
		v.pilot.queue_free()
		v.pilot=null
	v.queue_free()

func take(v):
	if v.curb_index>=0:
		used_curb[v.curb_index]=true
		curb_live.erase(v.curb_index)
		v.curb_index=-1
	var occupied=v.role in ["traffic","patrol"]
	if occupied:
		var driver=_make_ped(v.flat()+v.forward().rotated(PI*.5)*(v.spec.width*.55+.68),15 if v.role=="patrol" else rng.randi_range(4,14))
		driver.flee=4.2
		driver.free_velocity=-v.forward().rotated(PI*.5)
	moving.erase(v)
	cops.erase(v)
	v.role="driver"
	v.signal_to(0)
	v.detail_at(0.)
	v.entered=true
	v.display(true)
	if !nearby.has(v):nearby.append(v)
	if v.pilot:
		v.pilot.queue_free()
		v.pilot=null
	recent_car=v
	return occupied

func leave(v):
	v.role="park"
	v.signal_to(0)
	v.recent=1.35
	v.emergency=false
	v.brake=false
	v.throttle=0.
	v.speed=0.
	v.velocity=Vector2.ZERO
	v.steer=0.
	v.roll=0.
	v.pitch=0.
	v.lift=0.

func _outfit_near(p:Vector2)->int:
	# Spread the eleven everyday outfits across each block without changing
	# the random stream that controls traffic and mission fixtures.
	var first=rng.randi_range(4,14)
	var distance={}
	for ped in people:
		var ds=p.distance_squared_to(ped.flat())
		if ds<32.*32.:distance[ped.costume]=minf(ds,distance.get(ped.costume,INF))
	var best=first
	for i in 11:
		var pick=4+(first-4+i)%11
		if !distance.has(pick):return pick
		if distance[pick]>distance[best]:best=pick
	return best

func _make_ped(p:Vector2,id:int=-1):
	var a=Actor.new()
	add_child(a)
	a.setup(avatars,fleet,id if id>=0 else _outfit_near(p),rng.randf_range(.917,1.08))
	a.position=Vector3(p.x,nav.ground(p),p.y)
	a.phase=rng.randf()*TAU
	a.second=rng.randf()*4
	people.append(a)
	return a

func clear_arrival(v):
	# A recovery or a delivery can stream a fresh crowd into the driver's path.
	# Move those walkers to clear parallel pavements before returning control.
	if v.drive_type not in ["road","two"]:return
	var f:Vector2=v.forward()
	var side=f.orthogonal()
	var half=v.spec.length*.5
	var offset=nav.near_street(v.flat()).width+1.2
	for a in people.duplicate():
		if absf(a.position.y-v.position.y)>1.65:continue
		var delta:Vector2=a.flat()-v.flat()
		var z=delta.dot(f)
		if z< -half-1. or z>half+13. or absf(delta.dot(side))>v.spec.width*.63+1.:continue
		zebras.forget(a)
		var placed=false
		for direction in [1.,-1.]:
			var p=v.flat()+f*z+side*direction*maxf(offset,v.spec.width+.81)
			var end=p+f*6.8
			if !nav.free_site(p,.36) or !nav.free_site(end,.36) or !_path_clear(p,end):continue
			if !nav.line_clear(p,end,nav.ground(p)+.36):continue
			a.set_xz(p)
			a.position.y=nav.ground(p)
			a.sidewalk=[p,end]
			a.path_i=1
			a.goal=end
			a.rotation.y=v.rotation.y
			placed=true
			break
		if !placed:
			people.erase(a)
			a.queue_free()

func _localize(focus:Vector2):
	local_edges.clear()
	walkable.clear()
	zebras.localize(focus)
	for e in nav.near_edges(focus,248.):
		var a=nav.nodes[int(e[0])]
		var b=nav.nodes[int(e[1])]
		var mid=a.lerp(b,.5)
		if e[4]!=3 and a.distance_to(b)>5. and mid.distance_to(focus)<218.:local_edges.append(e)
		if e[4] in [0.,1.,3.] and a.distance_to(b)>12. and mid.distance_to(focus)<153.:walkable.append(e)
	previous_area=focus

func _path_clear(a:Vector2,b:Vector2)->bool:
	for v in nearby:
		if v.role!="park" or v.height>1.6:continue
		var p=v.flat()
		var nearest=Geometry2D.get_closest_point_to_segment(p,a,b)
		if p.distance_squared_to(nearest)>pow(v.spec.length*.5+.52,2.):continue
		var radius=v.planar_radius+.349
		var tip=v.forward()*maxf(0.,v.spec.length*.5-v.planar_radius)
		var points=Geometry2D.get_closest_points_between_segments(a,b,p-tip,p+tip)
		if points[0].distance_squared_to(points[1])<radius*radius:return false
	return true

func _crossing_walkers(focus:Vector2,initial:bool,limit:int):
	var target=[2,5,8][density]
	if people.size()>=limit or zebras.occupied.size()>=target:return
	for id in zebras.local:
		if zebras.occupied.has(id):continue
		var center=nav.vec(nav.data.crossings[id])
		var distance=center.distance_to(focus)
		if distance>119. or distance<(12. if initial else 59.):continue
		var row=zebras.site(id)
		if row.is_empty():continue
		var route=zebras.path(row,rng.randf()<.5)
		if not _path_clear(route[0],route[1]) or not _path_clear(route[2],route[3]):continue
		var p=route[0].lerp(route[1],rng.randf_range(.27,.96))
		if !nav.free_site(p,.36) or p.distance_to(focus)<(6. if initial else 48.):continue
		var walker=_make_ped(p)
		zebras.assign(walker,row,route)
		var d=walker.goal-p
		walker.rotation.y=atan2(-d.x,-d.y)
		if people.size()>=limit or zebras.occupied.size()>=target:break

func _walker(focus:Vector2,initial:bool):
	if walkable.is_empty():return false
	var street=walkable[rng.randi_range(0,walkable.size()-1)]
	var a=nav.nodes[int(street[0])]
	var b=nav.nodes[int(street[1])]
	var d=a.direction_to(b)
	var offset=d.rotated(PI*.5)*(rng.randf_range(.8,2.88) if street[4]==3 else street[2]+rng.randf_range(.54,1.88))
	if rng.randf()<.5:offset=-offset
	var sidewalk=[a+d*2.9+offset,b-d*2.9+offset]
	if rng.randf()<.5:sidewalk.reverse()
	var p=sidewalk[0].lerp(sidewalk[1],rng.randf())
	if p.distance_to(focus)>(112. if initial else 131.) or p.distance_to(focus)<(7. if initial else 59.) or not nav.free_site(p,.36):return false
	if not nav.free_site(sidewalk[0],.32) or not nav.free_site(sidewalk[1],.32):return false
	if !_path_clear(sidewalk[0],sidewalk[1]):return false
	var person=_make_ped(p)
	person.sidewalk=sidewalk
	person.path_i=1
	person.goal=sidewalk[1]
	var delta=person.goal-p
	person.rotation.y=atan2(-delta.x,-delta.y)
	person.wait=rng.randf_range(0.,2.73)
	return true

func _pick_node(previous:int,current:int)->int:
	var candidates=nav.neighbors[current]
	var forward=nav.direction(previous,current)
	var options=[]
	for next in candidates:
		var e=nav.lanes[Vector2i(current,next)]
		if next==previous or e[4]==3 or e[5]==1 and int(e[0])!=current:continue
		options.append(next)
		if forward.dot(nav.direction(current,next))>.94:options.append(next)
	return options[rng.randi_range(0,options.size()-1)] if options else previous

func _add_ai(focus:Vector2,police:bool,initial:bool):
	if local_edges.is_empty():return false
	var e=local_edges[rng.randi_range(0,local_edges.size()-1)]
	var a=int(e[0])
	var b=int(e[1])
	if e[5]!=1 and rng.randf()<.5:
		a=int(e[1])
		b=int(e[0])
	var origin=nav.nodes[a]
	var target=nav.nodes[b]
	var point=origin.lerp(target,rng.randf_range(.19,.81))+nav.lane(a,b)
	var dist=point.distance_to(focus)
	if dist<(11 if initial else 69 if police else 82) or dist>(126 if police else 169):return false
	for other in nearby:
		if point.distance_squared_to(other.flat())<11*11:return false
	if not nav.free_site(point,1.34):return false
	var code="police" if police else CARS[rng.randi_range(0,CARS.size()-1)]
	if e[2]<3.8 and code in ["truck","bus","ambulance"]:code="compact"
	var direction=nav.direction(a,b)
	var v=spawn(code,point,atan2(-direction.x,-direction.y))
	v.role="patrol" if police else "traffic"
	v.previous=a
	v.target=b
	v.next=_pick_node(a,b)
	v.speed=rng.randf_range(7.8,13.3)
	v.velocity=direction*v.speed
	v.throttle=rng.randf_range(13.4,21.3) if e[4]==2 else rng.randf_range(6.7,12.4)
	v.display(true)
	if v.drive_type=="two":
		v.pilot=Actor.new()
		add_child(v.pilot)
		v.pilot.setup(avatars,fleet,rng.randi_range(4,14))
		v.pilot.shadow.visible=false
	if police:
		v.emergency=true
		cops.append(v)
		v.patrol_id=cops.size()
	moving.append(v)
	nearby.append(v)
	return true

# Flat two-way routes in the arcade and on the upper spans of footbridges.
# A route may be occupied just once, even when the population is refreshed.
func _promenades(focus:Vector2):
	var occupied={}
	for a in people:
		if a.promenade>=0:occupied[a.promenade]=true
	var paths=nav.data.get("promenades",[])
	for i in paths.size():
		if occupied.has(i):continue
		var row=paths[i]
		var a=Vector2(row[0],row[1])
		var b=Vector2(row[2],row[3])
		if focus.distance_squared_to(a.lerp(b,.5))>88.*88.:continue
		var start=a.lerp(b,.18+.64*fposmod(.183+.618*i,1.))
		if start.distance_squared_to(focus)<2.:start=a.lerp(b,.86)
		var walker=_make_ped(start)
		walker.promenade=i
		walker.position.y=row[4]
		walker.sidewalk=[a.move_toward(b,2.),b.move_toward(a,2.)]
		walker.path_i=1
		walker.goal=walker.sidewalk[1]
		var dir=start.direction_to(b)
		walker.rotation.y=atan2(-dir.x,-dir.y)
		walker.pose(.016,1.14)

func refresh(p:Vector2,initial:=false):
	if p.distance_to(previous_area)>53.:_localize(p)
	for v in moving.duplicate():
		if v.flat().distance_to(p)>(271. if v.role=="patrol" else 205.) or v.stuck>9.:
			remove(v)
	for a in people.duplicate():
		if a.flat().distance_to(p)>145.:
			zebras.forget(a)
			people.erase(a)
			a.queue_free()
	_stream_parking(p,initial)
	nearby.clear()
	for v in all:
		var distance=v.flat().distance_to(p)
		var show=distance<([112,152,184][density]) or v.role in ["driver","patrol"]
		v.display(show)
		if show:
			v.detail_at(distance)
			nearby.append(v)
	for v in moving:
		if v.pilot:v.pilot.detail_at(v.flat().distance_to(p))
	var target_cars=[10,20,29][density]
	for i in (121 if initial else 23):
		if moving.size()-cops.size()>=target_cars:break
		_add_ai(p,false,initial)
	_promenades(p)
	var ped_limit=[15,31,46][density]
	_crossing_walkers(p,initial,ped_limit)
	for i in (156 if initial else 22):
		if people.size()>=ped_limit:break
		_walker(p,initial)
	if initial and p.distance_to(nav.sport)<70 and people.size()<ped_limit+6:
		for q in [Vector2(-94,-57),Vector2(-80,-78),Vector2(-66,-79),Vector2(-71,-51),Vector2(-87,-45),Vector2(-82,-67)]:
			if not nav.free_site(q,.36):continue
			var a=_make_ped(q)
			a.sidewalk=[q+Vector2(3,-6),q+Vector2(-3,4)]
			a.goal=a.sidewalk[0]
			a.rotation.y=rng.randf_range(0.,TAU)

	for person in people:person.detail_at(person.flat().distance_to(p))

func closest(p:Vector2,y:float,max_distance:=3.05):
	var candidate=null
	var best=max_distance
	for v in nearby:
		if absf(v.position.y-y)>2.7:continue
		var distance=distance_to_hull(p,v)-v.planar_radius
		if distance<best and v.role!="driver":
			best=distance
			candidate=v
	return candidate

func distance_to_hull(p:Vector2,v)->float:
	var f=v.forward()
	var offset=maxf(0.,v.spec.length*.5-v.planar_radius)
	var base=v.flat()
	return p.distance_to(base+f*clampf((p-base).dot(f),-offset,offset))

func _pedestrians(game,p:Vector2,dt:float):
	var body=game.vehicle
	for a in people:
		var q=a.flat()
		var range_sq=q.distance_squared_to(p)
		var dir=Vector2.ZERO
		var speed=Crosswalks.WALK_SPEED
		a.wait=maxf(0.,a.wait-dt)
		a.flee=maxf(0.,a.flee-dt)
		if body and range_sq<62. and absf(body.speed)>4. and body.height<1.6 and absf(body.position.y-a.position.y)<1.76:
			var contact_distance=distance_to_hull(q,body)
			if contact_distance<body.planar_radius+.36 and a.stagger<.05:
				a.stagger=1.35
				vandalism(1,game,"Atropello")
				body.velocity*=.76
				game.bump(.21)
			if (q-p).dot(body.velocity)>-1.6 or contact_distance<2.2:
				a.flee=2.6
				a.free_velocity=p.direction_to(q)
				if absf(a.free_velocity.dot(body.forward()))>.6:
					a.free_velocity=body.forward().rotated(PI*.5)*(-1 if (q-p).dot(body.forward().rotated(PI*.5))<0 else 1)
		if a.flee>0.:
			zebras.forget(a)
			dir=a.free_velocity
			speed=5.1
		elif a.sidewalk.is_empty():
			a.sidewalk=[q+Vector2(7,3),q+Vector2(-7,-3)]
			a.goal=a.sidewalk[0]
		elif a.wait<=0.:
			if a.goal.distance_to(q)<(.14 if !a.crossing.is_empty() else .55):
				if !a.crossing.is_empty():
					zebras.advance(a,game.sim_time,nearby)
				else:
					a.path_i=(a.path_i+1)%a.sidewalk.size()
					a.goal=a.sidewalk[a.path_i]
					if rng.randf()<.23:a.wait=2.4
			if a.wait<=0.:dir=q.direction_to(a.goal)
		if a.stagger>.5:speed=.31
		var dest=nav.resolve(q+dir*dt*speed,.295,a.position.y)
		if q.distance_squared_to(dest)<.000001 and dir!=Vector2.ZERO and a.sidewalk:
			if !a.crossing.is_empty():
				zebras.forget(a)
			else:
				a.path_i=(a.path_i+1)%a.sidewalk.size()
				a.goal=a.sidewalk[a.path_i]
			a.free_velocity=a.free_velocity.rotated(1.16)
		a.set_xz(dest)
		if dir!=Vector2.ZERO:
			a.rotation.y=lerp_angle(a.rotation.y,atan2(-dir.x,-dir.y),minf(dt*7.7,1.))
			if a.promenade>=0:a.position.y=nav.walking_ground(dest,a.position.y)
			elif range_sq<4800 or nav.ground_area.has_point(dest):a.position.y=nav.ground(dest)
		if range_sq<99*99:
			var glance=0.
			if range_sq<9.*9. and a.flee<=0. and a.stagger<=0.:
				var to_player=p-q
				var angle=wrapf(atan2(-to_player.x,-to_player.y)-a.rotation.y,-PI,PI)
				if absf(angle)<1.9:glance=clampf(angle,-.76,.76)*(1.-smoothstep(4.,9.,sqrt(range_sq)))
			a.look=move_toward(a.look,glance,dt*2.7)
			a.pose(dt,minf(speed,q.distance_to(dest)/maxf(dt,.00001)))
		if body==null and range_sq<.59 and game.height<.3 and absf(a.position.y-game.hero.position.y)<1.46:
			var out=q.direction_to(p)
			a.set_xz(nav.resolve(q-out*dt*1.1,.29,a.position.y))

func _patrol_destination(v,p:Vector2,pos:Vector2,dt:float):
	var d=p.distance_to(pos)
	if d<58. and nav.line_clear(pos,p,1.47):return p
	v.patrol_replan-=dt
	if v.patrol_replan<=0 or v.route.is_empty():
		v.patrol_replan=1.14
		v.route=Array(nav.path(pos,p))
		if v.route:v.route.pop_front()
	while v.route.size()>1 and v.route[0].distance_to(pos)<6.4:v.route.pop_front()
	return v.route[0] if v.route else p

func _vehicles(game,p:Vector2,dt:float):
	min_cop_distance=INF
	var player_y=game.focus3().y
	for v in moving:
		var pos=v.flat()
		var is_cop=v.role=="patrol"
		var dist=p.distance_to(pos)
		var target_speed=v.throttle
		var destination:Vector2
		var turn_rate=2.48
		var at_light=false
		if is_cop:
			if absf(player_y-v.position.y)<2.7:min_cop_distance=minf(min_cop_distance,dist)
			destination=_patrol_destination(v,p,pos,dt)
			target_speed=minf(42.,18.+level*3.1+dist*.081)
			if dist<10:target_speed=6.7
			turn_rate=3.19
		else:
			destination=nav.nodes[v.target]+nav.lane(v.previous,v.target)
			var to_node=pos.distance_to(destination)
			var from_dir=nav.direction(v.previous,v.target)
			var to_dir=nav.direction(v.target,v.next)
			if v.supports_signals():
				var cross=from_dir.cross(to_dir)
				var will_turn=to_node<clampf(v.speed*2.7,14.,33.) and absf(cross)>.396
				v.signal_to(int(signf(cross)) if will_turn else 0)
			if to_node < 17. and from_dir.dot(to_dir)<.95:target_speed=minf(target_speed,6.8)
			if to_node<minf(4.5,maxf(2.1,v.speed*.34)) or (destination-pos).dot(from_dir)<0:
				v.previous=v.target
				v.target=v.next
				v.next=_pick_node(v.previous,v.target)
				destination=nav.nodes[v.target]+nav.lane(v.previous,v.target)
			var cap=nav.signal_limit(v.previous,v.target,v.next,pos,v.spec.length*.5,v.speed,game.sim_time)
			at_light=cap<1.6
			target_speed=minf(target_speed,cap)
		var dir=pos.direction_to(destination)
		var heading=atan2(-dir.x,-dir.y)
		var turn_speed=wrapf(heading-v.rotation.y,-PI,PI)
		v.steer=clampf(-turn_speed*2.,-1.,1.)
		v.rotation.y=rotate_toward(v.rotation.y,heading,dt*turn_rate)
		var forward:Vector2=v.forward()
		var avoid=false
		if !is_cop and !zebras.occupied.is_empty():
			var cap=zebras.speed_limit(pos,forward,v.spec.length*.5)
			target_speed=minf(target_speed,cap)
			if cap<1.6:at_light=true
		if absf(turn_speed)>.61:target_speed=minf(target_speed,6.1)
		if is_cop and dist<3.08:target_speed=0.
		if !is_cop and dist<14. and game.vehicle==null and game.height<2 and absf(player_y-v.position.y)<1.8:
			var relative=p-pos
			if forward.dot(relative)>0 and absf(forward.cross(relative))<1.76:
				target_speed=0.
				avoid=true
		for other in nearby:
			if other==v or other.height>1.8:continue
			var diff=other.flat()-pos
			var dz=diff.dot(forward)
			if dz<0. or dz>18. or absf(diff.cross(forward))>1.98:continue
			if is_cop and other==game.vehicle:continue
			var clearance=dz-(other.spec.length+v.spec.length)*.5
			if clearance<7.4 and (other.velocity.dot(forward)>=-1.4 or clearance<2.):
				if is_cop and clearance>2:
					v.rotation.y+=dt*1.25
				else:
					target_speed=minf(target_speed,maxf(0.,clearance-.92)*1.94)
					avoid=true
					if other.role=="traffic" and other.speed<.64 and clearance>-.36:at_light=true
		v.wait=maxf(0.,v.wait-dt)
		if v.wait>0.:target_speed=0.
		v.brake=v.speed>target_speed+.41 or at_light
		v.speed=move_toward(v.speed,target_speed,(20. if v.brake else 13. if is_cop else 6.3)*dt)
		v.velocity=forward*v.speed
		var next=pos+v.velocity*dt
		var solved=nav.resolve(next,v.planar_radius,v.position.y,false,true)
		if solved.distance_squared_to(next)>.00025 or avoid and v.speed<.4 and !at_light:
			v.stuck+=dt
			if v.stuck>2.6 and avoid:v.rotation.y+=dt*.85
			if v.stuck>4. and is_cop:
				v.route.clear()
				v.patrol_replan=0.
		else:v.stuck=maxf(0.,v.stuck-dt*.3)
		v.set_xz(solved)
		v.position.y=nav.ground(solved)
		v.align_road(nav)
		if v.pilot:
			v.pilot.position=v.position+v.transform.basis.z*.129
			v.pilot.rotation.y=v.rotation.y
			v.pilot.pose(dt,absf(v.speed),false,v.code)
		if not game.vehicle and game.height<1.3 and !is_cop and dist<5.4 and absf(player_y-v.position.y)<1.5 and distance_to_hull(p,v)<v.planar_radius+.31 and v.speed>3.9:
			v.wait=3.
			game.hurt(minf(26.,v.speed*1.06),"Tráfico")
			game.walk_vel+=v.velocity*.78

func avoid_parked(p:Vector2,y:float)->Vector2:
	for other in nearby:
		if other.role=="driver" or absf(other.position.y-y)>1.4 or other.flat().distance_squared_to(p)>42.:continue
		var f=other.forward()
		var span=maxf(.0,other.spec.length*.5-other.planar_radius)
		var q=other.flat()
		q+=f*clampf((p-q).dot(f),-span,span)
		var r=other.planar_radius+.298
		if p.distance_squared_to(q)<r*r:
			p=q+q.direction_to(p)*r
	return p

func car_contact(game,driver):
	if driver.drive_type=="boat" or driver.height>1.91:return
	var p=driver.flat()
	var f=driver.forward()
	var extent=maxf(0.,driver.spec.length*.5-driver.planar_radius)
	for other in nearby:
		if other==driver or absf(other.position.y-driver.position.y)>1.86:continue
		var delta=other.flat()-p
		if delta.length_squared()>110.:continue
		var g=other.forward()
		var span=maxf(0.,other.spec.length*.5-other.planar_radius)
		var gap=driver.planar_radius+other.planar_radius
		var seg=Geometry2D.get_closest_points_between_segments(p-f*extent,p+f*extent,other.flat()-g*span,other.flat()+g*span)
		var normal=seg[0]-seg[1]
		var distance=normal.length()
		if distance>=gap:continue
		normal=normal/distance if distance>.01 else -delta.normalized()
		if normal.is_zero_approx():normal=f
		var dv=driver.velocity-other.velocity
		var collision_speed=maxf(0.,-dv.dot(normal))
		var weight=other.spec.mass/(other.spec.mass+driver.spec.mass)
		p+=normal*(gap-distance)*maxf(.42,weight)
		var pushed=other.flat()-normal*(gap-distance)*(1.-weight+.06)
		other.set_xz(nav.resolve(pushed,other.planar_radius,other.position.y,false,true))
		driver.velocity+=normal*collision_speed*(.4+weight)
		driver.speed=driver.velocity.dot(f)
		if collision_speed>3.2:
			other.speed*=.44
			other.wait=.87
		if driver.contact<=0. and collision_speed>6.:
			driver.health=maxf(0.,driver.health-collision_speed*weight*.82)
			driver.contact=.39
			game.bump(clampf(collision_speed*.016,.09,.69))
			if collision_speed>11. or other.code=="police":
				vandalism(1,game,"Choque con patrulla" if other.code=="police" else "Daños en la vía")
		driver.set_xz(p)

func vandalism(amount:int,game,reason:String):
	if crime_wait>0:return
	crime_wait=2.35
	level=clampi(level+amount,1,5)
	delay=5.
	escape=0.
	game.notify_user(reason+"  ·  Alerta "+str(level),"danger")
	game.sfx.play("alert")

func clear_search():
	for v in cops.duplicate():remove(v)
	level=0
	arrest=0.
	escape=0.
	delay=0.
	min_cop_distance=INF
	pursuit_time=0.

func _wanted(game,p,dt):
	crime_wait=maxf(0.,crime_wait-dt)
	if level==0:return
	pursuit_time+=dt
	police_spawn-=dt
	delay-=dt
	if cops.size()<mini(5,level+1) and police_spawn<=0.:
		for i in 45:
			if _add_ai(p,true,false):break
		police_spawn=1.4
	var aerial=game.vehicle!=null and game.vehicle.height>6.
	var stopped=game.vehicle==null or absf(game.vehicle.speed)<2.33
	if !aerial and min_cop_distance<6.36 and stopped:
		arrest+=dt
		if arrest>=3.3:
			game.revive(true)
			return
	else:arrest=maxf(0.,arrest-dt*1.27)
	if (aerial or min_cop_distance>55.+level*5.7) and delay<=0.:
		escape+=dt
		if escape>6.+level*2.7:
			clear_search()
			game.notify_user("Has despistado a las patrullas","good")
			game.sfx.play("reward")
	else:escape=maxf(0.,escape-dt*.4)

func step(game,dt:float):
	var p=game.focus2()
	tick+=dt
	scan-=dt
	if scan<=0:
		refresh(p)
		scan=.29
	_vehicles(game,p,dt)
	_pedestrians(game,p,dt)
	if game.vehicle:car_contact(game,game.vehicle)
	_wanted(game,p,dt)

func show_vehicles(dt,night):
	for v in nearby:
		v.animate(dt,night)
