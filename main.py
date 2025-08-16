"""
Visualizador para el problema de las N-Reinas usando Pygame.
Implementa la visualización del árbol de búsqueda y métricas adicionales.
"""

import pygame
import sys
import time
import ast
import pandas as pd
from arbol_busqueda import EstadoTablero, Nodo, ArbolBusqueda

# Colores
NEGRO = (0, 0, 0)
BLANCO = (255, 255, 255)
GRIS = (200, 200, 200)
AZUL = (0, 0, 255)
VERDE = (0, 255, 0)
ROJO = (255, 0, 0)
ORO = (255, 215, 0)
AZUL_CLARO = (173, 216, 230)

class VisualizadorMejorado:
    """
    Clase para visualizar el problema de las N-Reinas usando Pygame.
    Incluye visualización de la solución y métricas del árbol de búsqueda.
    """
    
    def __init__(self, n=8, tamano_celda=50, velocidad=20):
        """
        Inicializa el visualizador.
        
        Args:
            n (int): Número de reinas (tamaño del tablero)
            tamano_celda (int): Tamaño en píxeles de cada celda del tablero
            velocidad (int): Velocidad de visualización de pasos (mayor es más rápido)
        """
        self.n = n
        self.tamano_celda = tamano_celda
        self.velocidad = velocidad
        self.ancho = max(800, n * tamano_celda + 300)  # Espacio extra para métricas
        self.alto = max(600, n * tamano_celda + 150)  # Espacio extra para información
        
        # Calcular área del tablero
        self.area_tablero = pygame.Rect(0, 0, n * tamano_celda, n * tamano_celda)
        
        # Parámetros para el árbol de búsqueda
        self.max_nodos = 10000
        self.max_profundidad = n * 2
        self.tiempo_limite = 60  # segundos
        
        # Inicializar árbol de búsqueda
        self.arbol = ArbolBusqueda(n, self.max_nodos, self.max_profundidad, self.tiempo_limite)
        
        # Inicializar pygame
        pygame.init()
        self.ventana = pygame.display.set_mode((self.ancho, self.alto))
        pygame.display.set_caption(f"Problema de las {n}-Reinas - Maestría UNI")
        self.fuente = pygame.font.SysFont('Arial', 16)
        self.fuente_pequena = pygame.font.SysFont('Arial', 12)
        self.fuente_grande = pygame.font.SysFont('Arial', 20)
        
        # Cargar imagen de la reina
        self.imagen_reina = None
        try:
            self.imagen_reina = pygame.image.load('img/reina.png')
            self.imagen_reina = pygame.transform.scale(self.imagen_reina, (tamano_celda - 10, tamano_celda - 10))
        except pygame.error:
            print("No se pudo cargar la imagen de la reina. Se usará un círculo como reemplazo.")
        
        # Estado de visualización
        self.algoritmo_actual = None
        self.indice_paso = 0
        self.pasos = []
        self.metricas = None
        self.solucion = None
        self.estado_final_csv = None
        self.soluciones_finales = []  # Lista de todas las soluciones (listas de posiciones)
        self.indice_solucion_actual = 0  # Índice de la solución mostrada
        
        # Área para mensajes específicos del tablero
        self.area_mensaje_tablero = pygame.Rect(10, n * tamano_celda + 20, n * tamano_celda - 20, 40)
        
    def limpiar_pantalla(self):
        """
        Limpia toda la pantalla con color blanco.
        """
        self.ventana.fill(BLANCO)
        
    def dibujar_tablero(self):
        """
        Dibuja el tablero de ajedrez.
        """
        # Primero limpiar el área del tablero
        pygame.draw.rect(self.ventana, BLANCO, self.area_tablero)
        
        for fila in range(self.n):
            for columna in range(self.n):
                # Alternar colores para crear el patrón de ajedrez
                if (fila + columna) % 2 == 0:
                    color = BLANCO
                else:
                    color = GRIS
                
                pygame.draw.rect(
                    self.ventana, 
                    color, 
                    (columna * self.tamano_celda, fila * self.tamano_celda, self.tamano_celda, self.tamano_celda)
                )
                
                # Dibujar borde de la celda
                pygame.draw.rect(
                    self.ventana,
                    NEGRO,
                    (columna * self.tamano_celda, fila * self.tamano_celda, self.tamano_celda, self.tamano_celda),
                    1
                )
    
    def dibujar_reina(self, fila, columna):
        """
        Dibuja una reina en la posición especificada.
        
        Args:
            fila (int): Fila donde dibujar la reina
            columna (int): Columna donde dibujar la reina
        """
        x = columna * self.tamano_celda + self.tamano_celda // 2
        y = fila * self.tamano_celda + self.tamano_celda // 2
        
        if self.imagen_reina:
            # Centrar la imagen en la celda
            rect = self.imagen_reina.get_rect(center=(x, y))
            self.ventana.blit(self.imagen_reina, rect)
        else:
            # Dibujar un círculo como reemplazo de la reina
            pygame.draw.circle(self.ventana, ORO, (x, y), self.tamano_celda // 3)
            pygame.draw.circle(self.ventana, NEGRO, (x, y), self.tamano_celda // 3, 2)
    
    def dibujar_informacion(self):
        """
        Dibuja información sobre la ejecución actual.
        """
        # Posición de la información
        x_info = self.n * self.tamano_celda + 20
        y_info = 10
        ancho_info = self.ancho - x_info - 10
        alto_info = self.alto - 20
        
        # Crear un rectángulo para el panel de información
        area_info = pygame.Rect(x_info, y_info, ancho_info, alto_info)
        
        # Dibujar panel de información
        pygame.draw.rect(self.ventana, AZUL_CLARO, area_info)
        pygame.draw.rect(self.ventana, NEGRO, area_info, 2)
        
        # Título
        titulo = self.fuente_grande.render("INFORMACIÓN DEL ALGORITMO", True, NEGRO)
        self.ventana.blit(titulo, (x_info + 10, y_info + 10))
        
        # Algoritmo actual
        texto_algoritmo = self.fuente.render(f"Algoritmo: {self.algoritmo_actual or 'Ninguno'}", True, AZUL)
        self.ventana.blit(texto_algoritmo, (x_info + 10, y_info + 50))
        
        # Paso actual
        if self.pasos:
            texto_paso = self.fuente.render(f"Paso: {self.indice_paso + 1}/{len(self.pasos)}", True, AZUL)
            self.ventana.blit(texto_paso, (x_info + 10, y_info + 75))
        
        # Métricas
        if self.metricas:
            y_metrica = y_info + 110
            self.ventana.blit(self.fuente.render("MÉTRICAS:", True, NEGRO), (x_info + 10, y_metrica))
            
            metricas_texto = [
                f"Nodos generados: {self.metricas['nodos_generados']}",
                f"Nodos expandidos: {self.metricas['nodos_expandidos']}",
                f"Nodos abiertos: {self.metricas['nodos_abiertos']}",
                f"Nodos cerrados: {self.metricas['nodos_cerrados']}",
                f"Tiempo total: {self.metricas['tiempo_total']:.2f} s",
                f"Factor de ramificación: {self.metricas['factor_ramificacion']:.2f}",
                f"Factor de ramificación efectivo: {self.metricas['factor_ramificacion_efectivo']:.2f}",
                f"Solución encontrada: {'Sí' if self.metricas['solucion_encontrada'] else 'No'}"
            ]
            
            # Mostrar número total de soluciones si está disponible
            if 'total_soluciones' in self.metricas:
                metricas_texto.append(f"Total de soluciones: {self.metricas['total_soluciones']}")
                metricas_texto.append(f"Solución siguiente flecha derecha →")
                metricas_texto.append(f"Solución anterior flecha izquierda ←")
            
            for i, texto in enumerate(metricas_texto):
                self.ventana.blit(self.fuente.render(texto, True, NEGRO), (x_info + 20, y_metrica + 30 + i * 25))
        
        # Instrucciones
        y_instrucciones = self.alto - 150
        pygame.draw.line(self.ventana, NEGRO, (x_info + 10, y_instrucciones), (x_info + ancho_info - 10, y_instrucciones), 2)
        self.ventana.blit(self.fuente.render("CONTROLES:", True, ROJO), (x_info + 10, y_instrucciones + 10))
        
        controles = [
            "P: Búsqueda en Profundidad",
            "V: Visualizar Árbol",
            "+/-: Cambiar velocidad",
            "ESC: Salir"
        ]
        
        for i, texto in enumerate(controles):
            self.ventana.blit(self.fuente_pequena.render(texto, True, NEGRO), (x_info + 20, y_instrucciones + 40 + i * 20))
    
    def mostrar_mensaje_tablero(self, mensaje, color=VERDE):
        """
        Muestra un mensaje en el área debajo del tablero.
        
        Args:
            mensaje (str): Mensaje a mostrar
            color (tuple): Color del texto
        """
        # Limpiar área de mensaje anterior
        pygame.draw.rect(self.ventana, BLANCO, self.area_mensaje_tablero)
        
        # Dibujar nuevo mensaje
        texto_mensaje = self.fuente_grande.render(mensaje, True, color)
        self.ventana.blit(texto_mensaje, (self.area_mensaje_tablero.x, self.area_mensaje_tablero.y))
    
    def mostrar_estado(self, estado):
        """
        Muestra un estado del tablero.
        
        Args:
            estado (EstadoTablero): Estado del tablero a mostrar
        """
        # Primero limpiar completamente el área del tablero y sus alrededores
        area_ampliada = pygame.Rect(
            0, 
            0, 
            self.n * self.tamano_celda + 1, 
            self.n * self.tamano_celda + self.area_mensaje_tablero.height + 30
        )
        pygame.draw.rect(self.ventana, BLANCO, area_ampliada)
        
        # Dibujar el tablero
        self.dibujar_tablero()
        
        # Dibujar reinas según el estado
        for fila, columna in enumerate(estado.tablero):
            if columna != -1:
                self.dibujar_reina(fila, columna)
    
    def mostrar_solucion_csv(self):
        """
        Lee el archivo CSV de la solución y guarda todos los estados finales de las soluciones.
        """
        try:
            ruta = f"soluciones/ruta_solucion_profundidad_{self.n}reinas.csv"
            df = pd.read_csv(ruta)
            if not df.empty:
                # Agrupar por número de solución y tomar el último estado de cada una
                soluciones = []
                for num_sol, grupo in df.groupby('Solucion'):
                    estado_final_str = grupo.iloc[-1]['Estado_Nuevo']
                    estado_final = ast.literal_eval(estado_final_str)
                    soluciones.append(estado_final)
                self.soluciones_finales = soluciones
                self.indice_solucion_actual = 0
                if soluciones:
                    self.estado_final_csv = soluciones[0]
                    self.mostrar_estado_csv(self.estado_final_csv)
                    self.dibujar_informacion()
                    self.mostrar_mensaje_tablero(f"¡Solución 1 de {len(soluciones)} desde CSV!", VERDE)
                    pygame.display.flip()
        except Exception as e:
            print(f"Error al leer la solución desde CSV: {e}")

    def mostrar_estado_csv(self, estado):
        """
        Muestra un estado del tablero a partir de una lista (desde CSV).
        """
        area_ampliada = pygame.Rect(
            0, 
            0, 
            self.n * self.tamano_celda + 1, 
            self.n * self.tamano_celda + self.area_mensaje_tablero.height + 30
        )
        pygame.draw.rect(self.ventana, BLANCO, area_ampliada)
        self.dibujar_tablero()
        for fila, columna in enumerate(estado):
            if columna != -1:
                self.dibujar_reina(fila, columna)
    
    def ejecutar_profundidad(self):
        """
        Ejecuta y visualiza la solución con búsqueda en profundidad.
        """
        self.algoritmo_actual = "Búsqueda en Profundidad"
        self.limpiar_pantalla()
        self.mostrar_mensaje_tablero("Ejecutando búsqueda en profundidad...", AZUL)
        pygame.display.flip()
        # Ejecutar búsqueda
        self.solucion, self.metricas, _ = self.arbol.busqueda_profundidad()
        if self.solucion:
            self.pasos = self.solucion.obtener_camino()
            self.indice_paso = 0
            self.visualizar_pasos()
            # Mostrar explícitamente todas las soluciones leyendo el CSV
            self.mostrar_solucion_csv()
        else:
            self.mostrar_mensaje_tablero("No se encontró solución", ROJO)
            self.dibujar_informacion()
            pygame.display.flip()
    
    def visualizar_arbol(self):
        """
        Visualiza el árbol de búsqueda del último algoritmo ejecutado.
        """
        if not self.algoritmo_actual:
            print("Debe ejecutar un algoritmo primero.")
            return
        
        # Limpiar pantalla y mostrar mensaje de carga
        self.limpiar_pantalla()
        texto_carga = self.fuente_grande.render("Generando visualización del árbol...", True, AZUL)
        self.ventana.blit(texto_carga, (self.ancho // 2 - texto_carga.get_width() // 2, self.alto // 2))
        pygame.display.flip()
        
        # Visualizar árbol
        self.arbol.visualizar_arbol()
        
        # Mostrar mensaje de éxito
        texto_exito = self.fuente_grande.render("Árbol visualizado y guardado por cada solución en 'soluciones/graficos/'", True, VERDE)
        self.ventana.blit(texto_exito, (self.ancho // 2 - texto_exito.get_width() // 2, self.alto // 2 + 50))
        pygame.display.flip()
        
        # Esperar un momento para que el usuario vea el mensaje
        time.sleep(2)
        
        # Restaurar la visualización anterior
        if self.pasos and self.indice_paso > 0:
            self.limpiar_pantalla()
            _, _, tablero_actual = self.pasos[min(self.indice_paso - 1, len(self.pasos) - 1)]
            self.mostrar_estado(tablero_actual)
            self.dibujar_informacion()
            if self.indice_paso >= len(self.pasos):
                self.mostrar_mensaje_tablero("¡Solución Completa!", VERDE)
            pygame.display.flip()
    
    def visualizar_pasos(self):
        """
        Visualiza los pasos de la solución paso a paso.
        """
        if not self.pasos:
            print("No hay pasos para visualizar.")
            return
        
        ejecutando = True
        reloj = pygame.time.Clock()
        
        while ejecutando and self.indice_paso < len(self.pasos):
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    ejecutando = False
                    pygame.quit()
                    sys.exit()
                elif evento.type == pygame.KEYDOWN:
                    if evento.key == pygame.K_ESCAPE:
                        ejecutando = False
                    elif evento.key == pygame.K_p:
                        self.estado_final_csv = None
                        self.soluciones_finales = []
                        self.indice_solucion_actual = 0
                        self.ejecutar_profundidad()
                    elif evento.key == pygame.K_v:
                        self.visualizar_arbol()
                    elif evento.key == pygame.K_PLUS or evento.key == pygame.K_EQUALS:
                        self.velocidad = min(100, self.velocidad + 5)
                    elif evento.key == pygame.K_MINUS:
                        self.velocidad = max(1, self.velocidad - 5)
                    elif evento.key == pygame.K_RIGHT:
                        # Siguiente solución
                        if self.soluciones_finales and self.indice_solucion_actual < len(self.soluciones_finales) - 1:
                            self.indice_solucion_actual += 1
                            self.estado_final_csv = self.soluciones_finales[self.indice_solucion_actual]
                    elif evento.key == pygame.K_LEFT:
                        # Solución anterior
                        if self.soluciones_finales and self.indice_solucion_actual > 0:
                            self.indice_solucion_actual -= 1
                            self.estado_final_csv = self.soluciones_finales[self.indice_solucion_actual]
            
            # Mostrar paso actual
            estado_anterior, operador, estado_nuevo = self.pasos[self.indice_paso]
            self.mostrar_estado(estado_nuevo)
            self.dibujar_informacion()
            pygame.display.flip()
            
            # Avanzar al siguiente paso
            self.indice_paso += 1
            
            # Controlar velocidad
            reloj.tick(self.velocidad)
        
        # Siempre mostrar el último estado de la solución
        if self.pasos:
            _, _, estado_final = self.pasos[-1]
            self.mostrar_estado(estado_final)
            self.dibujar_informacion()
            self.mostrar_mensaje_tablero("¡Solución Completa!", VERDE)
            pygame.display.flip()
    
    def ejecutar(self):
        """
        Ejecuta el bucle principal del visualizador.
        """
        ejecutando = True
        while ejecutando:
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    ejecutando = False
                elif evento.type == pygame.KEYDOWN:
                    if evento.key == pygame.K_ESCAPE:
                        ejecutando = False
                    elif evento.key == pygame.K_p:
                        self.estado_final_csv = None
                        self.soluciones_finales = []
                        self.indice_solucion_actual = 0
                        self.ejecutar_profundidad()
                    elif evento.key == pygame.K_v:
                        self.visualizar_arbol()
                    elif evento.key == pygame.K_PLUS or evento.key == pygame.K_EQUALS:
                        self.velocidad = min(100, self.velocidad + 5)
                    elif evento.key == pygame.K_MINUS:
                        self.velocidad = max(1, self.velocidad - 5)
                    elif evento.key == pygame.K_RIGHT:
                        # Siguiente solución
                        if self.soluciones_finales and self.indice_solucion_actual < len(self.soluciones_finales) - 1:
                            self.indice_solucion_actual += 1
                            self.estado_final_csv = self.soluciones_finales[self.indice_solucion_actual]
                    elif evento.key == pygame.K_LEFT:
                        # Solución anterior
                        if self.soluciones_finales and self.indice_solucion_actual > 0:
                            self.indice_solucion_actual -= 1
                            self.estado_final_csv = self.soluciones_finales[self.indice_solucion_actual]
            # Actualizar pantalla
            self.limpiar_pantalla()
            if self.estado_final_csv is not None:
                self.mostrar_estado_csv(self.estado_final_csv)
                # Mostrar en mensaje el número de solución actual
                if self.soluciones_finales:
                    self.mostrar_mensaje_tablero(f"Solución {self.indice_solucion_actual+1} de {len(self.soluciones_finales)}", VERDE)
            else:
                self.dibujar_tablero()
            self.dibujar_informacion()
            pygame.display.flip()
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    # Solicitar tamaño del tablero
    n = 8  # Valor predeterminado
    try:
        n = int(input("Ingrese el número de reinas (N > 8 recomendado): "))
        if n <= 0:
            print("El número debe ser positivo. Usando valor predeterminado: 8")
            n = 8
    except ValueError:
        print("Entrada inválida. Usando valor predeterminado: 8")
    
    # Parámetros del algoritmo
    max_nodos = 10000
    max_profundidad = n * 2
    tiempo_limite = 60
    try:
        max_nodos = int(input(f"Ingrese el número máximo de nodos (predeterminado: {max_nodos}): ") or max_nodos)
        max_profundidad = int(input(f"Ingrese la profundidad máxima (predeterminado: {max_profundidad}): ") or max_profundidad)
        tiempo_limite = int(input(f"Ingrese el tiempo límite en segundos (predeterminado: {tiempo_limite}): ") or tiempo_limite)
    except ValueError:
        print("Entrada inválida. Usando valores predeterminados.")
    
    # Ajustar tamaño de celda según N para que quepa en pantalla
    tamano_celda = min(50, 800 // n)
    
    # Crear y ejecutar visualizador
    visualizador = VisualizadorMejorado(n, tamano_celda)
    visualizador.max_nodos = max_nodos
    visualizador.max_profundidad = max_profundidad
    visualizador.tiempo_limite = tiempo_limite
    
    # Inicializar árbol con los nuevos parámetros
    visualizador.arbol = ArbolBusqueda(n, max_nodos, max_profundidad, tiempo_limite)
    
    visualizador.ejecutar() 