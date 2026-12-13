extends SceneTree
# Exercise scene shutdown while engine, music and ambience are all playing.
var game
func _initialize():
	call_deferred("start")
func start():
	game=load("res://game/game.tscn").instantiate()
	game.testing=true
	root.add_child(game)
	await process_frame
	game.start_game(false)
	game.interact_vehicle()
	for i in 6:
		game.simulate(1./60.,Vector2(0,1),false,false,0.,false)
		game.render_frame(.04)
		await process_frame
	game.quit_game()
