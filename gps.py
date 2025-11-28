# Importamos las librerías necesarias. 
import pandas as pd
import osmnx as ox
import networkx as nx
import math

# Importamos los ficheros necesarios. 
import callejero as f
import grafo_pesado as g

# Creamos las funciones necesarias. 
def validate_coord(mensaje: str, direcciones: pd.DataFrame, Grafo: nx.DiGraph) -> tuple[object,float,float]:
    '''Función que encuentra la posición en el grafo de la calle que indique el usuario. Empleando la función busca_direccion de fichero callejero.py valida 
    la direccion introducida y obtiene sus coordanadas buscando el el DataFrame recibido por argumentos. Empleando la librería osmnx busca en el grafo el nodo 
    con la posición más similar. 
    
    Args: 
        mensaje (str): Pregunta que se le realiza al usuario, se le pide introducir un punto de partida o de destino. 
        direcciones (DataFrame): DataFrame con el cuál validaremos la calle introducida. 
        Grafo (Digraph): grafo para encontrar el nodo pedido. 
    Returns: 
        nodo (int): la dirección IP del nodo encontrado. 
        lon (float): posición en el eje x del nodo. 
        lat (float): posición en el eje y del nodo.  
    '''
    while True:                                                     # Se preguntará la dirección hasta que se introduzca una válida. 
        try: 
            calle = input(mensaje)
            if calle == '':
                return None, None, None
            lat, lon = f.busca_direccion(calle, direcciones)        # Obtenemos las coordenadas de la calle. 
            nodo = ox.distance.nearest_nodes(Grafo, lon, lat)       # Obtenemos sus coordenadas asociadas en el grafo. 
            return nodo, Grafo.nodes[nodo]['x'], Grafo.nodes[nodo]['y']
        except f.AdressNotFoundError as error: 
            print(error)
    
def calculo_ruta(Grafo: nx.DiGraph, origen: object, destino: object) -> list:
    '''Función que devuelve la lista de nodos que forman la ruta que debe seguir el usuario. Ruta construida en función de las preferencias de este preguntadas
    por pantalla. Primero se validará que el modo escogido sea válido después, en función de este, se empleará la función pero correspondiente y se calculará la
    ruta óptima llamando a la función camino_minimo. 
    
    Args: 
        Grafo (Digraph): el grafo por el que nos vamos a mover. 
        origen (object): el nodo donde iniciamos la ruta.
        destino (object): el nodo al que queremos llegar. 
    Returns: 
        ruta (list): lista de nodos que forman el camino más óptimo a seguir. 
    '''
    mensaje = input('Ruta más corta (c)\nRuta más rápida (r)\nRuta más rápida optimizando semáforos (ro)\nEscoja el modo de cálculo de ruta que desea: ')
    while mensaje != 'c' and mensaje != 'r' and mensaje != 'ro':    # Validamos que se introduzca una opción válida. 
        print('Esa opción no se encuentra disponible, seleccione una opción válida. ')
        mensaje = input('Ruta más corta (c)\nRuta más rápida (r)\nRuta más rápida optimizando semáforos (ro)\nEscoja el modo de cálculo de ruta que desea: ')
    
    if mensaje == 'c':                                              # Calculamos la ruta en función del modo escogido. 
        print('\nCalculando ruta en función de la longitud del camino... \n')
        ruta = g.camino_minimo(Grafo, g.peso_lon, origen, destino)
    elif mensaje == 'r':
        print('\nCalculando ruta en función del tiempo del viaje del camino...\n')
        ruta = g.camino_minimo(Grafo, g.peso_t, origen, destino)
    else: 
        print('\nCalculando la ruta en función del tiempo del camino teniendo en cuenta los tiempos de espera...\n')
        ruta = g.camino_minimo(Grafo, g.peso_sem, origen, destino)
    
    return ruta

def instrucciones(ruta: list, G: nx.DiGraph): 
    '''Función que a partir de la lista de nodos del grafo que formar el camino calculado imprime las instrucciones que debe seguir el 
    usuario para llegar a su destino. Recorre dicha lista y da dos instrucciones, al entrar en una calle indica la distancia que debe 
    recorrer en ella y, cuando deba coger un desvío indica la dirección y la calle a la que debe desviarse. 
    
    Args: 
        ruta (list): lista de nodos que forman el camino calculado. 
        G (Digraph): grafo a recorrer. 
    '''
    nombre_prev = ''
    metros = 0
    for i in range(len(ruta)-1):    # i_0 es el índice del vértice donde iniciamos ruta. 
        arista = G[ruta[i]][ruta[i+1]]
        if nombre_prev == arista['name']:    
            metros += int(arista['length'])
        else:
            if i != 0: 
                u = 'metros'
                if metros > 1000:   # Pasamos a kilometros si es mucha distancia. 
                    metros = metros/1000
                    u = 'kilometros'
                print(f'Avance {metros} {u} por {nombre_prev}')

                # Escribimos las aristas como vectores para calcular la dirección. 
                xA, yA = G.nodes[ruta[i-1]]['x'], G.nodes[ruta[i-1]]['y']
                xB, yB = G.nodes[ruta[i]]['x'], G.nodes[ruta[i]]['y']
                xC, yC = G.nodes[ruta[i+1]]['x'], G.nodes[ruta[i+1]]['y']
                dir = direccion((xA-xB, yA-yB), (xC-xB, yC-yB))
                print(f'Gire hacia la {dir}, en dirección {arista['name']}')
            nombre_prev = arista['name'] 
            metros = int(G[ruta[i]][ruta[i+1]]['length'])

    print(f'Avance {metros} {u} por {nombre_prev}')
    print('Ha llegado a su destino. \n')

def direccion(vect1: tuple, vect2: tuple)-> str: 
    '''Función que determina el sentido de giro entre dos aristas recibidas por algumentos en forma de vectores calculando el 
    producto vectorial de estos y obteniendo el resultado por la regla de la mano derecha. 
     
    Args: 
        vect1 (tuple): arista que estoy recorriendo actualmente. 
        vect2 (tuple): arista a la que quiero girar. 
    Returns: 
        direccion (str): devuelve derecha o izquierda en función de hacia que dirección debemos girar. 
    '''
    return 'izquierda' if vect1[0]*vect2[1] - vect1[1]*vect2[0] < 0 else 'derecha'

if __name__ == '__main__': 

    # Inicialización. 
    # Cargamos el fichero de datos y creamos el grafo. 
    direcciones = f.carga_callejero()
    try:
        G_multi = f.carga_grafo()
        Grafo = f.procesa_grafo(G_multi)

        # Proceso. 
        print('Iniciando el navegador...\n')
        seguir = True
        while seguir: 
            # Calculamos las coordenadas de origen y destino del trayecto en el grafo. 
            nodo_origen, lon_origen, lat_origen = validate_coord('Elige un punto de partida: ', direcciones, Grafo)
            nodo_destino, lon_destino, lat_destino = validate_coord('Elige un destino: ', direcciones, Grafo)
            if nodo_destino is None or nodo_origen is None: 
                seguir = False
                print('\nCerrando el navegador...')
            else:
                # Calculamos la ruta en función de las preferencias del usuario y le damos las instrucciones. 
                ruta = calculo_ruta(Grafo, nodo_origen, nodo_destino)
                instrucciones(ruta, Grafo)

                # Salida. 
                # Mostramos el camino calculado en el grafo total. 
                f.plot_graph(Grafo, ruta)
    except f.ServiceNotAvailableError as error: 
        print(error)