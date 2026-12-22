# Estado de Getafe · Kilómetro 13

## Qué hay en la rama principal

La línea 0.3 mejora la escala de la ciudad y la orientación a pie y en coche. La aventura de Radio 13 tiene 11 capítulos, 10 actividades, 32 zonas, 32 casetes, 20 tipos de vehículo y 40 postales. El juego incluye el Cerro de los Ángeles, Perales del Río, los polígonos y una recreación ficticia del aeroclub. El recorrido **J → A pie de calle** enlaza nueve lugares desde Getafe Central hasta la plaza de las Eras. **M → B** busca calles, barrios y lugares. El mapa y el juego funcionan sin conexión.

[Última descarga publicada](https://github.com/ridgarou/gta-getafe/releases/latest) · [Pruebas de Windows](https://github.com/ridgarou/gta-getafe/actions/workflows/windows.yml) · [Repetir una compilación](COMPILACION.md) · [Referencias visuales](REFERENCIAS.md)

## Localizar un cambio

| Objetivo | Código y datos | Prueba principal |
| --- | --- | --- |
| Arranque, controles, pausa, partida y foto | `game/game.gd`, `game/interface.gd`, `game/hud.gd` | `save.gd`, `screenshots.gd`, `tools/smoke.py` |
| Red, mapa, buscador y GPS | `game/navigation.gd`, `game/chart.gd`, `game/cartography.gd`, `game/map_search.gd`, `tools/streets.py` | `navigation.gd` y `atlas.py` |
| Actividades, personajes y tráfico | `game/missions.gd`, `game/actor.gd`, `game/traffic.gd`, `tools/people.py` | `gameplay.gd` y `navigation.gd` |
| Coches, aeronaves y lancha | `game/fleet.gd`, `game/vehicle.gd`, `tools/fleet.py`, `tools/bodywork.py`, `world/vehicle.gdshader` | `world_check.gd` y `gameplay.gd` |
| Edificios y fachadas | `tools/skyline.py`, `tools/architecture.py`, `tools/fronts.py`, `tools/residential.py` | `world_check.gd`, `locations.gd` |
| Lugares, calles y plazas | `tools/paseo.py`, `tools/plazas.py`, `tools/chapitel.py`, `tools/barrios.py`, `tools/crossings.py`, `tools/parking.py` | `locations.gd`, `cerro.gd` |
| Renderizado y materiales | `world/city.gd`, `world/city.gdshader`, `tools/mesh.py`, `tools/props.py` | `locations.gd` y `screenshots.gd` |
| Destinos y fichas del mapa | `game/guide.gd`, `tests/postcards.gd` y `assets/postales.jpg` | `guide.gd`, `atlas.py` |

Las pruebas se encuentran en [tests](../tests/). Las mallas se generan fuera de Godot. El archivo `city.k13` almacena sectores, `props.k13` contiene modelos compartidos y `placements.k13` indica sus transformaciones. `fleet.k13` y `people.k13` contienen modelos móviles. `K13Z` utiliza Zstandard. El cargador de mallas mantiene compatibilidad con el formato anterior `K13M`. Mantén sincronizados los identificadores de materiales entre los generadores y los sombreadores.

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
3. Comprueba la segunda fila de **J**, la visita a la Magdalena, las nuevas postales, el nivel de detalle ligero y la vuelta a la partida.
4. Si cambia un destino o su entorno, compara los encuadres con [las referencias](REFERENCIAS.md), regenera las postales afectadas y comprueba el ZIP final según [COMPILACION.md](COMPILACION.md).

## Límites que conviene tener presentes

Es una ciudad jugable estilizada y cambia entre ediciones. El relieve está más trabajado en el Cerro que en el resto del municipio. Las obras recientes pueden diferir de las imágenes aéreas. Las fotos e ilustraciones de referencia no se incorporan como texturas de calle. Los modelos y animaciones de personajes y vehículos son propios y simplificados. La prueba de arranque sin ventana no mide fotogramas por segundo ni comprueba la compatibilidad con cada controlador gráfico.
