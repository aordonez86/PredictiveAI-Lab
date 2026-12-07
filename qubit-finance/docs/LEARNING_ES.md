# Guía matemática de QUBIT

## Del portafolio al Hamiltoniano

Sea x un vector binario, k su cardinalidad, μ las rentabilidades esperadas sintéticas y Σ la matriz de covarianza semidefinida positiva. Para ponderación igual 1/k, minimizamos 2 xᵀΣx/k² − μᵀx/k, sujeto a ∑x=k. El enumerador C++ encuentra la mejor combinación; Python comprueba su resultado.

Para QAOA se normaliza el costo bruto en todo el hipercubo y se añade 2(∑x−k)². La penalización supera la amplitud del costo, de modo que un mínimo global es factible. El Hamiltoniano diagonal aplica fases e^(−iγE(x)). El mixer X rota cada qubit; puede cambiar el número de unos. El mixer XY aplica rotaciones de intercambio a pares vecinos: conserva el número de unos, empezando en superposición uniforme sobre estados factibles.

Un estado cuántico es un vector complejo unitario; la probabilidad de medir una cadena binaria es el cuadrado de su amplitud. El simulador clásico almacena 2ⁿ amplitudes. No es hardware cuántico.

## Valoración y estimación de amplitud

En el árbol binomial, el precio descontado exacto es E[max(S−K,0)]e^(−rT). Se divide el payoff por su máximo para obtener amplitud a∈[0,1]. Con θ=arcsin√a, una iteración de Grover rota el subespacio bueno/malo por 2θ. La estimación de fase usa superposición de potencias controladas, transformada inversa de Fourier y devuelve sin²(πy/M). El experimento simula ese subespacio exacto, suponiendo preparación ideal.

No confundir número de llamadas al operador con segundos de ejecución o coste de un circuito físico. El coste de preparar la distribución, codificar los pagos y realizar operaciones controladas es relevante.

Ejercicio: compara la probabilidad óptima de ambos mixers en distintos tamaños y el error de QAE con varios strikes. Explica por qué la resolución de fase y la distribución de colas afectan las métricas.
