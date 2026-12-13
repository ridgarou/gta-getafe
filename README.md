# Getafe · Kilómetro 13

**Una aventura de mundo abierto para Windows 11 de 64 bits.** Eres Álex y te quedan once encargos para sacar adelante el concierto de Radio 13. El primer recado empieza en la plaza del Ayuntamiento, junto a un deportivo naranja. Puedes seguir la historia o dejar el coche y salir a explorar.

[Descargar la versión para Windows](https://github.com/ridgarou/gta-getafe/releases/latest) · [Guía rápida](docs/LEEME.txt) · [Mapa y zonas](docs/GETAFE.md) · [Compilar y probar](#desarrollo)

![Menú del juego en la plaza del Ayuntamiento](docs/capturas/portada.png)

## Cómo empezar

1. En **Releases**, descarga el ZIP cuyo nombre acaba en `Windows-x64.zip` y elige **Extraer todo** en el Explorador de Windows.
2. En la carpeta extraída, abre `GetafeK13.exe`. No hace falta instalar Godot ni iniciar sesión.
3. Pulsa **Intro** para jugar y **F** para subir al Furia GT. Acelera con **W**, gira a la izquierda con **A** hacia el primer arco y sigue el GPS amarillo hasta la universidad. Frena con **S** al llegar.
4. Abre los encargos con **J**. Pulsa **Intro** sobre Historia para aceptar el siguiente capítulo o aplazar el que está activo.

El juego es para una persona y funciona sin conexión. Requiere una GPU con soporte de OpenGL 3.3 y controladores al día. En equipos modestos puedes elegir **Ajustes → Calidad gráfica → Ligera**. El ejecutable de esta edición de prueba se distribuye sin firma digital. El ZIP de la versión tiene una suma SHA-256 publicada junto a la descarga.

## Dentro del juego

| | |
| --- | --- |
| ![Álex junto al deportivo en el Centro](docs/capturas/inicio.png) | ![Vista de Getafe desde la avioneta](docs/capturas/vuelo.png) |
| **Centro** · El punto de salida de Radio 13 | **Base aérea** · Pista de vuelo y aeroclub |

- **32 zonas conectadas** con unos 93 km de vías en el mapa de juego, cuatro puentes sobre el Manzanares, polígonos, talleres, estaciones y una base aérea ficticia.
- **20 modelos conducibles** que incluyen bici, moto, turismos, deportivo, todoterreno, furgoneta, camión, autobús, vehículos de emergencias, carretilla elevadora, buggy, lancha, helicóptero y avioneta.
- **11 capítulos, 9 actividades y 32 casetes**. Hay pruebas de velocidad, reparto, taxi, autobús, urgencias, derrapes y circuitos por aire y agua. Los casetes se recogen al pasar cerca por tierra.
- Tráfico, peatones, robos de vehículos, golpes sin sangre, pintura, persecuciones con cinco niveles de alerta, detenciones y recuperación en el hospital.
- Ciclo de día y noche, lluvia con cambios de agarre, tres emisoras con música original, vestuario, garaje, taller, cámaras en primera y tercera persona y modo foto.

La ciudad es una interpretación compacta y estilizada hecha para jugar. Las calles, las distancias, los interiores y los accesos del aeroclub son ficticios. El proyecto es independiente y tiene su propia historia, personajes, arte y música. Esta primera versión cubre una selección de mecánicas del género. Los edificios y los trenes de las estaciones son en su mayoría decorado.

## Controles

| Tecla | Acción |
| --- | --- |
| **W A S D** o flechas · ratón | Desplazarse, conducir y orientar la cámara |
| **F** | Subir a un vehículo cercano o bajar con poca velocidad |
| **Mayús** · **Espacio** · **Ctrl** | Correr, saltar y agacharse a pie. Turbo y freno de mano en carretera |
| **X** · clic derecho · clic izquierdo | Golpe corto, apuntar y lanzar pintura a pie |
| **Espacio / Q** · **Ctrl / E** | Subir y bajar al pilotar. En avioneta acelera antes de levantar el vuelo |
| **C** · **V** · rueda | Cámara, vista trasera y zoom |
| **R** · **H** · **L** | Radio, claxon o sirena, luces |
| **M** · clic · **F** · **Supr** | Abrir mapa, fijar GPS, viajar a pie y quitar la ruta personal |
| **Tab** · **J** · **G** · **E** | Teléfono, encargos, garaje e interacción con taller o estación |
| **N** · **F6** · **P** | Avanzar cuatro horas, cambiar el tiempo y abrir el modo foto |
| **Retroceso** · **F5** · **Esc** | Recuperar posición, guardar y pausar |
| **F1** · **F11** | Consultar controles y alternar pantalla completa |

Hay controles básicos para mando. La guía rápida describe los botones. Las partidas, ajustes y fotos se guardan en `%APPDATA%\GetafeK13`. Hay una ranura con autoguardado y copia anterior. Al cargar una contrarreloj se vuelve a la salida.

## Desarrollo

El repositorio incluye los datos 3D y de audio preparados. Abre `project.godot` con **Godot 4.7.2 Standard** y pulsa F5, o usa la línea de comandos desde la raíz del proyecto. Para generar el ZIP de Windows necesitas las plantillas oficiales de exportación de esa misma versión, Python 3.10 o posterior y el ejecutable `godot` en la variable PATH.

```sh
python tools/build.py --test-only
python tools/build.py
```

El segundo comando hace la importación, ejecuta las pruebas, exporta un ejecutable con el paquete de datos incrustado y comprueba el contenido del ZIP y su suma SHA-256. Los resultados se escriben en `dist/`. Con `--godot` se puede indicar la ruta del editor.

La lógica está en `game/`. Los generadores opcionales `tools/city.py`, `tools/fleet.py` y `tools/people.py` reconstruyen los modelos de `world/` con Python. `tools/sound.py` requiere además NumPy, SciPy y FFmpeg para volver a sintetizar la música y los efectos.

Las pruebas de `tests/` validan el mapa, el movimiento, los vehículos, el guardado y las misiones. El primer capítulo se ejecuta con acelerador y dirección simulados. Las pruebas de objetivos posteriores usan llegadas controladas. Las capturas se obtienen del motor mediante `godot --script res://tests/screenshots.gd -- ruta_de_salida`.

## Créditos

- [Godot Engine](https://godotengine.org/license/) y sus dependencias. Se incluyen [licencia MIT](docs/licencias/Godot-LICENSE.txt) y [avisos de terceros](docs/licencias/Godot-COPYRIGHT.txt).
- Las familias [Barlow Condensed](assets/fonts/Barlow-OFL.txt) y [Outfit](assets/fonts/Outfit-OFL.txt) se distribuyen bajo SIL Open Font License.
- [Referencias municipales para los topónimos](docs/GETAFE.md#referencias). Las mallas, el trazado de juego, los personajes y los efectos se generan con las herramientas del proyecto.
