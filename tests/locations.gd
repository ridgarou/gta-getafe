extends SceneTree
## Fixed photo spots for visual map regression, using the running game.
const SPOTS={
	"plaza":[[-68.4,1.56,-46.8],[-105.,12.,-74.],54.,9.85],
	"reloj":[[-81.7,2.1,-38.9],[-118.,13.,-75.],51.,10.4],
	"central":[[-240.,2.25,-532.6],[-248.,6.,-583.],53.,10.4],
	"apeadero":[[-213.,1.62,-564.4],[-246.,4.,-577.],52.,10.23],
	"andén":[[352.,1.87,-2016.2],[312.,3.59,-2025.9],51.,9.67],
	"metro":[[1089.35,1.67,-2164.54],[1075.,3.32,-2178.],54.,9.55],
	"elcasar":[[1774.8,2.26,-1573.4],[1786.,3.65,-1544.],54.,8.35],
	"estacion":[[139.,1.59,-2704.1],[100.,4.18,-2731.],52.,10.3],
	"campus":[[408.5,1.66,-1156.03],[449.,6.41,-1187.],48.,11.05],
	"aulario":[[442.8,1.91,-1161.1],[446.82,6.31,-1184.37],50.,11.96],
	"uc3m":[[325.,1.93,-1222.1],[346.,3.91,-1209.23],51.,15.67],
	"lagos":[[-1030.,112.,142.],[-1033.,4.,-16.],58.,9.81],
	"parque":[[-999.,1.72,44.],[-937.,2.24,22.],54.,16.22],
	"madrid":[[-48.,1.61,-111.],[-17.,3.7,-159.],55.,11.1],
	"ayuntamiento":[[-52.,23.5,-31.],[-107.,8.,-78.],46.,10.9],
	"coliseum":[[1268.,162.,-2182.],[1363.,5.,-2335.],54.,16.8],
	"cesped":[[1326.,3.3,-2318.],[1438.,11.1,-2341.],57.,13.24],
	"campo":[[1371.,172.,-2304.],[1364.,5.,-2335.],65.,12.4],
	"entrada":[[1285.2,2.,-2255.04],[1303.,6.1,-2259.],55.,16.6],
	"coso":[[1592.,76.,-1045.],[1632.,4.,-1128.],54.,16.2],
	"magdalena":[[96.,3.1,97.],[140.,19.2,81.],56.,16.1],
	"catedral":[[106.,2.05,77.],[139.,19.34,81.],67.,16.1],
	"abside":[[205.1,2.1,95.3],[187.,8.42,75.],54.,9.85],
	"caserio":[[7623.,2.05,-1513.],[7649.,13.41,-1542.7],45.,15.4],
	"parroquia":[[6371.16,1.76,-2154.31],[6353.,5.48,-2164.1],46.,10.4],
	"perales":[[6191.,72.,-1971.],[6354.,5.,-2139.],54.,10.25],
	"sector3":[[-1422.8,1.8,1392.82],[-1401.,2.,1418.],59.,16.03],
	"bercial":[[-483.86,1.7,-2182.34],[-462.,3.,-2216.],56.,9.16],
	"norte":[[1187.28,1.9,-1912.83],[1187.,3.,-1963.],56.,10.1],
	"cerro":[[3928.89,48.38,-448.88],[3969.,67.7,-348.6],35.9,17.13],
	"mirador":[[3922.78,49.12,-477.37],[3969.,72.7,-348.6],27.,16.84],
	"santuario":[[3939.8,49.1,-421.02],[3969.,68.,-348.6],49.,10.12],
	"pinar":[[4019.,161.2,-177.],[3948.,50.22,-411.],54.,9.63],
	"alto":[[3785.,172.,-412.],[3945.,59.,-425.],55.,16.63],
	"ermita":[[3937.61,48.23,-517.45],[3980.,56.1,-529.5],51.,16.67],
	"antiguo":[[3920.48,48.21,-481.82],[3898.,51.,-526.],38.,11.2],
	"carretera":[[3574.08,7.37,-383.69],[3669.,15.4,-394.],48.,16.51],
	"base":[[893.,53.,1102.],[661.,1.,1494.],41.,9.28],
	"molinos":[[2450.1,2.4,-1547.2],[2510.,3.9,-1547.],54.,11.1],
	"universidad":[[352.,1.7,-1545.],[359.,4.,-1610.],58.,9.82],
	"sanmarcos":[[2755.51,2.1,710.2],[2781.,3.,711.],55.,9.13],
	"furia":[[-73.65,1.06,-66.49],[-78.55,1.03,-61.32],32.,10.55],
	"perfil":[[-72.93,1.28,-59.2],[-78.55,1.03,-61.32],32.,10.75],
	"trasera":[[-79.8,1.09,-55.65],[-78.5,.84,-61.45],33.,12.7],
	"trasera2":[[-74.89,1.15,-56.69],[-78.41,.84,-61.44],31.,9.85],
	"alex":[[-73.04,1.31,-61.8],[-75.86,1.21,-60.37],35.,10.22],
	"paseo":[[-74.7,1.84,-56.2],[-84.4,2.6,-71.8],48.,10.27]
}

func _initialize():
	call_deferred("start")

func start():
	var args=OS.get_cmdline_user_args()
	if args.is_empty():quit(2);return
	var target=args[0]
	var subset=args.slice(1)
	DirAccess.make_dir_recursive_absolute(target)
	var game=load("res://game/game.tscn").instantiate()
	game.testing=true
	root.add_child(game)
	await process_frame
	game.hero.position=Vector3(game.START.x,game.nav.ground(game.START),game.START.y)
	game.hero.rotation.y=-1.42
	game.ui.visible=false
	game.effects.visible=false
	game.city.quality(2)
	root.msaa_3d=Viewport.MSAA_4X
	var failures=0
	for key in SPOTS:
		if subset and not subset.has(key):continue
		var spot=SPOTS[key]
		var eye=Vector3(spot[0][0],spot[0][1],spot[0][2])
		var pos=Vector3(spot[1][0],spot[1][1],spot[1][2])
		game.city.update_detail(eye)
		game.city.update_sun(spot[3],12.)
		game.traffic.refresh(Vector2(eye.x,eye.z),true)
		game.traffic.show_vehicles(.1,game.city.night)
		game.camera.look_at_from_position(eye,pos)
		game.camera.fov=spot[2]
		for i in 2:await RenderingServer.frame_post_draw
		var buffer=root.get_texture().get_image()
		if buffer.save_png(target.path_join(key+".png"))!=OK:failures+=1
		print("capture ",key," ",buffer.get_size())
	game.sfx.shutdown()
	game.queue_free()
	await process_frame
	quit(1 if failures>0 else 0)
