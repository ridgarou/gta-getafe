# Compilar y probar Getafe · Kilómetro 13

El repositorio incluye los escenarios, el callejero, la ortofoto, las texturas y el sonido ya procesados. Se puede compilar desde un clon limpio sin consultar servicios de mapas. Los datos no se descargan al abrir el juego.

## Desde GitHub

Abre [Actions → Getafe para Windows](https://github.com/ridgarou/gta-getafe/actions/workflows/windows.yml), elige **Run workflow** y selecciona `main` o la rama que quieras probar. Es una ejecución manual. El [flujo](../.github/workflows/windows.yml) usa permiso de lectura para compilar y probar. Solo el trabajo independiente de publicación tiene permiso de escritura. Se ejecuta cuando se pide expresamente una versión desde `main`. El flujo utiliza el token temporal de GitHub, sin claves personales.

| Opción | Uso |
| --- | --- |
| `rebuild_city` | Desmarcada usa las mallas versionadas. Márcala para regenerar el escenario desde `tools/data` y validar los generadores antes de exportar. Los cambios permanecen en la máquina de pruebas. |
| `screenshots` | Marcada por defecto. Renderiza siete escenas de la ciudad y cinco vistas del juego y del mapa con Mesa y una pantalla virtual. |
| `publish_version` | Déjala vacía en una prueba normal. Escribir la versión numérica exacta, por ejemplo `0.3.0`, desde `main` publica el ZIP y el manifiesto en GitHub Releases tras superar ambas pruebas. |

Con GitHub CLI y acceso para ejecutar el flujo, desde la raíz del proyecto puedes usar estos comandos.

```sh
gh workflow run windows.yml --ref main -f rebuild_city=false -f screenshots=true
gh run list --workflow windows.yml --limit 5
gh run watch ID --exit-status
gh run download ID --name Getafe-Windows-x64 --dir dist
gh run download ID --name Registros-y-capturas --dir revision
```

Sustituye `ID` por el número de la ejecución que corresponde al commit. La primera descarga contiene el ZIP de Windows y `SHA256SUMS.txt`. Al descargar desde el navegador GitHub envuelve esos dos archivos en otro ZIP. Los artefactos se conservan diez días. Las descargas publicadas en [Releases](https://github.com/ridgarou/gta-getafe/releases) se mantienen aparte.

### Qué comprueba cada trabajo

1. **Pruebas y compilación x64** usa Ubuntu, Python 3.12 y Godot Standard 4.7.2. [godot_ci.py](../tools/godot_ci.py) verifica las sumas SHA-256 de los archivos oficiales y vuelve a comprobar cada binario recuperado de la caché. Del paquete de plantillas solo conserva las cuatro de Windows x64. La caché evita descargar de nuevo el editor y las plantillas en cada ejecución.
2. [atlas.py](../tests/atlas.py) contrasta las carreteras con el plano y comprueba la ortofoto y las postales. [build.py](../tools/build.py) importa recursos, ejecuta las pruebas del motor, exporta con el perfil **Windows Desktop**, comprueba el encabezado PE x64 y los datos integrados, valida cada archivo del ZIP, comprueba los CRC y calcula la suma de descarga.
3. **Arranque del ZIP en Windows** descarga exactamente ese paquete en Windows Server 2025. [smoke.py](../tools/smoke.py) comprueba el SHA-256 y extrae el ejecutable en un directorio temporal con espacios. Lo arranca sin ventana ni audio y activa `--verificar`. El propio juego comprueba el arranque, la entrada al deportivo y la búsqueda en el mapa. El proceso debe imprimir `K13 VERIFY OK`. Esta prueba cubre la ejecución nativa de Windows, pero no la aceleración gráfica, el sonido ni los periféricos de un PC con Windows 11.

## Compilación local

Instala [Godot 4.7.2 Standard](https://github.com/godotengine/godot-builds/releases/tag/4.7.2-stable), sus plantillas oficiales de la misma versión y Python 3.10 o posterior. El gestor de plantillas se encuentra en el menú **Editor**. Abre `project.godot` con Godot y usa **F5** para jugar en el editor. Desde la raíz, con `godot` en el PATH, ejecuta lo siguiente.

```sh
python -m pip install "Pillow>=10,<14"
python tests/atlas.py
python tools/build.py --test-only
python tools/build.py
```

El último comando ya incluye las pruebas. Usa `--test-only` para comprobar un cambio antes de exportar, `--godot "ruta/al/editor"` para indicar otro ejecutable o `--out otra_carpeta` para separar versiones. `--package-only` vuelve a empaquetar el ejecutable existente sin recompilar. No recoge cambios en GDScript ni en los recursos integrados.

En Linux x86-64 se puede preparar el mismo entorno del flujo en un directorio contiguo al repositorio.

```sh
python3 tools/godot_ci.py ../godot-k13
export XDG_DATA_HOME="$(cd ../godot-k13/data && pwd)"
export GODOT="$(cd ../godot-k13 && pwd)/Godot_v4.7.2-stable_linux.x86_64"
python3 tools/build.py
```

Una vez generado `dist/`, prueba el ZIP con `python tools/smoke.py dist` en Windows. En Linux con Wine disponible puedes usar `python3 tools/smoke.py dist --wine wine64`. El manifiesto de `dist/` elige el paquete, aunque queden ZIP anteriores. El hash corresponde a los bytes de esa compilación y puede variar entre máquinas.

## Pruebas y diagnóstico

| Archivo | Qué recorre |
| --- | --- |
| [world_check.gd](../tests/world_check.gd) | Red, carriles, colisiones, aparcamientos fijos, garajes, cuerpos de agua y objetivos |
| [cerro.gd](../tests/cerro.gd) | Acceso al Cerro y recorrido por la explanada |
| [guide.gd](../tests/guide.gd) | Aterrizaje a pie, cámara y modo foto en cada postal, capas del mapa y restricciones de viaje |
| [navigation.gd](../tests/navigation.gd) | Búsqueda, teclado, zoom, proyección inversa, sentidos únicos, rotondas, semáforos y coches aparcados |
| [gameplay.gd](../tests/gameplay.gd) | Primer capítulo con acelerador y dirección simulados, otras misiones con llegadas controladas, vehículos y progreso |
| [save.gd](../tests/save.gd) | Guardado, carga y recuperación de partida |

Los registros quedan en `build/*.log`. Para repetir solo una prueba ejecuta `godot --headless --script res://tests/navigation.gd` después de importar. Una prueba gráfica necesita una pantalla. `--headless` no compila los sombreadores de la tarjeta ni produce capturas válidas.

```sh
godot --audio-driver Dummy --resolution 1152x648 --script res://tests/locations.gd -- /tmp/k13-ciudad madrid torre c212 cerro pergola
godot --audio-driver Dummy --resolution 1440x810 --script res://tests/screenshots.gd -- /tmp/k13-menu inicio centro plano buscar paseo
godot --audio-driver Dummy --resolution 1152x648 --script res://tests/postcards.gd -- /tmp/k13-postales --sheet
```

Cambia las rutas de salida por directorios locales. La última orden también actualiza `assets/postales.jpg`, la hoja que usa el plano. Revisa las fotos y vuelve a importar antes de exportar. Más información en [el mapa y sus fuentes](GETAFE.md#datos-y-reconstrucción) y [el estado del proyecto](ESTADO.md).

## Publicación

Desde la página de Actions deja marcada la verificación visual y rellena `publish_version` solo al publicar. El tercer trabajo comprueba el número de versión y el SHA-256, comprueba que las notas mencionan el archivo y conserva cualquier publicación existente sin sobrescribirla. GitHub crea la etiqueta para el commit que pasó las pruebas y adjunta el mismo ZIP examinado por el servidor Windows. La descarga de este paquete no depende de la caducidad de los artefactos de Actions.

Las versiones siguen el número de `project.godot` y los campos de versión de `export_presets.cfg`. Revisa la guía incluida en el ZIP, registra las fuentes y actualiza las [notas de la versión](RELEASE.md). Comprueba el ZIP con `smoke.py`, conserva su suma y publica esos mismos bytes. La rama [windows-x64](https://github.com/ridgarou/gta-getafe/tree/windows-x64) conserva las descargas anteriores. El código y la etiqueta de versión pertenecen a la rama principal. Verifica la descarga pública desde una sesión sin credenciales antes de anunciarla.
