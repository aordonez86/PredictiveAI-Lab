# AXIOM — Guía de aprendizaje de C++ y matemáticas

## 1. De una ecuación estocástica a código

El movimiento browniano geométrico satisface dS = mu S dt + sigma S dW. La fórmula de Itô aplicada a log(S) resta sigma²/2 a la deriva. Al integrar hasta T, el incremento browniano tiene distribución normal de varianza T. Por tanto:

    S(T) = S(0) exp((mu - sigma²/2)T + sigma sqrt(T) Z)

En src/monte_carlo.cpp, terminal convierte esta ecuación en cálculo numérico; sample estima la media con Welford. Un par antitético usa Z y -Z, por lo que los dos caminos están correlacionados. La varianza se calcula sobre los promedios de pares independientes. Comprueba que sigma=0 elimina toda aleatoriedad.

C++: Market es un struct que agrupa parámetros. const Market& evita copiar el objeto y prohíbe modificarlo. std::span<const double> describe una secuencia contigua de números sin poseer ni copiar su memoria. std::vector posee los números. Las excepciones señalan entradas inválidas.

## 2. Valoración de una opción europea

Una call permite adquirir el activo al precio K al vencimiento. Su pago es max(S(T)-K,0). Una put paga max(K-S(T),0). En el modelo idealizado sin dividendos y con tipos constantes, la medida neutral al riesgo usa deriva r, no la deriva física mu. Descontamos el valor esperado por exp(-rT).

    d1 = (log(S/K)+(r+sigma²/2)T)/(sigma sqrt(T))
    d2 = d1 - sigma sqrt(T)
    C = S N(d1) - K exp(-rT) N(d2)
    P = K exp(-rT) N(-d2) - S N(-d1)

N es la CDF normal. En C++, cdf(x)=0.5*erfc(-x/sqrt(2)). La función black_scholes usa esta identidad; option_mc simula el pago y descuenta. Para S=K=100, r=.05, sigma=.2, T=1, el valor teórico de call es 10.45058 y put 5.57353. La diferencia equivale a S-K exp(-rT), una prueba de paridad.

Ejercicio: calcula a mano C-P=100-100 exp(-.05). Después prueba option_mc con T=0 y K=90. La call siempre vale 10.

Referencia: Black y Scholes (1973), https://doi.org/10.1086/260062.

## 3. Correlación, VaR y CVaR

El experimento utiliza tres activos ficticios. Los incrementos de log-retorno tienen covarianza anual Sigma. Si L es triangular inferior y LL^T=Sigma, y Z es un vector de tres normales independientes, LZ tiene covarianza Sigma. Implementamos Cholesky explícitamente para matrices 3x3; una matriz no definida positiva se rechaza.

    R_i = exp((mu_i - Sigma_ii/2)T + sqrt(T)(LZ)_i) - 1
    R_port = sum_i w_i R_i
    loss = -R_port

VaR95 es el cuantil empírico 0.95 de pérdidas. CVaR95 promedia la cola peor del 5%, incluyendo masa fraccionaria en el borde. Ejemplo: con pérdidas ordenadas [-0.2,-0.1,0.1,0.2] y alpha=.625, la cola tiene 1.5 observaciones equivalentes; CVaR=(.2+.5*.1)/1.5=.166667. Usar solo valores mayores que VaR daría otro resultado ante empates; por eso especificamos la masa exacta.

Enumeramos los 66 pesos no negativos que suman uno en pasos de 0.1. Seleccionamos el menor CVaR en 20,000 escenarios de calibración con retorno medio mínimo 5.5%. Evaluamos los pesos congelados en 50,000 escenarios de otra semilla. Es un óptimo exacto de la cuadrícula, no del continuo, y no es una propuesta de inversión. La restricción se aplica en calibración; no garantiza retorno futuro.

Referencia: Rockafellar y Uryasev, https://sites.math.washington.edu/~rtr/papers/rtr179-CVaR1.pdf.

## 4. Paralelismo y precisión

Un bucle serial calcula un resultado cada vez. parallel_sample divide los números en bloques fijos de 16,384. Cada trabajador calcula momentos locales sin compartir acumuladores. Luego el hilo principal los combina en orden fijo con la fórmula de Welford para dos muestras:

    delta = mean_B - mean_A
    M2 = M2_A + M2_B + delta² n_A n_B/(n_A+n_B)

El orden de combinación no cambia entre 1, 2, 4 u 8 trabajadores. Los resultados coinciden dentro de tolerancia con el bucle serial; la igualdad bit a bit frente a serial no es una meta. La sobrecarga de crear trabajadores puede superar el beneficio en trabajos pequeños. El benchmark mide cinco repeticiones; no presupone aceleración lineal.

C++: std::async(std::launch::async,...) ejecuta el trabajo; std::future::get espera y propaga excepciones. Cada bloque escribe en una posición distinta. No hay mutación simultánea del acumulador común.

Ejercicio: modifica el tamaño de bloque en finance.cpp y recompila. Compara medianas con el mismo número de caminos; evita comparar una sola medición.

## 5. Python usa C++ directamente

El archivo bindings.cpp expone clases y funciones del motor mediante pybind11. No se reimplementan las fórmulas. Los vectores/listas se convierten a std::vector; la conversión tiene costo y no es cero-copia. El GIL se libera solo durante el cálculo nativo, después de la conversión de argumentos.

    import axiom_native as axiom
    option = axiom.Option(100,100,.05,.2,1)
    print(axiom.black_scholes(option).call)

Ejecuta PYTHONPATH=build python scripts/python_example.py tras compilar con AXIOM_PYTHON=ON. Los bindings se comprueban con tests Python que llaman las mismas funciones C++ y verifican paridad, reducción y errores de entrada. Referencia de integración: https://pybind11.readthedocs.io/en/stable/compiling.html.

## 6. Cómo continuar aprendiendo

1. Cambia volatilidad y vencimiento y comprueba la sensibilidad de call y put.
2. Compara intervalos Monte Carlo al multiplicar el número de muestras por cuatro; el error estándar debe reducirse aproximadamente a la mitad.
3. Construye una matriz de covarianza distinta definida positiva; verifica LL^T.
4. Cambia alpha=.99 y explica por qué la estimación de cola se vuelve más incierta con la misma muestra.
5. Refina la cuadrícula de pesos y mide complejidad, tiempo y cambios de resultado en calibración, conservando otra muestra reservada.
6. Estudia reducción de varianza mediante control variates y quasi-Monte Carlo, opciones discretas y de barrera, simulación de volatilidad estocástica, calibración y benchmarking contra NumPy. Todos requieren nuevas pruebas matemáticas y evaluación independiente.
