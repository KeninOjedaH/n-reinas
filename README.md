# Agente de Búsqueda para el Problema de las N-Reinas

Este proyecto implementa agentes de búsqueda para resolver el problema de las N-Reinas utilizando diferentes enfoques de búsqueda, con una representación explícita del árbol de búsqueda, nodos, y criterios de finalización.

## Problema de las N-Reinas

El problema de las N-Reinas consiste en colocar N reinas en un tablero de ajedrez de tamaño N×N de manera que ninguna reina amenace a otra. Esto significa que no puede haber dos reinas en la misma fila, columna o diagonal.

## Estructura del Proyecto

### Componentes Principales

1. **Implementación del Árbol de Búsqueda**:
   - `arbol_busqueda.py`: Define las clases para representar estados, nodos, estructuras de datos para listas de nodos, y el árbol de búsqueda.

2. **Ejecutable Principal visual**:
   - `main.py`: Implementa la interfaz gráfica para visualizar los algoritmos de búsqueda y sus resultados.

3. **Análisis de Complejidad**:
   - `analisis_complejidad.py`: Herramienta para analizar empíricamente la complejidad de los algoritmos implementados.

## Implementación del Árbol de Búsqueda

### Elementos Principales

1. **EstadoTablero**: Representa un estado del tablero en el problema de las N-Reinas.
   - Atributos: tablero, tamaño, fila actual
   - Métodos: verificación de validez, generación de sucesores, etc.

2. **Nodo**: Representa un nodo en el árbol de búsqueda.
   - Atributos:
     - Estado asociado
     - Nodo padre
     - Operador aplicado (acción que llevó a este nodo)
     - Profundidad en el árbol
     - Costo acumulado
     - Heurística
     - Lista de hijos
     - Tiempo de creación
   - Métodos:
     - Generación de hijos
     - Recuperación del camino desde la raíz
     - Comparación para colas de prioridad

3. **ListaNodos**: Implementa estructuras de datos para gestionar listas de nodos.
   - Tipos:
     - Lista (para nodos cerrados)
     - Cola (para búsqueda en amplitud)
     - Pila (para búsqueda en profundidad)
     - Cola de prioridad (para búsqueda del mejor primero)

4. **ArbolBusqueda**: Implementa el árbol de búsqueda completo.
   - Atributos:
     - Nodo raíz
     - Listas de nodos abiertos y cerrados
     - Criterios de finalización (máximo de nodos, profundidad máxima, tiempo límite)
     - Métricas (nodos generados, expandidos, tiempo, etc.)
   - Métodos:
     - Algoritmos de búsqueda (amplitud, profundidad, mejor primero)
     - Visualización del árbol
     - Generación de métricas

## Criterios de Finalización

Los algoritmos terminan su ejecución cuando se cumple alguna de estas condiciones:

1. Se encuentra una solución
2. Se alcanza el número máximo de nodos explorados
3. Se alcanza la profundidad máxima permitida
4. Se excede el tiempo límite de ejecución

Si alguna de estas condiciones se cumple, el programa termina y entrega el mejor resultado encontrado hasta el momento.

## Métricas y Análisis

El programa proporciona las siguientes métricas:

1. Ruta de solución: secuencia de estados y operadores desde el estado inicial hasta la solución
2. Número de nodos abiertos y cerrados
3. Factor de ramificación bruto (promedio de hijos por nodo expandido)
4. Factor de ramificación efectivo (calculado a partir del número total de nodos y la profundidad de la solución)
5. Tiempo de ejecución
6. Análisis de complejidad temporal y espacial

## Algoritmos Implementados

1. **Búsqueda en Amplitud**:
   - Expande los nodos por niveles, de menor a mayor profundidad
   - Completo: Sí (encuentra una solución si existe, asumiendo memoria infinita)
   - Óptimo: Sí (encuentra la solución con menor número de pasos)

2. **Búsqueda en Profundidad**:
   - Expande primero los nodos más profundos
   - Completo: Sí (con control de ciclos o límite de profundidad)
   - Óptimo: No (puede encontrar soluciones con más pasos que el óptimo)

3. **Búsqueda del Mejor Primero**:
   - Expande los nodos según una función de evaluación (heurística)
   - Completo: Depende de la implementación
   - Óptimo: Depende de la heurística

## Uso del Programa

### Instalación

1. Tener Python 3.6 o superior instalado
2. Instalar las dependencias necesarias:

```
pip install -r requirements.txt
```

### Ejecutar el Programa Visual

```
python main.py
```

Este comando iniciará la interfaz gráfica donde puedes:
- Seleccionar el tamaño del tablero (N)
- Configurar parámetros del algoritmo (nodos máximos, profundidad máxima, tiempo límite)
- Ejecutar diferentes algoritmos de búsqueda
- Visualizar la solución paso a paso
- Ver métricas de rendimiento

### Ejecutar el Análisis de Complejidad

```
python analisis_complejidad.py
```

Este comando ejecutará una batería de pruebas para diferentes tamaños de tablero y algoritmos, y generará:
- Un análisis de la complejidad temporal y espacial
- Gráficos comparativos
- Un archivo CSV con los resultados detallados

## Análisis de Complejidad

### Teórico

- Espacio de estados: O(N^N)
- Factor de ramificación máximo: N (en cada nivel se puede colocar una reina en N posiciones)
- Profundidad máxima: N (se colocan N reinas)

### Empírico

El script `analisis_complejidad.py` realiza un análisis empírico de la complejidad, ajustando diferentes funciones (O(n), O(n²), O(n³), O(2^n), O(n!)) a los datos obtenidos.

## Notas Importantes

1. Para tableros grandes (N > 15), la búsqueda puede consumir mucha memoria y tiempo.
2. La visualización del árbol completo puede ser muy pesada para árboles grandes. Se limita a mostrar sólo una parte del árbol en estos casos.
3. La búsqueda en profundidad suele ser más eficiente en espacio pero menos óptima en términos de la solución encontrada.

## Ejemplos

Se incluyen ejemplos de ejecución para casos "de juguete" (N pequeño) que permiten verificar el funcionamiento correcto del algoritmo.

## Requisitos

- Python 3.6+
- Pygame
- Matplotlib
- NetworkX
- Pandas
- Numpy

## Archivos CSV de solución

- Por cada ejecución de un algoritmo de búsqueda, se guarda automáticamente un archivo CSV en la carpeta `soluciones/` con la ruta de la solución encontrada (estado anterior, operador, estado nuevo, profundidad) y en la ruta  `soluciones/graficos` están los grafos por cada solución encontrada. El nombre del archivo indica el algoritmo y el tamaño del tablero.
- Esto permite un análisis más preciso del comportamiento de los algoritmos y facilita la revisión de los pasos seguidos para llegar a la solución. 

## Autor

Kenin Ojeda