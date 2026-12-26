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
	["Catedral de la Magdalena",Vector2(101.,80.),Vector3(101.,1.61,80.),Vector3(142.,23.4,72.),62.,16.16],
	["Hospitalillo de San José",Vector2(45,-176),Vector3(45,1.71,-176),Vector3(40,5.25,-166.7),60.,9.1],
	["Teatro García Lorca",Vector2(-123,-578),Vector3(-123,1.73,-578),Vector3(-101,10,-590),59.,11.5],
	["Getafe Central",Vector2(-213,-564.4),Vector3(-213,1.62,-564.4),Vector3(-246,4,-577),52.,10.23],
	["Campus de Getafe",Vector2(408.5,-1156.03),Vector3(408.5,1.66,-1156.03),Vector3(449,6.41,-1187),48.,11.05],
	["Estación de Las Margaritas",Vector2(352,-2016.2),Vector3(352,1.87,-2016.2),Vector3(312,3.59,-2025.9),51.,9.67],
	["El Bercial",Vector2(-483.86,-2182.34),Vector3(-480.43,1.74,-2182.45),Vector3(-462.6,4.35,-2216),55.,9.16],
	["Coliseum",Vector2(1285.2,-2255.04),Vector3(1268,162,-2182),Vector3(1363,5,-2335),54.,16.8],
	["Estación de El Casar",Vector2(1774.8,-1573.4),Vector3(1791.02,1.89,-1568.51),Vector3(1784.24,2.79,-1555.34),47.,8.35],
	["Los Molinos",Vector2(2450.1,-1547.2),Vector3(2450.1,2.4,-1547.2),Vector3(2510,3.9,-1547),54.,11.1],
	["Plaza de Toros",Vector2(1634.2,-1084.1),Vector3(1592,76,-1045),Vector3(1632,4,-1128),54.,16.2],
	["Ermita de San Isidro",Vector2(-219.8,404.4),Vector3(-220.23,1.82,404.11),Vector3(-225.72,3.9,418.21),42.5,10.3],
	["Conservatorio · Sector III",Vector2(-1028,1079),Vector3(-1031.21,2.11,1073.44),Vector3(-996,5.63,1067),47.,16.7],
	["Biblioteca Jorge L. Borges",Vector2(-1050,1041),Vector3(-1050,1.72,1041),Vector3(-1074,5.1,1014),47.,11.24],
	["Los Lagos · La Alhóndiga",Vector2(-999,44),Vector3(-1030,112,142),Vector3(-1033,4,-16),58.,9.81],
	["Hospital Universitario",Vector2(-882.18,-841.27),Vector3(-862,14.26,-766),Vector3(-945,11,-875),47.,11.58],
	["Polígono de San Marcos",Vector2(2755.51,710.2),Vector3(2755.51,2.1,710.2),Vector3(2781,3,711),55.,9.13],
	["Aeroclub",Vector2(674,1245),Vector3(893,53,1102),Vector3(661,1,1494),41.,9.28],
	["Parroquia de Perales",Vector2(6371.16,-2154.31),Vector3(6371.16,1.76,-2154.31),Vector3(6353,5.48,-2164.1),46.,10.4],
	["Caserío de Perales",Vector2(7623,-1513),Vector3(7623,2.05,-1513),Vector3(7649,13.41,-1542.7),45.,15.4],
	["Patio del Hospitalillo",Vector2(38,-153),Vector3(38,1.67,-153),Vector3(46,3.8,-142),62.,12.5],
	["Río Manzanares",Vector2(6256.58,-2494.03),Vector3(6356,88,-2363),Vector3(6270,0,-2502),51.,14.1],
	["Chapitel de la Magdalena",Vector2(113.8,84.6),Vector3(112.,38.,82.5),Vector3(141.3,44.,72.3),54.,16.4],
	["Escuelas Pías",Vector2(2.,-251.35),Vector3(2.,1.64,-251.35),Vector3(-28.,11.73,-259.37),53.,10.5],
	["La Cibelina",Vector2(168.2,-458.8),Vector3(168.2,1.9,-458.8),Vector3(174.57,2.,-465.8),44.,12.11],
	["Plaza de las Eras",Vector2(469.,-268.4),Vector3(469.,1.68,-268.4),Vector3(460.,2.74,-299.),61.,14.73],
	["Fuente de las Eras",Vector2(465.,-203.),Vector3(465.,1.8,-203.),Vector3(474.51,2.3,-195.),55.,11.16],
	["Recinto Ferial de El Bercial",Vector2(-345.5,-2041.),Vector3(-345.5,1.7,-2041.),Vector3(-315.,3.49,-2057.),57.,13.18],
	["Fuente de San Isidro",Vector2(-231.,449.7),Vector3(-231.,1.65,449.7),Vector3(-235.6,1.61,441.3),59.,12.5],
	["Fuente de la Afición",Vector2(1253.,-2008.2),Vector3(1236.,18.,-1986.),Vector3(1265.6,.64,-2017.),48.,11.81],
	["Avión de Perales del Río",Vector2(6748.9,-2059.1),Vector3(6748.9,1.66,-2059.1),Vector3(6770.7,5.6,-2076.7),42.,11.37],
	["Monumento al Saeta",Vector2(286.5,350.9),Vector3(286.5,1.78,350.9),Vector3(299.4,4.2,340.1),42.,16.8],
	["Pórtico de Getafe",Vector2(1971.9,-1417.),Vector3(1971.9,1.66,-1417.),Vector3(1976.5,5.,-1436.34),54.,11.31],
	["Plaza de Buenavista",Vector2(-1931.7,442.31),Vector3(-1931.7,1.52,442.31),Vector3(-1948.,3.,432.),54.,16.25],
	["Centro Comercial El Carmen · Perales del Río",Vector2(5842.58,-2117.06),Vector3(5830.68,1.8,-2128.29),Vector3(5849.15,4.33,-2118.51),52.31,15.87],
	["Galería de El Carmen",Vector2(5881.89,-2092.94),Vector3(5880.05,6.53,-2135.81),Vector3(5878.39,3.98,-2117.8),65,12.41],
	["Centro de Salud Perales del Río",Vector2(6212.71,-2115.35),Vector3(6213.28,1.94,-2099.09),Vector3(6217.4,3.8,-2121.8),52.31,15.47],
	["Centro Cultural Julián Marías",Vector2(6261.57,-1926.92),Vector3(6255.18,1.71,-1916.94),Vector3(6270.6,3.71,-1924.7),53,16.11],
	["Centro de Salud El Bercial",Vector2(-651.9,-2314.54),Vector3(-654.72,1.8,-2300.54),Vector3(-646.74,4.05,-2317.47),50.8,15.71],
	["Centro de Salud Getafe Norte",Vector2(1243.63,-1932.97),Vector3(1239.52,1.67,-1922.11),Vector3(1247.65,3.39,-1941.02),52,14.21],
	["Centro Cívico Getafe Norte",Vector2(1255.92,-1908.9),Vector3(1248.71,1.8,-1898.32),Vector3(1259.7,6.47,-1913.8),54.49,15.28],
	["Centro de Salud Sector III",Vector2(-1521.56,919.85),Vector3(-1510.3,2.1,900.11),Vector3(-1520.4,4.57,922),51,10.15],
	["Centro de Salud El Greco",Vector2(-521.72,696.33),Vector3(-536.48,1.83,706.45),Vector3(-518,4.18,693.47),47,14.61],
	["Centro de Salud Juan de la Cierva",Vector2(466.96,-100.56),Vector3(454,1.73,-94.5),Vector3(464.41,4.76,-102.81),60,13.37],
	["Centro de Salud Las Ciudades",Vector2(1472.14,-1060.29),Vector3(1481.82,1.84,-1047.64),Vector3(1467.27,3.94,-1064.7),44,10.85],
	["Centro de Salud Sánchez Morate",Vector2(705.3,-955.61),Vector3(717.16,1.8,-964.59),Vector3(703.91,4.44,-953.7),53.33,9.26],
	["Centro de Especialidades Los Ángeles",Vector2(1180.2,-541.34),Vector3(1165.76,1.8,-525.53),Vector3(1180,5.1,-548.1),45.72,14.75],
	["Centro Cívico La Alhóndiga",Vector2(-578.52,195.84),Vector3(-590.11,1.69,193.8),Vector3(-576.5,4.85,195.5),56,16.12],
	["Centro de Salud Las Margaritas",Vector2(88.09,-1322.67),Vector3(108.63,1.8,-1305.81),Vector3(101.5,4.2,-1324.81),51,12.51],
	["Lazo Azul · Victoria Kent",Vector2(361.84,-1667.34),Vector3(346.37,1.81,-1654.5),Vector3(364.31,11.23,-1688.44),45,14.23],
	["Obelisco de la plaza Victoria Kent",Vector2(415.59,-1551.36),Vector3(405.23,1.7,-1542.43),Vector3(411.7,6.42,-1562.1),49,15.17],
	["Pasarela de Estudiantes",Vector2(-640.4,290.1),Vector3(-648.2,1.78,316.88),Vector3(-664.6,4.52,291.89),51,15.35],
	["Pasarela de La Alhóndiga",Vector2(-765.6,-138.3),Vector3(-740.84,1.85,-175.74),Vector3(-735.48,4.1,-140.04),49,10.45],
	["Pasarela de El Greco",Vector2(-625.5,611.8),Vector3(-607.81,1.68,635.8),Vector3(-603.44,4.02,607.81),50,15.44],
	["Pasarela de Los Molinos norte",Vector2(1847.4,-1785.2),Vector3(1797.89,2.1,-1791.46),Vector3(1808.82,8.13,-1829.78),48,11.72],
	["Pasarela del Parque de Andalucía",Vector2(1822.8,-955.3),Vector3(1857.22,3.15,-948.59),Vector3(1879.38,8.14,-997.2),47.75,10.8],
	["Pasarela de El Bercial",Vector2(102.9,-2188.4),Vector3(151.42,2.76,-2169.79),Vector3(166.78,4.12,-2206.49),52,14.26],
	["Pasarela de Los Olivos",Vector2(3303,-687.2),Vector3(3338.78,1.98,-707.11),Vector3(3324.37,3.95,-674.3),47,9.78],
	["Pasarela de la calle Leganés",Vector2(-824.9,-952.2),Vector3(-846.12,1.87,-991.83),Vector3(-824.87,4.13,-976.62),55,16.75],
	["Acceso al aeroclub",Vector2(771,540),Vector3(770.36,2.1,531.45),Vector3(771.46,2.63,560.83),53,10.15],
	["Paseo de Los Lagos",Vector2(-908.3,128.54),Vector3(-923.03,1.77,140.55),Vector3(-906.2,1.79,128.19),53,16.5],
	["El Carmen · Planta baja",Vector2(5875.48,-2124.3),Vector3(5881.86,1.75,-2093.96),Vector3(5874.4,4.73,-2128.16),56,12.41],
	["Plaza de América",Vector2(1035.18,-1174.52),Vector3(1004.2,28.8,-1164.8),Vector3(1030.5,1.23,-1197.9),46,15.48],
	["Plaza Fuente de Goya",Vector2(949.2,-2231.1),Vector3(930.1,41.72,-2208.4),Vector3(951.4,2.4,-2259),48,11.44]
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
