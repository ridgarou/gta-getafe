# Getafe · Kilómetro 13

**Una aventura de mundo abierto para Windows 11 de 64 bits.** Eres Álex y te quedan once encargos para sacar adelante el concierto de Radio 13. El primer recado empieza en la plaza del Ayuntamiento, junto a un deportivo naranja. Puedes seguir la historia o dejar el coche y salir a explorar.

[**Descargar el ZIP de Windows 11 x64**](https://github.com/ridgarou/gta-getafe/releases/download/v0.3.0/GetafeK13-0.3.0-Windows-x64.zip) · [Versión publicada](https://github.com/ridgarou/gta-getafe/releases/latest) · [SHA-256](https://github.com/ridgarou/gta-getafe/releases/download/v0.3.0/SHA256SUMS.txt) · [Guía rápida](docs/LEEME.txt) · [Mapa y zonas](docs/GETAFE.md) · [Compilar y probar](#desarrollo)

![Menú del juego en la plaza del Ayuntamiento](docs/capturas/portada.png)

## Cómo empezar

1. Descarga [el ZIP del juego](https://github.com/ridgarou/gta-getafe/releases/download/v0.3.0/GetafeK13-0.3.0-Windows-x64.zip) de unos 97 MiB y elige **Extraer todo** en el Explorador de Windows.
2. En la carpeta extraída, abre `GetafeK13.exe`. No hace falta instalar Godot ni iniciar sesión.
3. Pulsa **Intro** para jugar y **F** para subir al Furia GT. Acelera con **W**, gira a la izquierda con **A** hacia el primer arco y sigue el GPS amarillo hasta la universidad. Frena con **S** al llegar.
4. Abre los encargos con **J**. Pulsa **Intro** sobre Historia para aceptar el siguiente capítulo o aplazar el que está activo.

El juego es para una persona y funciona sin conexión. Requiere una GPU con soporte de OpenGL 3.3 y controladores al día. En equipos modestos puedes elegir **Ajustes → Calidad gráfica → Ligera**. El ejecutable de esta edición de prueba se distribuye sin firma digital. El ZIP y su suma SHA-256 se publican juntos en [GitHub Releases](https://github.com/ridgarou/gta-getafe/releases). Las ediciones iniciales también se conservan en [windows-x64](https://github.com/ridgarou/gta-getafe/tree/windows-x64).

## Dentro del juego
**Nuevo en la versión 0.3.0** · Pulsa **J** y elige **A pie de calle** para recorrer nueve paradas del Centro con Radio 13. Abre el mapa con **M**, pulsa **B**, busca «Calle Madrid» o «Perales del Río» y marca tu ruta con **Intro**. **O** alterna entre el callejero y la fotografía aérea del IGN. Usa **Tab** para elegir entre 40 [lugares con postales](docs/GETAFE.md), **F** para viajar, **P** para encuadrar y **Espacio** para guardar.

![Conducción bajo los toldos de la calle Madrid](docs/capturas/calle-madrid.png)

| | |
| --- | --- |
| ![Centro desde la ortofoto del IGN](docs/capturas/aerea.png) | ![Detalle de las mismas manzanas en el plano](docs/capturas/callejero.png) |
| **Mapa aéreo** · Ampliación del Centro | **Callejero** · Manzanas, rótulos y sentido de circulación |
| ![C-212 en la glorieta de Perales](docs/capturas/c212.png) | ![Pérgola de colores y bancos](docs/capturas/pergola.png) |
| **Perales del Río** · Avión de la glorieta | **El Bercial** · Recinto ferial |

Explora las [referencias de cada ubicación](docs/REFERENCIAS.md) y [las 40 postales tomadas dentro del juego](assets/postales.jpg).

| | |
| --- | --- |
| ![Álex junto al deportivo en el Centro](docs/capturas/inicio.png) | ![Vista de Getafe desde la avioneta](docs/capturas/vuelo.png) |
| **Centro** · El punto de salida de Radio 13 | **Base aérea** · Pista de vuelo y aeroclub |

| | |
| --- | --- |
| ![Basílica desde la explanada](docs/capturas/cerro.png) | ![Vista aérea del Cerro de los Ángeles](docs/capturas/pinar.png) |
| **Cerro de los Ángeles** · Monumento y basílica | **Carretera al Cerro** · Pinar, ermita y convento |

| | |
| --- | --- |
| ![Vista aérea del Coliseum](docs/capturas/coliseum.png) | ![La Magdalena desde la plaza](docs/capturas/catedral.png) |
| **Getafe Norte** · Coliseum | **Centro** · Catedral de la Magdalena |

- **32 zonas conectadas** mediante unos 893 km de juego entre calles, calzadas, caminos y vías de servicio. Incluye Perales del Río, El Bercial, Sector III, Getafe Norte, los polígonos, el Cerro de los Ángeles, tres puentes sobre el Manzanares y una base aérea ficticia.
- **20 modelos conducibles** que incluyen bici, moto, turismos, deportivo, todoterreno, furgoneta, camión, autobús, vehículos de emergencias, carretilla elevadora, buggy, lancha, helicóptero y avioneta.
- **11 capítulos, 10 actividades y 32 casetes**. Hay pruebas de velocidad, reparto, taxi, autobús, urgencias, derrapes y circuitos por aire y agua. Los casetes se recogen al pasar cerca por tierra.
- Tráfico, peatones, robos de vehículos, golpes sin sangre, pintura, persecuciones con cinco niveles de alerta, detenciones y recuperación en el hospital.
- Ciclo de día y noche, lluvia con cambios de agarre, tres emisoras con música original, vestuario, garaje, taller, cámaras en primera y tercera persona y modo foto.

La ciudad es una interpretación estilizada de Getafe. Las calles y manzanas se basan en datos geográficos reales. El acceso al Cerro sigue el relieve del IGN. Se han adaptado anchos, alturas, cruces, recorridos y fachadas. El aeroclub tiene una distribución inventada. El proyecto es independiente y tiene su propia historia, personajes, arte y música. Esta versión cubre una selección de mecánicas del género. Los edificios se exploran por fuera y se puede recorrer el patio del Hospitalillo. Las estaciones ofrecen viaje rápido.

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
| **B** · **O** · **Inicio** · **Fin** en el mapa | Buscar, cambiar de capa, centrar y mostrar el término completo |
| **Tab** · **J** · **G** · **E** | Teléfono, encargos, garaje e interacción con taller o estación |
| **N** · **F6** · **P** | Avanzar cuatro horas, cambiar el tiempo y abrir el modo foto |
| **Retroceso** · **F5** · **Esc** | Recuperar posición, guardar y pausar |
| **F1** · **F11** | Consultar controles y alternar pantalla completa |

Hay controles básicos para mando. La guía rápida describe los botones. Las partidas, ajustes y fotos se guardan en `%APPDATA%\GetafeK13`. Hay una ranura con autoguardado y copia anterior. Al cargar una contrarreloj se vuelve a la salida.

## Desarrollo

[Estado y mapa del código](docs/ESTADO.md) · [Guía de GitHub Actions y compilación local](docs/COMPILACION.md) · [Ejecutar pruebas para Windows](https://github.com/ridgarou/gta-getafe/actions/workflows/windows.yml) · [Referencias de los barrios](docs/REFERENCIAS.md)

El repositorio incluye los datos 3D y de audio preparados. Abre `project.godot` con **Godot 4.7.2 Standard** y pulsa F5, o usa la línea de comandos desde la raíz del proyecto. Para generar el ZIP de Windows necesitas las plantillas oficiales de exportación de esa misma versión, Python 3.10 o posterior y el ejecutable `godot` en la variable PATH.

```sh
python tools/build.py --test-only
python tools/build.py
```

El segundo comando hace la importación, ejecuta las pruebas, exporta un ejecutable con el paquete de datos incrustado y comprueba el contenido del ZIP y su suma SHA-256. Los resultados se escriben en `dist/`. Con `--godot` se puede indicar la ruta del editor.

La lógica está en `game/`. Consulta las [fuentes y las instrucciones de reconstrucción](docs/GETAFE.md#datos-y-reconstrucción). Los generadores opcionales `tools/city.py`, `tools/fleet.py` y `tools/people.py` reconstruyen los modelos de `world/` con Python. `tools/sound.py` requiere además NumPy, SciPy y FFmpeg para volver a sintetizar la música y los efectos.

Las pruebas de `tests/` validan el mapa, el movimiento, los vehículos, el guardado y las misiones. El primer capítulo se ejecuta con acelerador y dirección simulados. Hay una prueba de subida al Cerro y paseo por la explanada. Las pruebas de objetivos posteriores usan llegadas controladas. Las capturas se obtienen del motor mediante `godot --script res://tests/screenshots.gd -- ruta_de_salida`.

## Créditos

- [Godot Engine](https://godotengine.org/license/) y sus dependencias. Se incluyen [licencia MIT](docs/licencias/Godot-LICENSE.txt) y [avisos de terceros](docs/licencias/Godot-COPYRIGHT.txt).
- Las familias [Barlow Condensed](assets/fonts/Barlow-OFL.txt) y [Outfit](assets/fonts/Outfit-OFL.txt) se distribuyen bajo SIL Open Font License.
- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). [Datos derivados](tools/data/getafe.json.gz) bajo [ODbL 1.0](docs/licencias/ODbL-1.0.txt).
- Obra derivada de MDT05 y PNOA, consulta 2026, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), [ign.es](https://www.ign.es/) y [scne.es](https://www.scne.es/). Volúmenes adaptados de la Dirección General del Catastro.
- Materiales CC0 de [Poly Haven](https://polyhaven.com/). [Fuentes y créditos completos](docs/licencias/FUENTES.txt) y [referencias de Getafe](docs/GETAFE.md#referencias).
