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
        try: 
            G_multi = ox.graph_from_place('Madrid, Spain', network_type='drive')
            print(f"Guardando grafo en '{filepath}' ...")
            ox.save_graphml(G_multi, filepath)
        except:
            raise ServiceNotAvailableError(f'No es posible recuperar el grafo de OpenStreetMap')  # mirar que hacer para que este error sea posible, dice lucia que le dijo alfaya que esta bien
    return G_multi
    

# 2) conversion a DiGraph

def multidi_to_digraph(G_multi:nx.MultiDiGraph):
    """
    De un MultiDiGraph (OSMnx) obtenemos un DiGraph:
        - sin bucles (self-loops)
        - sin aristas paralelas (conservamos para cada (u,v), la de menor 'length' -> luego sera la optima para navegar)
    """
    G_di = nx.DiGraph()
    G_di.add_nodes_from(G_multi.nodes(data=True))

    # creamos la lista de aristas con su longitud asociada
    lista_edges = []
    for u, v, data in G_multi.edges(data=True):
        length = data.get('length')  # mirar que hacer si una arista viene sin valor
        lista_edges.append((u, v, data, length))

    # ordeno la lista por longitud
    lista_edges.sort(key=lambda x: x[3])  # con x:x[3] usa el cuarto elemento de cada tupla como criterio para ordenar en el sitio con sort()

    # añadimos cada arista solo una vez -> la mas corta entre u,v
    for u, v, data, _ in lista_edges:
        if not G_di.has_edge(u, v):
            G_di.add_edge(u, v, **data)
            # !!! **data y no data. ** es operador para 'desempaquetar' un diccionario en clave:valor y devolver el valor
    
    G_di.remove_edges_from(nx.selfloop_edges(G_di))

    return G_di


def resumen(G:nx.DiGraph) -> str:
    n = G.number_of_nodes()
    m = G.number_of_edges()
    loops = len(list(nx.selfloop_edges(G)))
    return f'Nodos: {n:,}   Aristas: {m:,}   Self-loops: {loops}'



if __name__ == '__main__':
    print('Descargando/cargando grafo de Madrid')
    G_multi = descargar_cargar_grafo()
    print(f'MultiDiGraph OSMnx: {resumen(nx.DiGraph(G_multi))}')

    print('Convirtiendo a DiGraph sin bucles')
    G = multidi_to_digraph(G_multi)
    print(f'Digraph final: {resumen(G)}')

  