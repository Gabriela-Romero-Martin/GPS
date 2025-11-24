# Importamos las librerías necesarias. 

# Importamos los ficheros necesarios. 
import callejero as f
import pandas as pd
import osmnx as ox
import networkx as nx


# Creamos las funciones necesarias. 
def validate_coord(mensaje: str, direcciones: pd.DataFrame, G_multi: nx.DiGraph) -> tuple[int,float,float]:
    '''Función que encuentra la posición en el grafo de la calle que indique el usuario. Empleando la función busca_direccion de fichero callejero.py valida 
    la direccion introducida y obtiene sus coordanadas buscando el el DataFrame recibido por argumentos. Empleando la librería osmnx busca en el grafo el nodo 
    con la posición más similar. 
    
    Args: 
        mensaje (str): Pregunta que se le realiza al usuario, se le pide introducir un punto de partida o de destino. 
        direcciones (DataFrame): DataFrame con el cuál validaremos la calle introducida. 
        G_multi (Digraph): grafo para encontrar el nodo pedido. 
    Returns: 
        nodo (int): la dirección IP del nodo encontrado. 
        lon (float): posición en el eje x del nodo. 
        lat (float): posición en el eje y del nodo.  
    '''
    while True:     # Se preguntará la dirección hasta que se introduzca una válida
        try: 
            lat, lon = f.busca_direccion(input(mensaje), direcciones)
            nodo = ox.distance.nearest_nodes(G_multi, lon, lat)
            return nodo, G_multi.nodes[nodo]['x'], G_multi.nodes[nodo]['y']
        except f.AdressNotFoundError as error: 
            print(error)
    

if __name__ == '__main__': 
    # Inicialización. 
    # Cargamos el fichero de datos y creamos el grafo. 
    direcciones = f.carga_callejero()
    try:
        G_multi = f.carga_grafo()
        Grafo = f.procesa_grafo(G_multi)

        # Proceso. 
        # Calculamos las coordenadas de origen y destino del trayecto en el grafo. 
        nodo_origen, lon_origen, lat_origen = validate_coord('Elige un punto de partida: ', direcciones, G_multi)
        nodo_destino, lon_destino, lat_destino = validate_coord('Elige un destino: ', direcciones, G_multi)
    except f.ServiceNotAvailableError as error: 
        print(error)