extends SceneTree
## Measure the real articulated feet, not the targets sent to the IK solver.
var failures:=0
var checks:=0

func expect(ok:bool,what:String):
	checks+=1
	if !ok:
		failures+=1
		if failures<=14:printerr("FAIL: ",what)

func _initialize():
	call_deferred("start")

func stride_test(person,speed:float,duck:bool,scale_factor:float):
	person.body_scale=scale_factor
	person.scale=Vector3.ONE*scale_factor
	person.crouch=duck
	person.water=false
	person.phase=0.
	person.position=Vector3.ZERO
	var prev=[Vector3.ZERO,Vector3.ZERO]
	var contacts=[0,0]
	var high=[0.,0.]
	var slide=0.
	var strikes=0
	var min_y=1.
	var samples=0
	for frame in 360:
		var dt=1./120.
		person.position-=person.basis.z.normalized()*speed*dt
		person.pose(dt,speed)
		if person.footfall:strikes+=1
		var support=0
		for i in 2:
			var shoe=person.feet[i].global_transform
			var heel=shoe*Vector3(0,-.104,.097)
			var toe=shoe*Vector3(0,-.104,-.209)
			var y=minf(heel.y,toe.y)
			min_y=minf(min_y,y)
			high[i]=maxf(high[i],y)
			expect(shoe.is_finite() and person.shins[i].rotation.x<=.002,"No reversed knee or invalid transform")
			if y<.002*scale_factor and absf(heel.y-toe.y)<.00001:
				support+=1
				if contacts[i]>0:
					slide=maxf(slide,prev[i].distance_to(heel))
					samples+=1
				contacts[i]+=1
			else:contacts[i]=0
			prev[i]=heel
		if speed<1.88 or duck:expect(support>0,"A walking or idle person always has a planted foot")
	expect(samples>75,"Support measured for consecutive frames")
	expect(min_y>-.001,"Soles clear of pavement (%.6f m)"%min_y)
	expect(slide<.001,"Shoe slip during support (%.6f m at %.6f m/s)"%[slide,speed])
	if speed>0:
		expect(high[0]>.057 and high[1]>.057,"Swing clears the ground")
		expect(strikes>=5 and strikes<=18,"Contact-synchronized steps")
	else:expect(strikes==0 and high[0]<.002 and high[1]<.002,"Idle pose stays planted")
	print("Feet: ",speed," m/s · ",samples," contacts · max drift ",snappedf(slide*1000.,.001)," mm per frame · ",strikes," footfalls")

func start():
	var game=load("res://game/game.tscn").instantiate()
	game.testing=true
	root.add_child(game)
	await process_frame
	game.start_game(false)
	var a=game.hero
	for v in [0.,1.47,1.89,4.07,5.1,7.85]:
		stride_test(a,v,v==1.89,1.)
	stride_test(a,1.47,false,.917)
	stride_test(a,1.47,false,1.08)
	a.crouch=false
	a.body_scale=1.
	a.scale=Vector3.ONE
	for id in 16:
		a.dress(id)
		a.detail_at(27.)
		var key=id+(50 if id>=4 else 0)
		expect(a.distant==(id>=4) and a.head.mesh==a.skins[key+200],"Distant pedestrian "+str(id))
		if id>=4:
			expect(a.skins[key+200].surface_get_array_len(0)<a.skins[id+200].surface_get_array_len(0),"Distant face uses fewer vertices")
			a.detail_at(21.)
			expect(a.distant,"No distance flicker")
		a.detail_at(16.)
		expect(!a.distant and a.head.mesh==a.skins[id+200],"Restored close detail")
		for state in ["jump","bike","moto","swim","idle"]:
			a.water=state=="swim"
			a.pose(.017,4.2 if state!="idle" else 0.,state=="jump",state if state in ["moto","bike"] else "")
			expect(a.feet[0].global_transform.is_finite() and a.head.global_transform.is_finite(),str(id)+" "+state+" pose")
			expect(a.shadow.visible==(state in ["jump","idle"]),"Shadow "+state)
			expect(a.pelvis.mesh and a.arms[0].mesh and a.shins[0].mesh and a.head.mesh,"Missing mesh group")
	a.dress(0)
	var group={}
	for i in 11:
		var walker=game.traffic._make_ped(Vector2(3510.+i,3135.))
		expect(!group.has(walker.costume),"Prefer an outfit not yet used by a nearby pedestrian")
		group[walker.costume]=true
	game.sfx.shutdown()
	game.queue_free()
	await process_frame
	print("MOTION ",checks," checks, ",failures," failures")
	quit(1 if failures>0 else 0)
