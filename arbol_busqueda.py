"""
Módulo que implementa la estructura de árbol de búsqueda y nodos para el problema de las N-Reinas.
Define clases para los nodos del árbol, el árbol de búsqueda y las estructuras de datos para listas abiertas y cerradas.
"""

import time
import heapq
from collections import deque
import matplotlib.pyplot as plt
import networkx as nx
import os
import pandas as pd

class EstadoTablero:
    """
    Representa el estado de un tablero en el problema de las N-Reinas.
    """
    
    def __init__(self, n, tablero=None):
        """
        Inicializa el estado del tablero.
        
        Args:
            n (int): Tamaño del tablero (número de reinas)
            tablero (list, opcional): Estado del tablero. Si es None, se crea un tablero vacío.
        """
        self.n = n
        if tablero is None:
            self.tablero = [-1] * n  # Inicialmente, no hay reinas colocadas
        else:
            self.tablero = tablero.copy()
        
        # La fila actual es la primera fila donde el valor es -1 (no hay reina colocada)
        self.fila_actual = 0
        while self.fila_actual < n and self.tablero[self.fila_actual] != -1:
            self.fila_actual += 1
    
    def copiar(self):
        """
        Crea una copia del estado actual.
        
        Returns:
            EstadoTablero: Una copia del estado actual
        """
        nuevo_estado = EstadoTablero(self.n, self.tablero)
        return nuevo_estado
    
    def es_valido(self, fila, columna):
        """
        Verifica si es válido colocar una reina en la posición (fila, columna).
        
        Args:
            fila (int): Fila donde se quiere colocar la reina
            columna (int): Columna donde se quiere colocar la reina
            
        Returns:
            bool: True si es válido colocar la reina, False en caso contrario
        """
        # Verificar conflictos con reinas ya colocadas
        for i in range(fila):
            # Verificar la misma columna
            if self.tablero[i] == columna:
                return False
            
            # Verificar diagonales
            if abs(self.tablero[i] - columna) == abs(i - fila):
                return False
        
        return True
    
    def colocar_reina(self, columna):
        """
        Coloca una reina en la fila actual y la columna especificada.
        
        Args:
            columna (int): Columna donde colocar la reina
            
        Returns:
            EstadoTablero: Nuevo estado con la reina colocada
        """
        if self.fila_actual >= self.n:
            return None  # No se pueden colocar más reinas
        
        if not self.es_valido(self.fila_actual, columna):
            return None  # No es válido colocar la reina en esta posición
        
        nuevo_estado = self.copiar()
        nuevo_estado.tablero[self.fila_actual] = columna
        
        # Actualizar la fila actual
        nuevo_estado.fila_actual += 1
        while nuevo_estado.fila_actual < self.n and nuevo_estado.tablero[nuevo_estado.fila_actual] != -1:
            nuevo_estado.fila_actual += 1
        
        return nuevo_estado
    
    def generar_sucesores(self):
        """
        Genera todos los posibles estados sucesores válidos desde el estado actual.
        
        Returns:
            list: Lista de tuplas (operador, nuevo_estado) donde operador es la columna donde se colocó la reina
        """
        sucesores = []
        
        if self.fila_actual >= self.n:
            return sucesores  # No se pueden generar más sucesores
        
        # Intentar colocar la reina en cada columna de la fila actual
        for columna in range(self.n):
            nuevo_estado = self.colocar_reina(columna)
            if nuevo_estado:
                sucesores.append((columna, nuevo_estado))
        
        return sucesores
    
    def es_solucion(self):
        """
        Verifica si el estado actual es una solución al problema.
        
        Returns:
            bool: True si todas las reinas están colocadas, False en caso contrario
        """
        return self.fila_actual >= self.n and -1 not in self.tablero
    
    def __str__(self):
        """
        Representación en cadena del estado.
        
        Returns:
            str: Representación en cadena del estado
        """
        return str(self.tablero)
    
    def __eq__(self, otro):
        """
        Compara si dos estados son iguales.
        
        Args:
            otro (EstadoTablero): Estado a comparar
            
        Returns:
            bool: True si los estados son iguales, False en caso contrario
        """
        if not isinstance(otro, EstadoTablero):
            return False
        return self.tablero == otro.tablero
    
    def __hash__(self):
        """
        Calcula el hash del estado para poder usarlo como clave en diccionarios.
        
        Returns:
            int: Hash del estado
        """
        return hash(tuple(self.tablero))


class Nodo:
    """
    Representa un nodo en el árbol de búsqueda.
    """
    
    def __init__(self, estado, padre=None, operador=None, profundidad=0, costo=0):
        """
        Inicializa un nodo del árbol de búsqueda.
        
        Args:
            estado (EstadoTablero): Estado asociado al nodo
            padre (Nodo, opcional): Nodo padre. Si es None, es el nodo raíz.
            operador (int, opcional): Operador que generó este nodo desde el padre (columna donde se colocó la reina)
            profundidad (int, opcional): Profundidad del nodo en el árbol
            costo (int, opcional): Costo acumulado para llegar a este nodo
        """
        self.estado = estado
        self.padre = padre
        self.operador = operador
        self.profundidad = profundidad
        self.costo = costo
        self.hijos = []
        self.tiempo_creacion = time.time()
        
        # Número de reinas mal colocadas (heurística simple)
        self.heuristica = estado.n - estado.fila_actual
    
    def agregar_hijo(self, hijo):
        """
        Agrega un nodo hijo a este nodo.
        
        Args:
            hijo (Nodo): Nodo hijo a agregar
        """
        self.hijos.append(hijo)
    
    def generar_hijos(self):
        """
        Genera todos los nodos hijos posibles a partir de este nodo.
        
        Returns:
            list: Lista de nodos hijos generados
        """
        sucesores = self.estado.generar_sucesores()
        hijos = []
        
        for operador, nuevo_estado in sucesores:
            hijo = Nodo(
                estado=nuevo_estado,
                padre=self,
                operador=operador,
                profundidad=self.profundidad + 1,
                costo=self.costo + 1
            )
            self.agregar_hijo(hijo)
            hijos.append(hijo)
        
        return hijos
    
    def obtener_camino(self):
        """
        Reconstruye el camino desde el nodo raíz hasta este nodo.
        
        Returns:
            list: Lista de tuplas (estado_anterior, operador, estado_nuevo)
        """
        camino = []
        nodo_actual = self
        
        while nodo_actual.padre:
            camino.append((nodo_actual.padre.estado, nodo_actual.operador, nodo_actual.estado))
            nodo_actual = nodo_actual.padre
        
        # Invertir el camino para que vaya desde la raíz hasta el nodo actual
        camino.reverse()
        return camino
    
    def __lt__(self, otro):
        """
        Comparador para usar en colas de prioridad.
        
        Args:
            otro (Nodo): Nodo a comparar
            
        Returns:
            bool: True si este nodo tiene menor valor de (f = costo + heurística) que el otro
        """
        return (self.costo + self.heuristica) < (otro.costo + otro.heuristica)


class ListaNodos:
    """
    Implementa una estructura de datos para gestionar listas de nodos.
    Puede funcionar como lista abierta, cerrada o frontera.
    """
    
    def __init__(self, tipo="lista"):
        """
        Inicializa la estructura de datos para almacenar nodos.
        
        Args:
            tipo (str, opcional): Tipo de estructura. Puede ser "lista", "cola", "pila", "prioridad" o "conjunto".
        """
        self.tipo = tipo
        
        if tipo == "lista":
            self.nodos = []
        elif tipo == "cola":
            self.nodos = deque()
        elif tipo == "pila":
            self.nodos = []
        elif tipo == "prioridad":
            self.nodos = []
            self.conjunto = set()  # Para búsqueda rápida
        elif tipo == "conjunto":
            self.nodos = set()  # Usar set para almacenar nodos
        else:
            raise ValueError(f"Tipo de lista no válido: {tipo}")
    
    def agregar(self, nodo):
        """
        Agrega un nodo a la estructura.
        
        Args:
            nodo (Nodo): Nodo a agregar
            
        Returns:
            bool: True si el nodo se agregó correctamente, False si ya existía
        """
        if self.tipo == "lista":
            self.nodos.append(nodo)
            return True
        elif self.tipo == "cola":
            self.nodos.append(nodo)
            return True
        elif self.tipo == "pila":
            self.nodos.append(nodo)
            return True
        elif self.tipo == "prioridad":
            estado_hash = hash(nodo.estado)
            if estado_hash in self.conjunto:
                return False
            heapq.heappush(self.nodos, nodo)
            self.conjunto.add(estado_hash)
            return True
        elif self.tipo == "conjunto":
            estado_hash = hash(nodo.estado)
            if estado_hash in self.nodos:
                return False
            self.nodos.add(estado_hash)
            return True
    
    def esta_vacia(self):
        """
        Verifica si la estructura está vacía.
        
        Returns:
            bool: True si está vacía, False en caso contrario
        """
        return len(self.nodos) == 0
    
    def obtener(self):
        """
        Obtiene y elimina un nodo de la estructura según su tipo.
        
        Returns:
            Nodo: Nodo obtenido
        """
        if self.esta_vacia():
            return None
        
        if self.tipo == "lista":
            return self.nodos.pop(0)
        elif self.tipo == "cola":
            return self.nodos.popleft()
        elif self.tipo == "pila":
            return self.nodos.pop()
        elif self.tipo == "prioridad":
            nodo = heapq.heappop(self.nodos)
            self.conjunto.remove(hash(nodo.estado))
            return nodo
        elif self.tipo == "conjunto":
            # Para conjunto, no podemos obtener un nodo específico
            # ya que solo almacenamos hashes de estados
            return None
    
    def contiene(self, estado):
        """
        Verifica si un estado está presente en algún nodo de la estructura.
        
        Args:
            estado (EstadoTablero): Estado a buscar
            
        Returns:
            bool: True si el estado está presente, False en caso contrario
        """
        if self.tipo == "prioridad":
            return hash(estado) in self.conjunto
        elif self.tipo == "conjunto":
            return hash(estado) in self.nodos
        
        for nodo in self.nodos:
            if nodo.estado == estado:
                return True
        return False
    
    def tamanio(self):
        """
        Retorna el número de nodos en la estructura.
        
        Returns:
            int: Número de nodos
        """
        return len(self.nodos)


class ArbolBusqueda:
    """
    Implementa el árbol de búsqueda para el problema de las N-Reinas.
    """
    
    def __init__(self, n, max_nodos=10000, max_profundidad=100, tiempo_limite=60):
        """
        Inicializa el árbol de búsqueda.
        
        Args:
            n (int): Tamaño del tablero (número de reinas)
            max_nodos (int): Número máximo de nodos a generar
            max_profundidad (int): Profundidad máxima de búsqueda
            tiempo_limite (int): Tiempo límite en segundos para la búsqueda
        """
        self.n = n
        self.max_nodos = max_nodos
        self.max_profundidad = max_profundidad
        self.tiempo_limite = tiempo_limite
        
        # Inicializar estado inicial
        self.estado_inicial = EstadoTablero(n)
        
        # Inicializar nodo raíz
        self.raiz = Nodo(self.estado_inicial)
        
        # Inicializar contadores y métricas
        self.nodos_generados = 0
        self.nodos_expandidos = 0
        self.tiempo_inicio = 0
        self.tiempo_fin = 0
        
        # Inicializar listas abiertas y cerradas
        self.lista_abierta = ListaNodos(tipo="pila")  # Para búsqueda en profundidad
        self.lista_cerrada = ListaNodos(tipo="conjunto")
        
        # Inicializar mejor solución encontrada
        self.mejor_solucion = None
        self.mejor_costo = float('inf')
        
        # Inicializar grafo para visualización
        self.grafo = nx.DiGraph()
        self._agregar_nodo_grafo(self.raiz)
        
        # Inicializar lista para guardar todas las soluciones
        self.todas_las_soluciones = []
        
        self.max_nodos_abiertos = 0  # Nuevo atributo para el máximo de nodos abiertos
    
    def _guardar_ruta_solucion_csv(self, algoritmo):
        """
        Guarda todas las rutas de las soluciones en un archivo CSV.
        """
        if not self.todas_las_soluciones:
            return
        import pandas as pd
        import os
        # Crear directorio si no existe
        if not os.path.exists('soluciones'):
            os.makedirs('soluciones')
        datos = []
        for idx, nodo_solucion in enumerate(self.todas_las_soluciones, 1):
            ruta = nodo_solucion.obtener_camino()
            for paso, (estado_anterior, operador, estado_nuevo) in enumerate(ruta):
                datos.append({
                    'Solucion': idx,
                    'Paso': paso+1,
                    'Estado_Anterior': str(estado_anterior),
                    'Operador': operador,
                    'Estado_Nuevo': str(estado_nuevo)
                })
            # Agregar el estado final explícitamente
            datos.append({
                'Solucion': idx,
                'Paso': len(ruta)+1,
                'Estado_Anterior': str(ruta[-1][2]) if ruta else '',
                'Operador': '',
                'Estado_Nuevo': str(nodo_solucion.estado)
            })
        df = pd.DataFrame(datos)
        nombre_archivo = f'soluciones/ruta_solucion_profundidad_{self.n}reinas.csv'
        df.to_csv(nombre_archivo, index=False)
        print(f"Todas las rutas de soluciones guardadas en: {nombre_archivo}")
    
    def busqueda_profundidad(self):
        """
        Implementa la búsqueda en profundidad para encontrar todas las soluciones.
        Returns:
            tuple: (primer_nodo_solucion, metricas, lista_todas_las_soluciones)
        """
        self.nodos_generados = 0
        self.nodos_expandidos = 0
        self.lista_abierta = ListaNodos(tipo="pila")
        self.lista_cerrada = ListaNodos(tipo="conjunto")
        self.mejor_solucion = None
        self.mejor_costo = float('inf')
        self.todas_las_soluciones = []
        self.tiempo_inicio = time.time()
        self.max_nodos_abiertos = 0
        self.lista_abierta.agregar(self.raiz)
        self.nodos_generados += 1
        self.max_nodos_abiertos = max(self.max_nodos_abiertos, self.lista_abierta.tamanio())
        while not self.lista_abierta.esta_vacia():
            if self._verificar_criterios_finalizacion():
                break
            nodo_actual = self.lista_abierta.obtener()
            if nodo_actual.estado.es_solucion():
                self.todas_las_soluciones.append(nodo_actual)
                if self.mejor_solucion is None:
                    self.mejor_solucion = nodo_actual
                    self.mejor_costo = nodo_actual.costo
                continue
            if nodo_actual.estado.fila_actual < self.n:
                hijos = nodo_actual.generar_hijos()
                self.nodos_expandidos += 1
                for hijo in hijos:
                    if not self.lista_cerrada.contiene(hijo.estado):
                        self.lista_abierta.agregar(hijo)
                        self.nodos_generados += 1
                        self._agregar_nodo_grafo(hijo)
                        self.max_nodos_abiertos = max(self.max_nodos_abiertos, self.lista_abierta.tamanio())
            self.lista_cerrada.agregar(nodo_actual)
        self.tiempo_fin = time.time()
        metricas = self._generar_metricas()
        self._guardar_ruta_solucion_csv("profundidad")
        return self.mejor_solucion, metricas, self.todas_las_soluciones
    
    def _verificar_criterios_finalizacion(self):
        """
        Verifica si se han alcanzado los criterios de finalización.
        
        Returns:
            bool: True si se debe finalizar la búsqueda, False en caso contrario
        """
        tiempo_actual = time.time()
        if tiempo_actual - self.tiempo_inicio > self.tiempo_limite:
            print("Tiempo límite alcanzado")
            return True
        
        if self.nodos_generados >= self.max_nodos:
            print("Número máximo de nodos alcanzado")
            return True
        
        return False
    
    def _actualizar_mejor_solucion(self, nodo):
        """
        Actualiza la mejor solución encontrada si el nodo actual es mejor.
        
        Args:
            nodo (Nodo): Nodo a evaluar como posible mejor solución
        """
        if nodo.costo < self.mejor_costo:
            self.mejor_solucion = nodo
            self.mejor_costo = nodo.costo
    
    def _generar_metricas(self):
        """
        Genera las métricas de la búsqueda.
        
        Returns:
            dict: Diccionario con las métricas de la búsqueda
        """
        tiempo_total = self.tiempo_fin - self.tiempo_inicio
        
        # Calcular factor de ramificación
        if self.nodos_expandidos > 0:
            factor_ramificacion = (self.nodos_generados - 1) / self.nodos_expandidos
        else:
            factor_ramificacion = 0
        
        # Calcular factor de ramificación efectivo
        factor_ramificacion_efectivo = self._calcular_factor_ramificacion_efectivo(
            self.nodos_generados,
            self.max_profundidad
        )
        
        return {
            'nodos_generados': self.nodos_generados,
            'nodos_expandidos': self.nodos_expandidos,
            'nodos_abiertos': self.max_nodos_abiertos,
            'nodos_cerrados': self.lista_cerrada.tamanio(),
            'tiempo_total': tiempo_total,
            'factor_ramificacion': factor_ramificacion,
            'factor_ramificacion_efectivo': factor_ramificacion_efectivo,
            'solucion_encontrada': self.mejor_solucion is not None,
            'total_soluciones': len(self.todas_las_soluciones)
        }
    
    def _calcular_factor_ramificacion_efectivo(self, N, d, precision=0.01):
        """
        Calcula el factor de ramificación efectivo usando el método de bisección.
        
        Args:
            N (int): Número total de nodos generados
            d (int): Profundidad de la solución
            precision (float): Precisión deseada en el cálculo
            
        Returns:
            float: Factor de ramificación efectivo
        """
        def f(b):
            return (b ** (d + 1) - 1) / (b - 1) - N
        
        # Método de bisección
        a, b = 1.0, 2.0
        while b - a > precision:
            c = (a + b) / 2
            if f(c) < 0:
                a = c
            else:
                b = c
        
        return (a + b) / 2
    
    def _agregar_nodo_grafo(self, nodo):
        """
        Agrega un nodo al grafo de visualización.
        
        Args:
            nodo (Nodo): Nodo a agregar al grafo
        """
        # Agregar nodo al grafo
        self.grafo.add_node(
            id(nodo),
            estado=str(nodo.estado),
            profundidad=nodo.profundidad,
            costo=nodo.costo
        )
        
        # Agregar arco si tiene padre
        if nodo.padre:
            self.grafo.add_edge(id(nodo.padre), id(nodo))
    
    def visualizar_arbol(self, max_nodos=50):
        """
        Visualiza el árbol de búsqueda usando NetworkX y Matplotlib.
        Genera una imagen por cada solución encontrada.
        
        Args:
            max_nodos (int): Número máximo de nodos a visualizar
        """
        if self.grafo.number_of_nodes() == 0:
            print("No hay nodos para visualizar")
            return
        
        # Crear directorio para gráficos si no existe
        if not os.path.exists('soluciones/graficos'):
            os.makedirs('soluciones/graficos')
        
        # Para cada solución, crear un subgrafo que contenga solo los nodos en el camino a la solución
        for idx, nodo_solucion in enumerate(self.todas_las_soluciones, 1):
            # Crear un nuevo grafo para esta solución
            grafo_solucion = nx.DiGraph()
            
            # Obtener el camino a la solución
            camino = nodo_solucion.obtener_camino()
            
            # Agregar nodos y arcos del camino al nuevo grafo
            for paso in camino:
                estado_anterior, operador, estado_nuevo = paso
                # Agregar nodo del estado anterior si no existe
                if not grafo_solucion.has_node(str(estado_anterior)):
                    grafo_solucion.add_node(str(estado_anterior), estado=str(estado_anterior))
                # Agregar nodo del estado nuevo
                grafo_solucion.add_node(str(estado_nuevo), estado=str(estado_nuevo))
                # Agregar arco entre los estados
                grafo_solucion.add_edge(str(estado_anterior), str(estado_nuevo))
            
            # Crear figura
            plt.figure(figsize=(12, 8))
            
            # Calcular posiciones de los nodos
            pos = nx.spring_layout(grafo_solucion)
            
            # Dibujar nodos
            nx.draw_networkx_nodes(
                grafo_solucion,
                pos,
                node_color='lightblue',
                node_size=500,
                alpha=0.6
            )
            
            # Dibujar arcos
            nx.draw_networkx_edges(
                grafo_solucion,
                pos,
                edge_color='gray',
                arrows=True,
                arrowsize=10
            )
            
            # Agregar etiquetas
            labels = {node: f"Estado: {grafo_solucion.nodes[node]['estado']}"
                     for node in grafo_solucion.nodes()}
            nx.draw_networkx_labels(grafo_solucion, pos, labels)
            
            # Configurar título y mostrar
            plt.title(f"Árbol de Búsqueda - Solución {idx} - {self.n}-Reinas")
            plt.axis('off')
            
            # Guardar la imagen
            plt.savefig(f'soluciones/graficos/arbol_solucion_{idx}_{self.n}reinas.png')
            plt.close()
        
        print(f"Se han generado {len(self.todas_las_soluciones)} imágenes en la carpeta 'soluciones/graficos'")
    
    def mostrar_ruta_solucion(self):
        """
        Muestra la ruta de la solución encontrada.
        
        Returns:
            list: Lista de tuplas (estado_anterior, operador, estado_nuevo) que forman la ruta
        """
        if not self.mejor_solucion:
            print("No se ha encontrado solución")
            return []
        
        return self.mejor_solucion.obtener_camino() 