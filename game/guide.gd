extends RefCounted
## Made in-engine. Each row has a safe, walkable stop and a separate camera
## position. Aerial postcards never put the player in the air or inside a mesh.
## Columns: name, stop in map metres, eye, aim, vertical field of view, thumbnail hour.
const VIEWS=[
	["Cerro de los Ángeles",Vector2(3933,-449),Vector3(3928.89,48.38,-448.88),Vector3(3969,67.7,-348.6),35.9,17.13],
	["Ermita de los Ángeles",Vector2(3937.61,-517.45),Vector3(3937.61,48.23,-517.45),Vector3(3980,56.1,-529.5),51.,16.67],
	["Monumento antiguo",Vector2(3920.48,-481.82),Vector3(3920.48,48.21,-481.82),Vector3(3898,51,-526),38.,11.2],
	["Pinar del Cerro",Vector2(3973.2,-451.6),Vector3(4019,161.2,-177),Vector3(3948,50.22,-411),54.,9.63],
	["Plaza de la Constitución",Vector2(-68.4,-46.8),Vector3(-68.4,1.56,-46.8),Vector3(-105,12,-74),54.,9.85],
	["Calle Madrid",Vector2(-48,-111),Vector3(-48,1.61,-111),Vector3(-17,3.7,-159),55.,11.1],
	["Catedral de la Magdalena",Vector2(106,77),Vector3(106,2.05,77),Vector3(139,19.34,81),67.,16.1],
	["Hospitalillo de San José",Vector2(45,-176),Vector3(45,1.71,-176),Vector3(40,5.25,-166.7),60.,9.1],
	["Teatro García Lorca",Vector2(-123,-578),Vector3(-123,1.73,-578),Vector3(-101,10,-590),59.,11.5],
	["Getafe Central",Vector2(-213,-564.4),Vector3(-213,1.62,-564.4),Vector3(-246,4,-577),52.,10.23],
	["Campus de Getafe",Vector2(408.5,-1156.03),Vector3(408.5,1.66,-1156.03),Vector3(449,6.41,-1187),48.,11.05],
	["Estación de Las Margaritas",Vector2(352,-2016.2),Vector3(352,1.87,-2016.2),Vector3(312,3.59,-2025.9),51.,9.67],
	["El Bercial",Vector2(-483.86,-2182.34),Vector3(-483.86,1.7,-2182.34),Vector3(-462,3,-2216),56.,9.16],
	["Coliseum",Vector2(1285.2,-2255.04),Vector3(1268,162,-2182),Vector3(1363,5,-2335),54.,16.8],
	["Estación de El Casar",Vector2(1774.8,-1573.4),Vector3(1774.8,2.26,-1573.4),Vector3(1786,3.65,-1544),54.,8.35],
	["Los Molinos",Vector2(2450.1,-1547.2),Vector3(2450.1,2.4,-1547.2),Vector3(2510,3.9,-1547),54.,11.1],
	["Plaza de Toros",Vector2(1634.2,-1084.1),Vector3(1592,76,-1045),Vector3(1632,4,-1128),54.,16.2],
	["Ermita de San Isidro",Vector2(-219.8,404.4),Vector3(-219.8,1.8,404.4),Vector3(-228,3.8,423),41.,10.3],
	["Conservatorio · Sector III",Vector2(-1028,1079),Vector3(-1028,1.71,1085),Vector3(-996,6.9,1067),48.,16.7],
	["Biblioteca Jorge L. Borges",Vector2(-1050,1041),Vector3(-1050,1.72,1041),Vector3(-1074,5.1,1014),47.,11.24],
	["Los Lagos · La Alhóndiga",Vector2(-999,44),Vector3(-1030,112,142),Vector3(-1033,4,-16),58.,9.81],
	["Hospital Universitario",Vector2(-882.18,-841.27),Vector3(-862,14.26,-766),Vector3(-945,11,-875),47.,11.58],
	["Polígono de San Marcos",Vector2(2755.51,710.2),Vector3(2755.51,2.1,710.2),Vector3(2781,3,711),55.,9.13],
	["Aeroclub",Vector2(674,1245),Vector3(893,53,1102),Vector3(661,1,1494),41.,9.28],
	["Parroquia de Perales",Vector2(6371.16,-2154.31),Vector3(6371.16,1.76,-2154.31),Vector3(6353,5.48,-2164.1),46.,10.4],
	["Caserío de Perales",Vector2(7623,-1513),Vector3(7623,2.05,-1513),Vector3(7649,13.41,-1542.7),45.,15.4],
	["Patio del Hospitalillo",Vector2(38,-153),Vector3(38,1.67,-153),Vector3(46,3.8,-142),62.,12.5],
	["Río Manzanares",Vector2(6256.58,-2494.03),Vector3(6356,88,-2363),Vector3(6270,0,-2502),51.,14.1]
]
const TILE=Vector2i(320,180)
const COLUMNS=5
const SHEET="res://assets/postales.jpg"

static func nearest(p:Vector2,radius:float)->int:
	var best=radius*radius
	var found=-1
	for i in VIEWS.size():
		var d=p.distance_squared_to(VIEWS[i][1])
		if d<best:
			found=i
			best=d
	return found

static func thumbnail(i:int)->Rect2i:
	return Rect2i(Vector2i(i%COLUMNS,floori(float(i)/COLUMNS))*TILE,TILE)
