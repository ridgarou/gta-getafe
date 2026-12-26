# Guía ilustrada y visita en 360° de la edición 0.4.0

Son dos documentos opcionales que se abren sin instalar el juego. La guía de ocho páginas contiene la primera salida en coche, las teclas de exploración, las 32 zonas, el itinerario de Radio 13 y las 40 postales. El visor HTML permite mirar en cualquier dirección desde las cámaras de esas postales.

## Uso del visor

Guarda `Getafe-360-0.4.0.html` en el equipo y ábrelo con un navegador moderno como Edge o Firefox. El archivo incluye las imágenes, el índice, el plano, las tres páginas de fotografía aérea y las fuentes tipográficas. No necesita servidor, inicio de sesión ni claves de mapas. Los enlaces a fuentes externas y a la descarga del juego requieren internet.

- Arrastra la imagen para girar, usa la rueda para acercarla y pulsa **Inicio** para restaurar el encuadre. **A** y **D** cambian de postal.
- Pulsa **M** para ver el plano y **O** para comparar con la ortofoto del IGN. El abanico indica la orientación de la cámara.
- Pulsa **B** y escribe «Perales del Río» o «Calle Madrid». El índice incluye 1.291 entradas. Si una calle carece de postal, el visor la marca y ordena las panorámicas cercanas por distancia en línea recta.
- Elige **A pie de calle** para seguir las nueve paradas del encargo a partir de Getafe Central. Los otros grupos son sugerencias de visita.
- El enlace local terminado en `#postal-6` abre la calle Madrid. El 1 corresponde al Cerro, el 7 a la catedral, el 14 al Coliseum, el 19 al Conservatorio, el 34 al recinto ferial y el 37 al C-212 de Perales.

Las panorámicas se renderizan en el escenario de la 0.4.0. El juego completo permite avanzar con **W** y retroceder con **S** en la vista 3D del mapa. El visor solo gira en los puntos seleccionados.

## Reproducir la edición en un directorio de trabajo

Usa el código del commit que añade `tools/guia/` para conservar las 40 cámaras y los archivos de la edición. Las entregas posteriores pueden cambiar la escena y el número de destinos. La carpeta opcional está excluida del ejecutable. Ejecuta las órdenes desde la raíz en un entorno con Godot 4.7.2, Python 3, Node 20 o posterior y los paquetes indicados. El segundo comando de Godot solo extrae los datos de la guía.

```sh
python3 -m pip install "Pillow>=10" "reportlab>=4" "fonttools>=4"
godot --headless --import
godot --headless --script "$PWD/tools/guia/export.gd" -- "$PWD/build/guia"
node tools/guia/test.mjs build/guia
python3 tools/guia/manual.py
```

El PDF se genera en `dist/`. Para producir el HTML, con una pantalla disponible y aceleración gráfica o Mesa, renderiza las vistas cuadradas y ejecuta el empaquetador.

```sh
godot --audio-driver Dummy --resolution 960x960 --script "$PWD/tools/guia/export.gd" -- "$PWD/build/guia" all
python3 tools/guia/assemble.py
```

En Linux sin monitor físico se puede anteponer `xvfb-run -a -s '-screen 0 1280x1050x24'` al comando de renderizado. Para repetir solo una selección, cambia `all` por números de postal separados por espacios. Los archivos intermedios se escriben en `build/guia/cube/`.

El empaquetador exige seis caras cuadradas por ubicación, revisa los nombres y los puntos de llegada y verifica que no se repitan imágenes. Dos vistas del cielo despejado a la misma hora pueden coincidir. La proyección usa las seis caras en orden norte, este, sur, oeste, arriba y abajo. El visor utiliza WebGL y conserva una alternativa en CSS 3D.

## Comprobar el paseo dentro del juego

```sh
godot --headless --audio-driver Dummy --script res://tests/walkthrough.gd
```

Esta comprobación larga mueve al personaje por los nodos del GPS desde la plaza inicial. Incluye tráfico, colisiones y las nueve paradas del encargo, además del tramo previo hasta Getafe Central. La prueba falla si el personaje se bloquea, se desplaza más de un metro de golpe o no recibe la recompensa. Se ejecuta en modo de prueba sin escribir en la partida del jugador.

[Fuentes y licencias](licencias/FUENTES.txt) · [Localizaciones](GETAFE.md) · [Referencias visuales](REFERENCIAS.md) · [Plan de la edición estable](RUMBO_1_0.md)
