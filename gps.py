# Importamos las librerías necesarias. 
import pandas as pd
import osmnx as ox
import networkx as nx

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
    mensaje = input('Ruta más corta (c)\n Ruta más rápida (r)\n Ruta más rápida optimizando semáforos (ro)\nEscoja el modo de cálculo de ruta que desea: ')
    while mensaje != 'c' and mensaje != 'r' and mensaje != 'ro':    # Validamos que se introduzca una opción válida. 
        print('Esa opción no se encuentra disponible, seleccione una opción válida. ')
        mensaje = input('Ruta más corta (c)\nRuta más rápida (r)\nRuta más rápida optimizando semáforos (ro)\nEscoja el modo de cálculo de ruta que desea: ')
    
    if mensaje == 'c':                                              # Calculamos la ruta en función del modo escogido. 
        print('Calculando ruta en función de la longitud del camino... ')
        ruta = g.camino_minimo(Grafo, g.peso_lon, origen, destino)
    elif mensaje == 'r':
        print('Calculando ruta en función del tiempo del viaje del camino...')
        ruta = g.camino_minimo(Grafo, g.peso_t, origen, destino)
    else: 
        print('Calculando la ruta en función del tiempo del camino teniendo en cuenta los tiempos de espera...')
        ruta = g.camino_minimo(Grafo, g.peso_sem, origen, destino)
    
    return ruta

def instrucciones(ruta: list): 
    pass

if __name__ == '__main__': 

    # Inicialización. 
    # Cargamos el fichero de datos y creamos el grafo. 
    direcciones = f.carga_callejero()
    try:
        G_multi = f.carga_grafo()
        Grafo = f.procesa_grafo(G_multi)

        # Proceso. 
        # Calculamos las coordenadas de origen y destino del trayecto en el grafo. 
        nodo_origen, lon_origen, lat_origen = validate_coord('Elige un punto de partida: ', direcciones, Grafo)
        nodo_destino, lon_destino, lat_destino = validate_coord('Elige un destino: ', direcciones, Grafo)
        # Calculamos la ruta en función de las preferencias del usuario y le damos las instrucciones. 
        ruta = calculo_ruta(Grafo, nodo_origen, nodo_destino)
        instrucciones(ruta)
    
        # Salida. 
        # Mostramos el camino calculado en el grafo total. 
        f.plot_graph(Grafo, ruta)
    except f.ServiceNotAvailableError as error: 
        print(error)