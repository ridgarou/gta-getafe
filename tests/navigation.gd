extends SceneTree
## Exercise local search, projection, one-way paths, crossings and traffic timing.
var checks=0
var failures=0

func expect(ok:bool,what:String):
	checks+=1
	if !ok:
		failures+=1
		printerr("FAIL: ",what)

func _initialize():
	call_deferred("start")

func start():
	var game=load("res://game/game.tscn").instantiate()
	game.testing=true
	root.add_child(game)
	await process_frame
	game.start_game(false)
	var nav=game.nav
	var ui=game.ui
	game.set_state("map")
	var chart=ui.chart
	expect(chart.center.is_equal_approx(game.focus2()),"Map follows player at open")
	var p=Vector2(411.22,238.4)
	var origin=chart.unproject(p)
	chart.zoom_in(2.14,p)
	expect(origin.distance_to(chart.unproject(p))<.005,"Fixed zoom anchor")
	for zoom in [1.,9.,24.,67.,chart.MAX_ZOOM]:
		chart.zoom=zoom
		chart.update_view()
		for place in game.Guide.VIEWS:
			var spot=place[1]
			expect(spot.distance_to(chart.unproject(chart.project(spot)))<.009,place[0]+" projection")
	var layer=chart.layer
	layer._index_tiles()
	expect(layer.index_tiles.size()==84,"Full-resolution PNOA tile headers")
	var perales=Vector2(6364,-1991)
	expect(layer.index_tiles.any(func(tile):return tile[0].has_point(perales) and tile[1]==2048),"Perales is covered at full zoom")
	expect(layer.index_tiles.any(func(tile):return tile[0].has_point(perales) and tile[1]==1024),"Perales has an extra neighbourhood close-up")
	for place in [40,42,45,46,48,55,60,67,68,69]:
		var here=game.Guide.VIEWS[place][1]
		expect(layer.index_tiles.any(func(tile):return tile[0].has_point(here) and tile[0].size.x/tile[1]<.335),"Detailed view of "+str(place))
	layer._index_details()
	expect(layer.mapped and layer.parks.size()>39,"Park and square labels")
	expect(layer.features.size()>6100,"Foreground map data")
	var index=0
	for p0 in nav.data.crossings:
		if index%29==0:
			var p1=nav.vec(p0)
			var rows=layer._nearby(Rect2(p1-Vector2.ONE*10,Vector2.ONE*20))
			expect(rows.any(func(e):return e[0]=="zebra" and e[1].distance_to(p1)<.01),"Crossing in close-up map")
		index+=1
	chart.frame_city()
	expect(chart.zoom==1. and chart.center.is_equal_approx(nav.bounds.get_center()),"Municipal extent")
	chart.follow_player()
	expect(chart.center.is_equal_approx(game.focus2()),"Recenter")
	ui._begin_search()
	for term in ["PERALES DEL RIO","sector3","el bercial","avenida de españa","campo","calle madrid","magdalena","cerro de los angeles","Pías","CIBELINA","parque de la alhóndiga","parque central del bercial","parque de andalucia"]:
		ui._search_text(term)
		expect(!ui.search_rows.is_empty(),"Search "+term)
	for pair in [["Perales Rio","Perales del Río"],["Túnel de Perales Río","Túnel de Perales Río"],["Cerro Angeles","Cerro de los Ángeles"],["Sector III","Sector 3"],
		["El Carmen",game.Guide.VIEWS[40][0]],["CC Perales",game.Guide.VIEWS[40][0]],
		["El Carmen planta alta",game.Guide.VIEWS[41][0]],["planta baja",game.Guide.VIEWS[67][0]],
		["CS Perales",game.Guide.VIEWS[42][0]],["C.S. El Bercial",game.Guide.VIEWS[44][0]],
		["Julián Marías",game.Guide.VIEWS[43][0]],["Lazo Azul",game.Guide.VIEWS[55][0]],
		["pasarela los molinos",game.Guide.VIEWS[60][0]]]:
		ui._search_text(pair[0])
		expect(!ui.search_rows.is_empty() and ui.search_rows[0][0]==pair[1],"Rank "+pair[0])
	ui._search_text("qxyzvvvvvvvv")
	expect(ui.search_rows.is_empty(),"Empty result")
	ui._search_text("")
	for letter in "calle madrid":
		var key=InputEventKey.new()
		key.pressed=true
		key.unicode=letter.unicode_at(0)
		key.keycode=letter.to_upper().unicode_at(0)
		expect(ui.search_key(key),"Keys consumed while typing")
	expect(ui.searching and ui.search_query=="calle madrid" and game.state=="map","Map shortcuts do not fire while typing")
	var enter=InputEventKey.new()
	enter.pressed=true
	enter.keycode=KEY_ENTER
	ui.search_key(enter)
	expect(!ui.searching and chart.selected_name=="Calle Madrid","Select via Enter")
	expect(game.route.size()>1 and game.waypoint==chart.selected_point,"Selection sets personal GPS")
	ui._begin_search()
	enter.keycode=KEY_ESCAPE
	ui.search_key(enter)
	expect(!ui.searching and game.state=="map","Escape cancels query")
	print("Gazetteer contains ",ui.directory.entries.size()," places and roads")
	expect(ui.directory.entries.size()>600,"Gazetteer coverage")
	var pairs=0
	var loops=0
	for e in nav.data.edges:
		if e[5]!=1:continue
		pairs+=1
		expect(nav.drive_star.are_points_connected(e[0],e[1],false),"Legal direction reachable")
		expect(!nav.drive_star.are_points_connected(e[1],e[0],false),"No reverse connection")
		if e[6]!=1 or loops>=5:continue
		var m=nav.nodes[e[0]]
		var n=nav.nodes[e[1]]
		if m.distance_to(n)<12.:continue
		var from=m.lerp(n,.81)
		var to=m.lerp(n,.19)
		var path=nav.path(from,to,false,true)
		if path.size()<4:continue
		loops+=1
		expect((path[1]-from).dot(n-m)>0,"Roundabout starts in legal direction")
		expect(nav.route_length(path)>nav.route_length(nav.path(from,to)),"Walking can cross a one-way edge")
	expect(pairs>1000 and loops>=4,"Test street and roundabout sample")
	expect(nav.drive_star.get_point_count()==nav.nodes.size(),"Remove temporary GPS points")
	for pair in [[0.,0,0],[12.9,0,0],[13.,0,1],[15.,0,2],[15.9,1,2],[16.,1,0],[30.,1,1],[31.,1,2],[32.,0,0]]:
		expect(nav.light_state(pair[0],pair[1])==pair[2],"Lamp timing "+str(pair))
	expect(nav.data.signals.size()>=120 and nav.data.crossings.size()>=1800,"Mapped crossings")
	var brakes=0
	for signal_row in nav.data.signals:
		var a=int(signal_row[0])
		var b=int(signal_row[1])
		var at=Vector2(signal_row[2],signal_row[3])
		expect(nav.lanes.has(Vector2i(a,b)),"Signal on a road")
		var lane=nav.lanes[Vector2i(a,b)]
		expect(lane[5]==0 or lane[0]==a,"Signal faces incoming traffic")
		var v=nav.direction(a,b)
		if at.distance_to(nav.nodes[a])<7. or at.distance_to(nav.nodes[b])<5.:continue
		var red_time=17. if signal_row[4]==0 else 1.
		var stopped=at-v*4.9+nav.lane(a,b)
		var red=nav.signal_limit(a,b,a,stopped,2.,0.,red_time)
		var green=nav.signal_limit(a,b,a,stopped,2.,0.,red_time+16.)
		expect(red==0. and green>0.,"Stopped at red, resumed at green")
		brakes+=1
	expect(brakes>15,"Red light samples")
	var hint=nav.next_turn(PackedVector2Array([Vector2(0,0),Vector2(0,-29),Vector2(21,-29),Vector2(37,-29)]))
	expect(!hint.is_empty() and hint.angle>0. and is_equal_approx(hint.distance,29.),"Right turn and distance")
	print("One-way links ",pairs," · roundabouts ",loops," · tested stop lines ",brakes)
	var traffic=game.traffic
	expect(nav.data.parking.size()>3000,"Curb parking across Getafe")
	var bay=nav.data.parking[0]
	var nearby=Vector2(bay[1]+13.,bay[2])
	traffic.refresh(nearby,true)
	expect(!traffic.curb_live.is_empty() and traffic.curb_live.size()<=33,"Local vehicles streamed")
	if !traffic.curb_live.is_empty():
		var chosen=traffic.curb_live.keys()[0]
		var vehicle=traffic.curb_live[chosen]
		expect(vehicle.role=="park" and vehicle.curb_index==chosen,"Bay points to an available car")
		expect(!traffic.take(vehicle) and vehicle.role=="driver","Can drive a parked car")
		traffic.leave(vehicle)
		var taken_from=vehicle.flat()
		vehicle.set_xz(taken_from+Vector2(9.,11.))
		traffic.refresh(nearby+Vector2(2000.,1000.),true)
		expect(vehicle in traffic.all and vehicle.role=="park","A used car stays after leaving")
		traffic.refresh(nearby,true)
		expect(chosen in traffic.used_curb and !traffic.curb_live.has(chosen),"No respawning at the same spot")
		for v in traffic.curb_live.values():
			expect(nav.free_site(v.flat(),v.planar_radius) and v.flat().distance_to(taken_from)>6.,"Clear curb bay")
	game.sfx.shutdown()
	game.queue_free()
	await process_frame
	print("NAVIGATION ",checks," checks, ",failures," failures")
	quit(1 if failures>0 else 0)
