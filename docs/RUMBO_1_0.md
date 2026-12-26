# Camino a la 1.0

El ZIP de [la versión publicada](https://github.com/ridgarou/gta-getafe/releases/latest) ya se puede jugar. Esta página propone qué quedaría por comprobar o mejorar antes de presentar la primera edición estable. La numeración de las versiones no mide un porcentaje de avance. Aún no hay fecha de lanzamiento de la 1.0.

## Qué está comprobado

| Área | Evidencia actual | Qué falta |
| --- | --- | --- |
| Descarga y arranque | [Actions de la 0.4.0](https://github.com/ridgarou/gta-getafe/actions/runs/51941135571) compiló el ZIP, arrancó el EXE sin ventana en Windows Server 2025 y comparó la descarga pública byte a byte. | Jugar con ventana y sonido en Windows 11 y varias familias de GPU. |
| Imagen | El flujo de la 0.5.0 pide 35 capturas automáticas con Mesa. Las 70 postales usan cámaras del escenario 3D. [Perales y los barrios](REFERENCIAS_05.md) reúnen las nuevas referencias. | Contrastar fotos y recorridos de los barrios. Revisar detalle al andar, al conducir y desde el aire. |
| Historia y actividades | `tests/commute.gd` completa los dos primeros capítulos seguidos en el mismo coche y termina a pie ante el Coliseum. `tests/gameplay.gd` comprueba además etapas, cobros y progreso de los 11 capítulos y 11 actividades mediante llegadas controladas. | Recorrer los demás itinerarios con entradas del jugador. Revisar tiempos, dificultad, atajos y obstáculos. |
| Navegación | Hay pruebas de búsqueda, calles de un sentido, semáforos, proyección, vista 3D y regreso a la cabina. `tests/walkthrough.gd` añade una prueba larga con las nueve paradas de «A pie de calle». `tests/streets.gd` recorre las dos plantas de El Carmen y ocho pasarelas en ambos sentidos. | Comprobar destinos difíciles y desvíos con tráfico, colisiones y diferentes tamaños de vehículo. |
| Partida | Hay pruebas de guardar, restaurar, recuperar la copia anterior y salir. | Probar actualizaciones con partidas antiguas, cierres durante el guardado y sesiones largas en Windows 11. |

## Prioridad de la próxima edición

1. **Reconocer la ciudad desde la calle.** Empezar por la plaza de la Constitución, la calle Madrid y la Magdalena. Contrastar alineación, altura y ritmo de fachadas, locales, toldos, aceras y árboles con las [referencias](REFERENCIAS.md). Repetir con Perales, El Bercial, Getafe Norte, Sector 3, los polígonos y el Cerro. Anotar en la ficha de cada lugar qué partes se han interpretado.
2. **Personajes y vehículos en primer plano.** Comparar caras, manos, postura, apoyo de pies y entradas al coche a igual distancia y con la misma luz. Revisar reflejos de los cristales, uniones de la carrocería y cambios visibles al pasar de un nivel de detalle a otro. Mantener una configuración ligera.
3. **Jugabilidad y recorridos.** Extender la prueba de conducción de los dos primeros capítulos a las contrarrelojes, las entregas, el vuelo, las persecuciones y el río. Repetir con lluvia y de noche. Comprobar qué ocurre al abortar y reanudar.
4. **Rendimiento.** Medir el tiempo de arranque, la memoria y los tiempos de fotograma en el Centro, los accesos industriales, el pinar y los vuelos. Registrar por equipo los ajustes, la resolución, la mediana y el percentil 95. Las pruebas sin ventana no miden fluidez.
5. **Distribución.** Verificar teclado, ratón, mando, cambio de pantalla y escalado del escritorio en Windows 11. Probar una instalación limpia y una actualización sin borrar datos. Documentar incidencias abiertas y decidir la firma digital con el titular de la publicación. No almacenar claves de firma en el repositorio.

## Qué sería suficiente para cerrar la 1.0

Como criterio de salida se propone completar la campaña y las actividades sin bloqueos conocidos ni pérdidas de progreso, poder volver al juego desde el mapa y la cámara en todos los medios de transporte, y publicar requisitos de hardware respaldados por pruebas reales. La última candidata debe superar la verificación pública del ZIP y conservar una descarga de la versión anterior.

El objetivo es una aventura original para una persona y sin conexión. La recreación de Getafe está adaptada a los recorridos. La mayoría de los edificios se visita por fuera y el aeroclub es ficticio. No se presupone que una edición estable incluya interiores para todos los inmuebles, reproduzca cada portal o tenga una fotografía real de cada calle.

## Repetir una comprobación

Guarda la versión o el commit, la zona, el punto de partida, el destino, el vehículo, la hora y el clima. Apunta la secuencia de teclas, lo esperado y lo observado. Para problemas visuales añade una captura del plano y otra a nivel de calle con el mismo encuadre. El [visor de lugares](GUIA.md) permite localizar la postal y el sentido de la cámara. Las [instrucciones de compilación](COMPILACION.md) explican cómo reproducir la prueba en Godot y consultar los registros de Actions.
