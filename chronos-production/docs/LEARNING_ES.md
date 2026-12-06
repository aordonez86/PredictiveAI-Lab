# CHRONOS — Aprende el algoritmo

El problema Job Shop Scheduling consiste en asignar intervalos a operaciones con dependencias, sin ejecutar simultáneamente dos operaciones en una máquina. Si C_j es la finalización del último paso de un pedido, minimizamos max(C_j).

Ejemplo: dos pedidos con dos pasos producen un cromosoma [0,1,0,1]. La primera aparición de 0 designa la primera operación del pedido 0 y la segunda aparición designa su segunda operación. Así la precedencia se conserva al intercambiar genes. El decodificador busca el primer hueco factible a partir del fin del paso anterior.

Una cota inferior es el mayor de la suma de tiempos de un pedido y la carga de una máquina. Si el optimizador logra la cota, demuestra optimalidad para esa instancia. En FT06 el óptimo publicado permite una comprobación externa.

El algoritmo genético combina partes de dos secuencias, intercambia genes y preserva las mejores. No garantiza óptimos en general. La evaluación independiente comprueba todas las restricciones de cada cronograma.

Ejercicio: cambia dos duraciones, vuelve a generar el informe y compara reducción relativa y cota inferior. Después formula qué cambiaría si cada pedido tuviera fecha de entrega.
