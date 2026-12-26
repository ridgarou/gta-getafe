# Guía breve del repositorio

Getafe · Kilómetro 13 es un juego original en español, para una persona y sin conexión, construido con Godot 4.7.2 Standard. El destino de distribución es Windows 11 x64. La entrada es `game/game.tscn`.

- [Estado y mapa del código](docs/ESTADO.md). Permite retomar el trabajo sin recorrer todo el histórico.
- [Compilación y pruebas](docs/COMPILACION.md). El [flujo manual de Windows](.github/workflows/windows.yml) exporta, guarda registros y comprueba el ejecutable.
- [Getafe y reconstrucción del mapa](docs/GETAFE.md), [referencias con fotografías](docs/REFERENCIAS.md), [Perales, centros, pasarelas y vallas](docs/REFERENCIAS_05.md) y [licencias](docs/licencias/FUENTES.txt).
- [Instrucciones del jugador](docs/LEEME.txt) y [notas de la entrega](docs/RELEASE.md).

Para revisar un cambio puntual usa `godot --headless --script res://tests/navigation.gd` o el test específico del módulo tras la importación. Para validar el conjunto usa `python tools/build.py --test-only` y `python tests/atlas.py`. Los resúmenes están al final de `build/*.log`. Para el paseo por El Carmen, colisiones y puentes usa `godot --headless --script res://tests/streets.gd`. Para conducir los dos primeros capítulos seguidos ejecuta `godot --headless --audio-driver Dummy --script res://tests/commute.gd`. El recorrido de nueve paradas está en `tests/walkthrough.gd`. Actions ejecuta ambos antes de publicar. Para las cámaras y los personajes usa también `panorama.gd`, `driver.gd`, `crossings.gd` y `motion.gd` en `tests/`. Los sombreadores y la interfaz requieren además una prueba gráfica. La publicación conserva capturas de la compilación probada y revisa la descarga pública.

El mapa ya está compilado. `world/city.json` es grande y está en una sola línea. Para obtener cifras usa una consulta JSON de los campos pertinentes. Los cambios de geometría de ciudad se hacen en `tools/` y se materializan con `python tools/city.py`. Para una capa del plano, un vehículo o un peatón puedes ejecutar por separado `map_details.py`, `fleet.py` o `people.py` en `tools/`. El número de una misión o vehículo puede estar guardado en una partida. La presentación en el menú puede cambiar sin reasignar esos números.

El código vive en `main`. GitHub Releases aloja los paquetes nuevos y las notas. La rama `windows-x64` mantiene las descargas anteriores. Los artefactos de Actions sirven para revisión temporal. Las credenciales y los datos de las partidas no forman parte del proyecto.
