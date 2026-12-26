# Estado de Getafe · Kilómetro 13

## Qué hay en la rama principal

La versión 0.5 incorpora una galería comercial transitable en Perales, diez centros sanitarios, tres edificios culturales, ocho pasarelas, 148 isletas adicionales y nuevos cerramientos. Conserva Vista 3D, los trece puestos de conducción y los pasos de peatones interactivos. La aventura de Radio 13 tiene 11 capítulos, 11 actividades, 32 zonas, 32 casetes, 20 tipos de vehículo y 70 postales. El juego incluye el Cerro de los Ángeles, Perales del Río, los polígonos y una recreación ficticia del aeroclub. El recorrido **J → A pie de calle** enlaza nueve lugares desde Getafe Central hasta la plaza de las Eras. **M → B** busca entre 1.318 entradas de calles y lugares. **V** en el mapa permite recorrer el escenario sin viajar. Tanto el plano como la vista a pie de calle funcionan sin conexión.

[Última descarga publicada](https://github.com/ridgarou/gta-getafe/releases/latest) · [Pruebas de Windows](https://github.com/ridgarou/gta-getafe/actions/workflows/windows.yml) · [Repetir una compilación](COMPILACION.md) · [Referencias visuales](REFERENCIAS.md)

## Localizar un cambio

| Objetivo | Código y datos | Prueba principal |
| --- | --- | --- |
| Arranque, controles, pausa, partida y foto | `game/game.gd`, `game/interface.gd`, `game/hud.gd` | `save.gd`, `screenshots.gd`, `tools/smoke.py` |
| Red, mapa, buscador y GPS | `game/navigation.gd`, `game/chart.gd`, `game/cartography.gd`, `game/map_search.gd`, `tools/streets.py` | `navigation.gd` y `atlas.py` |
| Vista 3D y detalle del plano | `game/street_view.gd`, `game/site_tour.gd`, `tools/map_details.py`, `world/detail.json` | `panorama.gd`, `navigation.gd` y `atlas.py` |
| Actividades, personajes y tráfico | `game/missions.gd`, `game/actor.gd`, `game/traffic.gd`, `game/crosswalks.gd`, `tools/people.py` | `gameplay.gd`, `commute.gd`, `walkthrough.gd`, `motion.gd` y `crossings.gd` |
| Cabinas y cámaras | `game/cockpit.gd`, `game/camera_rig.gd`, `tools/cockpit.py`, `world/instruments.gdshader`, `world/windscreen.gdshader`, `world/rearview.gdshader` | `driver.gd` y `screenshots.gd` |
| Coches, aeronaves y lancha | `game/fleet.gd`, `game/vehicle.gd`, `tools/fleet.py`, `tools/bodywork.py`, `world/vehicle.gdshader` | `world_check.gd` y `gameplay.gd` |
| Edificios y fachadas | `tools/skyline.py`, `tools/architecture.py`, `tools/fronts.py`, `tools/residential.py` | `world_check.gd`, `locations.gd` |
| Lugares, calles y plazas | `tools/paseo.py`, `tools/plazas.py`, `tools/chapitel.py`, `tools/barrios.py`, `tools/crossings.py`, `tools/parking.py` | `locations.gd`, `cerro.gd` |
| Renderizado y materiales | `world/city.gd`, `world/city.gdshader`, `tools/mesh.py`, `tools/props.py` | `locations.gd` y `screenshots.gd` |
| Centros y galería | `tools/galeria.py`, `tools/facilities.py`, `tools/architecture.py` | `streets.gd`, `gameplay.gd` y `save.gd` |
| Muros, tráfico y puentes | `tools/decks.py`, `tools/footbridges.py`, `tools/glorietas.py`, `tools/boundaries.py`, `game/navigation.gd` | `streets.gd`, `world_check.gd` |
| Ortofotos de detalle | `tools/zoom_map.py`, `world/zoom.k13`, `tools/data/zoom.sha256`, `game/cartography.gd` | `navigation.gd`, `atlas.py` |
| Destinos y fichas del mapa | `game/guide.gd`, `tests/postcards.gd` y `assets/postales.jpg` | `guide.gd`, `atlas.py` |

Las pruebas se encuentran en [tests](../tests/). Las mallas se generan fuera de Godot. El archivo `city.k13` almacena sectores, `props.k13` contiene modelos compartidos y `placements.k13` indica sus transformaciones. `fleet.k13` y `people.k13` contienen modelos móviles. `K13Z` utiliza Zstandard. El cargador de mallas mantiene compatibilidad con el formato anterior `K13M`. Mantén sincronizados los identificadores de materiales entre los generadores y los sombreadores.

## Decisiones de la 0.5

- [Referencias revisadas y rasgos de los modelos](REFERENCIAS_05.md). Se publican las fuentes y los modelos del juego. Las fotos externas sirven para reconocer formas y materiales.
- **Alturas.** `ground` sigue representando la calzada. `walking_ground` tiene en cuenta la altura anterior del peatón. Los tableros y las barandillas se consultan por celdas espaciales. El campo opcional `floor_y` permite reanudar las partidas a pie en altura.
- **Campaña.** En «La cara B» el indicador intermedio pasa por la avenida María Zambrano en dirección a la plaza Fuente de Goya. El recorrido anterior obligaba a entrar en la calle del Terebinto y dar media vuelta. La prueba `commute.gd` conduce el coche de la plaza durante los dos primeros capítulos y camina hasta la puerta del estadio.
- **Actividad.** La cinta de Perales tiene el identificador 10 y ocupa la tercera fila de **J**. No se renumeran las actividades antiguas. Los objetivos del interior comprueban la planta. Las pruebas cruzan la puerta, suben por una escalera y bajan por la otra.
- **Plano.** Se leen hasta 84 entradas del índice K13A. Los JPEG se decodifican a demanda en el plano aéreo al ampliar. Las 32 imágenes municipales y 52 acercamientos específicos quedan disponibles sin conexión. El orden de dibujo respeta la resolución de la ampliación anterior del Centro.
- **Recorridos desde V.** El modo de previsualización reutiliza los objetivos de la misión, el arranque y el final de las escaleras y los tableros físicos de cada pasarela. W y S recorren la línea en ambos sentidos. La prueba `panorama.gd` cruza las vistas, verifica la altura con la colisión del personaje y prueba viajar con F.
- **Escala.** Los tramos de valla parten de OpenStreetMap o se infieren del borde de una parcela. Se recortan para dejar pasos. La zona de aviación tiene un perímetro deportivo inventado.

## Decisiones de la 0.4

- **Cámaras.** `street_view` guarda la transformación y el objetivo al entrar desde el mapa. La partida se mantiene pausada. Oculta a Álex y al tráfico, carga los sectores del punto elegido y usa iluminación diurna. Al cerrar restaura escena, hora, clima y mapa. Solo **F** llama a `travel`, que aplica las restricciones de la partida. Un encuadre elevado conserva un punto de llegada a ras de suelo.
- **Cabina.** La clave `seat` de `fleet.json` identifica los 13 vehículos compatibles. La cámara usa una única cabina reutilizable. Las piezas 44 a 47 corresponden al salpicadero, volante, aguja y mano. La 48 es una rueda distante. Los desplazamientos de índice 300, 400 y 500 seleccionan el capó, marco y carrocería distante. El retrovisor usa un visor de 424 × 106, apagado en calidad Ligera. El cambio de cámara, la foto y la salida restauran el modelo exterior.
- **Personas.** Los identificadores 0 a 3 corresponden al vestuario de Álex, 4 a 14 a peatones y 15 a la patrulla. Cada centena indica una parte articulada y el desplazamiento 50 selecciona una versión ligera para la distancia. La marcha usa cinemática inversa de dos segmentos por pierna. La prueba mide las plantas de los pies a velocidad constante en suelo plano.
- **Cruces.** El sistema aprovecha los centros que pinta `tools/crossings.py`. Elige itinerarios con acceso a ambas aceras y comprueba la distancia de frenado antes de cruzar. Usa el reloj de semáforos del juego. `tests/crossings.gd` simula un coche y un peatón en la avenida de España.
- **Guardado.** `registration` es opcional para admitir coches guardados antes de la 0.4. No se asignan matrículas reales. Conservar los códigos de los vehículos y el orden numérico de los encargos evita romper partidas.

## Criterios para revisar la ciudad

- **Coordenadas.** Metros locales. X positivo al este, Z positivo al sur. El origen es 40,3047° N, 3,731° O. El plano y la escena usan los mismos nodos. Las cámaras de las postales tienen posiciones propias para que el personaje llegue a suelo transitable.
- **Mapa.** Dos páginas aéreas de 4096² cubren el término y una tercera amplía el Centro a 0,3125 m por píxel. Las manzanas y los sentidos se dibujan al acercarse. Comprueba la rueda bajo el cursor, el arrastre, **Inicio**, **Fin**, **O**, **B** y el regreso al juego sin activar atajos mientras se escribe.
- **Rutas.** El grafo al volante respeta sentidos únicos. Si un extremo queda aislado en ese grafo, se usa la red compartida de exploración. El GPS del juego no tiene validez para conducir en la ciudad real. El buscador localiza calles y puntos de interés, sin numeración de portales.
- **Aparcamiento.** Las plazas se filtran al generar el escenario y los vehículos se crean cerca del jugador. Tomar uno lo desvincula de la plaza durante la sesión. Las 121 ubicaciones fijas garantizan acceso a los veinte tipos de vehículo.
- **Escala.** Los perfiles de Catastro apoyan las alturas, las épocas y los retranqueos. Las plantas bajas, los interiores visibles, la vegetación y los rótulos son interpretaciones. Se conserva margen de circulación para los vehículos grandes. Las estaciones permiten viajar y la mayoría de los edificios se recorren por fuera.
- **Partidas.** El paseo ocupa un identificador nuevo al final de la tabla y se muestra en segundo lugar en la agenda. Los datos del jugador quedan en `%APPDATA%\GetafeK13` en Windows. Las pruebas usan el modo de comprobación del juego.

## Verificación rápida para una entrega

1. Revisa [el resumen de Actions](https://github.com/ridgarou/gta-getafe/actions/workflows/windows.yml) o las últimas líneas de cada registro en `build/`. Abre los registros completos solo ante un fallo.
2. En la partida nueva toma el Furia GT con **F**, sigue la ruta hasta el campus y comprueba el GPS. A pie, busca **Perales del Río**, **Calle Madrid** y **Cerro de los Ángeles** y alterna el plano con **O**.
3. Desde el Furia GT pulsa **C** dos veces, gira con el intermitente puesto y cambia el tiempo con **F6**. Abre **M → V**, gira con el ratón, avanza con **W** y vuelve con **Esc**. La cámara debe regresar a la cabina tras cerrar el mapa.
4. Comprueba la segunda y la tercera fila de **J**, la visita a la Magdalena, las nuevas postales, el nivel de detalle ligero y la vuelta a la partida.
5. Si cambia un destino o su entorno, compara los encuadres con [las referencias](REFERENCIAS.md), regenera las postales afectadas y comprueba el ZIP final según [COMPILACION.md](COMPILACION.md).

## Límites que conviene tener presentes

Es una ciudad jugable estilizada y cambia entre ediciones. El relieve está más trabajado en el Cerro que en el resto del municipio. Las obras recientes pueden diferir de las imágenes aéreas. Las fotos e ilustraciones de referencia no se incorporan como texturas de calle. Los modelos y animaciones de personajes y vehículos son propios y simplificados. La prueba de arranque sin ventana no mide fotogramas por segundo ni comprueba la compatibilidad con cada controlador gráfico.
