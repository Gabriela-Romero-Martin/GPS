import os
import networkx as nx
import matplotlib.pyplot as plt

import osmnx as ox

# 1) Descarga/carga del grafo OSM (MultiDiGraph) con cache en GeaphML

def descargar_cargar_grafo():
    """
    Devuelve el grafo OSM de 'place' usando OSMnx
    Si 'filepath'existe, lo lee con ox.load_graphml; en caso contrario, lo descarga
    con ox.graph_from_place y lo guarda con ox.save_graphml
    Función que descarga la información del mapa de madrid de OpenStreetMap ayudandose de la librería de osmnx. Se actuará de dos maneras diferentes: 
    - si los datos para crear el grafo ya estan guardados (dentro del fichero madrid.graphml) simplemente los cargaremos en G_multi. 
    - si los datos para crear el grafo no estan guardados (los estamos descargando por primera vez) los descargamos dentro de madrid.graphml y luego 
      los cargamos en G_multi. 
    
    Returns: 
        G_multi (OSMnx): multigrafo dirigido que representa el mapa de madrid

    Raises: 
        ServiceNotAvailableError (Exception): Este error se lanza cuando el servidor de OSMnx no responde, está bloqueado o está bloqueado. 

    Retorna un MultiDiGraph (OSMnx)
    """
    filepath = 'madrid.graphml'
    if os.path.exists(filepath):
        # el fichero ya existe -> cargamos el grafo
        print(f'El fichero {filepath} ya existe, lo cargamos ...')
        G_multi = ox.load_graphml(filepath) # el argumennto e
    else:
        # el fichero no existe -> descargamos y guardamos
        print(f'Descargando grafo de Madrid desde OpenStreetMap ...')
        G_multi = ox.graph_from_place('Madrid, Spain', network_type='drive') 
        print(f"Guardando grafo en '{filepath}' ...")
        ox.save_graphml(G_multi, filepath)
    return G_multi
    

# 2) conversion a DiGraph

def multidi_to_digraph(G_multi:nx.MultiDiGraph)-> nx.DiGraph:
    """
    De un MultiDiGraph (OSMnx) obtenemos un DiGraph:
        - sin bucles (self-loops)
        - sin aristas paralelas (conservamos para cada (u,v), la de menor 'length' -> luego sera la optima para navegar)
    Función que transforma un multigrafo dirigido en un grafo dirigido sin bucles. Para realizar esto empleamos dos métodos de la librería OSMnx: 
        - convert.to_digraph: elimina todas las aristas paralelas de un grafo dejando solo la de menor longitud o, en el caso de que las aristas no tengan
        ningún valor de length se dejará la primera. 
        - remove_edges_from: esta función toma un grafo dirigido (el que hemos obtenido con la función anterior) y elimina los bucles, los selfloops. 
        Como resultado obtenemos un grafo dirigido sin bucles. 

            Args: 
        G_multi (Multidigraph): multigrafo dirigido. 
    Returns: 
        G_simp (Digraph): grafo dirigido. 
    """
    G_simp = ox.utils_graph.convert.to_digraph(G_multi)
    G_simp.remove_edges_from(nx.selfloop_edges(G_simp))
    return G_simp

# 3) Dibujar el Digraph

def plot_graph(G: nx.DiGraph): 
    """Función que dibuja el digrafo recibido por argumentos empleando las librerías networkx y matplotlib. 
    
    Args: 
        G (Digraph): grafo dirigido que se desea pintar. 
    Returns: 
        None
    """
    # Primero debemos establecer en que posiciones queremos que se pinten los nodos del grafo. 
    # G.nodes extrae el identificador del nodo, n y sus atributos, data (en los que se encuentran sus coordenadas x, y)
    pos = {n: (data["x"], data["y"]) for n, data in G.nodes(data=True)}

    # Dibujamos el grafo con la información obtenida. 
    nx.draw(G, pos, node_size=0, width=0.5)
    plt.show()

def resumen(G:nx.DiGraph) -> str:
    """
    Función que busca y devuelve información sobre un digrafo recibido por argumentos. Devuelve un string que indica el número de aristas, el número
    de nodos y el número de bucles que tiene el grafo. 
    
    Args: 
        G (Digraph): el grafo dirigido que queremos estudiar. 
    Returns: 
        string (str): string que muestra el número de nodos, de aristas y de bucles. 
    """
    n = G.number_of_nodes()
    m = G.number_of_edges()
    loops = len(list(nx.selfloop_edges(G)))
    return f'Nodos: {n:,}   Aristas: {m:,}   Self-loops: {loops}'



if __name__ == '__main__':
    print('Descargando/cargando grafo de Madrid')
    try:
        G_multi = descargar_cargar_grafo()
    except ServiceNotAvailableError as error: 
        print('')
    # Tras descargar el grafo hemos probado a pintarlo para comprobar que se ha descargado correctamente. 
    # ox.plot_graph(G_multi, node_size=0, edge_linewidth=0.5)
    print(f'MultiDiGraph OSMnx: {resumen(G_multi)}')

    print('Convirtiendo a DiGraph sin bucles')
    G = multidi_to_digraph(G_multi)
    print(f'Digraph final: {resumen(G)}')

    print('Pintamos el digrafo obtenido. ')
    plot_graph(G)
  