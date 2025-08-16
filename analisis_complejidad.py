"""
Script para analizar la complejidad de los algoritmos de búsqueda
en el problema de las N-Reinas.
"""

import time
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from arbol_busqueda import ArbolBusqueda

def ejecutar_prueba(n, algoritmo, max_nodos=100000, max_profundidad=None, tiempo_limite=120):
    """
    Ejecuta una prueba para un tamaño de tablero y algoritmo específicos.
    Solo profundidad.
    
    Args:
        n (int): Tamaño del tablero
        algoritmo (str): Nombre del algoritmo a ejecutar ('profundidad')
        max_nodos (int, opcional): Número máximo de nodos a explorar
        max_profundidad (int, opcional): Profundidad máxima a explorar (por defecto n*2)
        tiempo_limite (int, opcional): Tiempo límite de ejecución en segundos
        
    Returns:
        dict: Resultados de la prueba
    """
    if max_profundidad is None:
        max_profundidad = n * 2
    
    print(f"\nEjecutando prueba para N={n}, algoritmo={algoritmo}")
    
    arbol = ArbolBusqueda(n, max_nodos, max_profundidad, tiempo_limite)
    
    inicio = time.time()
    
    if algoritmo == 'profundidad':
        nodo_solucion, metricas, todas_las_soluciones = arbol.busqueda_profundidad()
    else:
        raise ValueError(f"Algoritmo no válido: {algoritmo}")
    
    tiempo_total = time.time() - inicio
    
    # Agregar tiempo total exacto a las métricas
    metricas['tiempo_total_exacto'] = tiempo_total
    
    # Mostrar resultados
    print(f"  Solución encontrada: {'Sí' if metricas['solucion_encontrada'] else 'No'}")
    print(f"  Nodos generados: {metricas['nodos_generados']}")
    print(f"  Nodos expandidos: {metricas['nodos_expandidos']}")
    print(f"  Tiempo total: {tiempo_total:.4f} s")
    print(f"  Factor de ramificación: {metricas['factor_ramificacion']:.4f}")
    print(f"  Factor de ramificación efectivo: {metricas['factor_ramificacion_efectivo']:.4f}")
    print(f"  Total de soluciones encontradas: {len(todas_las_soluciones)}")
    
    if nodo_solucion:
        print(f"  Profundidad de la solución: {nodo_solucion.profundidad}")
    
    resultado = {
        'n': n,
        'algoritmo': algoritmo,
        'solucion_encontrada': metricas['solucion_encontrada'],
        'nodos_generados': metricas['nodos_generados'],
        'nodos_expandidos': metricas['nodos_expandidos'],
        'nodos_abiertos': metricas['nodos_abiertos'],
        'nodos_cerrados': metricas['nodos_cerrados'],
        'tiempo_total': tiempo_total,
        'factor_ramificacion': metricas['factor_ramificacion'],
        'factor_ramificacion_efectivo': metricas['factor_ramificacion_efectivo'],
        'profundidad_solucion': nodo_solucion.profundidad if nodo_solucion else None,
        'total_soluciones': len(todas_las_soluciones)
    }
    
    return resultado

def ejecutar_baterias_pruebas(n_valores, max_nodos=100000, tiempo_limite=120):
    """
    Ejecuta una batería de pruebas solo para búsqueda en profundidad.
    
    Args:
        n_valores (list): Lista de tamaños de tablero a probar
        max_nodos (int, opcional): Número máximo de nodos a explorar
        tiempo_limite (int, opcional): Tiempo límite de ejecución en segundos
        
    Returns:
        pd.DataFrame: DataFrame con los resultados de las pruebas
    """
    resultados = []
    
    for n in n_valores:
        try:
            resultado = ejecutar_prueba(n, 'profundidad', max_nodos, n*2, tiempo_limite)
            resultados.append(resultado)
        except Exception as e:
            print(f"Error en prueba para N={n}, algoritmo=profundidad: {e}")
            # Agregar un resultado con error
            resultados.append({
                'n': n,
                'algoritmo': 'profundidad',
                'solucion_encontrada': False,
                'nodos_generados': 0,
                'nodos_expandidos': 0,
                'nodos_abiertos': 0,
                'nodos_cerrados': 0,
                'tiempo_total': 0,
                'factor_ramificacion': 0,
                'factor_ramificacion_efectivo': 0,
                'profundidad_solucion': None,
                'error': str(e)
            })
    
    # Convertir resultados a DataFrame
    df = pd.DataFrame(resultados)
    
    # Guardar resultados en CSV
    df.to_csv('soluciones/resultados_pruebas.csv', index=False)
    
    return df

def analizar_complejidad(df):
    """
    Analiza la complejidad de los algoritmos a partir de los resultados de las pruebas.
    
    Args:
        df (pd.DataFrame): DataFrame con los resultados de las pruebas
        
    Returns:
        dict: Análisis de complejidad para cada algoritmo
    """
    analisis = {}
    
    for algoritmo in df['algoritmo'].unique():
        df_alg = df[df['algoritmo'] == algoritmo]
        
        if len(df_alg) < 3:  # Necesitamos al menos 3 puntos para el análisis
            continue
        
        # Ajuste para complejidad temporal (tiempo vs n)
        n_valores = df_alg['n'].values
        tiempos = df_alg['tiempo_total'].values
        
        # Ajuste para complejidad espacial (nodos generados vs n)
        nodos = df_alg['nodos_generados'].values
        
        # Funciones para ajustar (O(n), O(n^2), O(n^3), O(2^n), O(n!))
        funcs = {
            'O(n)': lambda x, a: a * x,
            'O(n^2)': lambda x, a: a * x**2,
            'O(n^3)': lambda x, a: a * x**3,
            'O(2^n)': lambda x, a: a * 2**x,
            'O(n!)': lambda x, a: a * np.array([np.math.factorial(int(xi)) for xi in x])
        }
        
        # Encontrar el mejor ajuste para la complejidad temporal
        mejor_r2_tiempo = -float('inf')
        mejor_func_tiempo = None
        
        for nombre, func in funcs.items():
            try:
                # Ajustar curva
                params, _ = np.polyfit(n_valores, tiempos, 1, full=True)
                a = params[0]
                
                # Calcular R^2
                y_pred = func(n_valores, a)
                ss_tot = np.sum((tiempos - np.mean(tiempos))**2)
                ss_res = np.sum((tiempos - y_pred)**2)
                r2 = 1 - (ss_res / ss_tot) if ss_tot != 0 else 0
                
                if r2 > mejor_r2_tiempo:
                    mejor_r2_tiempo = r2
                    mejor_func_tiempo = nombre
            except:
                continue
        
        # Encontrar el mejor ajuste para la complejidad espacial
        mejor_r2_espacio = -float('inf')
        mejor_func_espacio = None
        
        for nombre, func in funcs.items():
            try:
                # Ajustar curva
                params, _ = np.polyfit(n_valores, nodos, 1, full=True)
                a = params[0]
                
                # Calcular R^2
                y_pred = func(n_valores, a)
                ss_tot = np.sum((nodos - np.mean(nodos))**2)
                ss_res = np.sum((nodos - y_pred)**2)
                r2 = 1 - (ss_res / ss_tot) if ss_tot != 0 else 0
                
                if r2 > mejor_r2_espacio:
                    mejor_r2_espacio = r2
                    mejor_func_espacio = nombre
            except:
                continue
        
        analisis[algoritmo] = {
            'complejidad_temporal': mejor_func_tiempo,
            'r2_temporal': mejor_r2_tiempo,
            'complejidad_espacial': mejor_func_espacio,
            'r2_espacial': mejor_r2_espacio
        }
    
    return analisis

def graficar_resultados(df):
    """
    Genera gráficos a partir de los resultados de las pruebas.
    
    Args:
        df (pd.DataFrame): DataFrame con los resultados de las pruebas
    """
    # Crear figura con subplots
    fig, axs = plt.subplots(2, 2, figsize=(14, 10))
    
    # Gráfico 1: Tiempo vs N
    ax = axs[0, 0]
    for algoritmo in df['algoritmo'].unique():
        df_alg = df[df['algoritmo'] == algoritmo]
        ax.plot(df_alg['n'], df_alg['tiempo_total'], 'o-', label=algoritmo)
    
    ax.set_xlabel('N (Tamaño del tablero)')
    ax.set_ylabel('Tiempo (s)')
    ax.set_title('Tiempo de ejecución vs Tamaño del tablero')
    ax.legend()
    ax.grid(True)
    
    # Gráfico 2: Nodos generados vs N
    ax = axs[0, 1]
    for algoritmo in df['algoritmo'].unique():
        df_alg = df[df['algoritmo'] == algoritmo]
        ax.plot(df_alg['n'], df_alg['nodos_generados'], 'o-', label=algoritmo)
    
    ax.set_xlabel('N (Tamaño del tablero)')
    ax.set_ylabel('Nodos generados')
    ax.set_title('Nodos generados vs Tamaño del tablero')
    ax.legend()
    ax.grid(True)
    
    # Gráfico 3: Factor de ramificación vs N
    ax = axs[1, 0]
    for algoritmo in df['algoritmo'].unique():
        df_alg = df[df['algoritmo'] == algoritmo]
        ax.plot(df_alg['n'], df_alg['factor_ramificacion'], 'o-', label=algoritmo)
    
    ax.set_xlabel('N (Tamaño del tablero)')
    ax.set_ylabel('Factor de ramificación')
    ax.set_title('Factor de ramificación vs Tamaño del tablero')
    ax.legend()
    ax.grid(True)
    
    # Gráfico 4: Factor de ramificación efectivo vs N
    ax = axs[1, 1]
    for algoritmo in df['algoritmo'].unique():
        df_alg = df[df['algoritmo'] == algoritmo]
        ax.plot(df_alg['n'], df_alg['factor_ramificacion_efectivo'], 'o-', label=algoritmo)
    
    ax.set_xlabel('N (Tamaño del tablero)')
    ax.set_ylabel('Factor de ramificación efectivo')
    ax.set_title('Factor de ramificación efectivo vs Tamaño del tablero')
    ax.legend()
    ax.grid(True)
    
    plt.tight_layout()
    plt.savefig('soluciones/resultados_graficos.png')
    plt.close()

if __name__ == "__main__":
    print("Análisis de complejidad del problema de las N-Reinas")
    print("====================================================")
    
    # Solicitar parámetros
    n_min = 4
    n_max = 12
    paso = 2
    
    try:
        n_min = int(input(f"Valor mínimo de N (predeterminado: {n_min}): ") or n_min)
        n_max = int(input(f"Valor máximo de N (predeterminado: {n_max}): ") or n_max)
        paso = int(input(f"Paso (predeterminado: {paso}): ") or paso)
    except ValueError:
        print("Entrada inválida. Usando valores predeterminados.")
    
    n_valores = list(range(n_min, n_max + 1, paso))
    max_nodos = 100000
    tiempo_limite = 120
    
    try:
        max_nodos = int(input(f"Número máximo de nodos (predeterminado: {max_nodos}): ") or max_nodos)
        tiempo_limite = int(input(f"Tiempo límite en segundos (predeterminado: {tiempo_limite}): ") or tiempo_limite)
    except ValueError:
        print("Entrada inválida. Usando valores predeterminados.")
    
    # Ejecutar pruebas
    print("\nEjecutando batería de pruebas...")
    df = ejecutar_baterias_pruebas(n_valores, max_nodos, tiempo_limite)
    
    # Analizar complejidad
    print("\nAnalizando complejidad...")
    analisis = analizar_complejidad(df)
    
    # Mostrar análisis
    print("\nResultados del análisis de complejidad:")
    for algoritmo, resultado in analisis.items():
        print(f"\n{algoritmo}:")
        print(f"  Complejidad temporal: {resultado['complejidad_temporal']} (R² = {resultado['r2_temporal']:.4f})")
        print(f"  Complejidad espacial: {resultado['complejidad_espacial']} (R² = {resultado['r2_espacial']:.4f})")
    
    # Generar gráficos
    print("\nGenerando gráficos...")
    graficar_resultados(df)
    
    print("\nResultados guardados en 'soluciones/resultados_pruebas.csv' y 'soluciones/resultados_graficos.png'")
    
    # Mostrar resumen de cantidad de soluciones por N
    print("\nResumen de cantidad de soluciones encontradas por N:")
    for n in n_valores:
        total = df[df['n'] == n]['total_soluciones'].values
        if len(total) > 0:
            print(f"  N={n}: {total[0]} soluciones")
    
    # Mostrar resultados de completitud y optimalidad
    print("\nAnálisis de completitud y optimalidad:")
    print("---------------------------------------")
    
    print("Búsqueda en Profundidad:")
    print("  Completitud: Sí, siempre encuentra una solución si existe (con control de ciclos)")
    print("  Optimalidad: No, puede encontrar soluciones con más pasos que el óptimo")
    
    print("\nResultados guardados en 'soluciones/resultados_pruebas.csv'") 