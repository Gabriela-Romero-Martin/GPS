"""
grafo.py

Matemática Discreta - IMAT
ICAI, Universidad Pontificia Comillas

Grupo: GPxxx
Integrantes:
    - Gabriela Romero Martín
    - Candela Tejedo Raga

Descripción:
Librería para el análisis de grafos pesados.
"""

from typing import List,Tuple,Dict,Callable,Union
import networkx as nx
import sys
import random

import heapq    # Librería para la creación de colas de prioridad

INFTY=sys.float_info.max    # Distincia "infinita" entre nodos de un grafo

"""
En las siguientes funciones, las funciones de peso son funciones que reciben un grafo o digrafo y dos vértices y devuelven un real (su peso)
Por ejemplo, si las aristas del grafo contienen en sus datos un campo llamado 'valor', una posible función de peso sería:

def mi_peso(G:nx.Graph,u:object, v:object):
    return G[u][v]['valor']

y, en tal caso, para calcular Dijkstra con dicho parámetro haríamos

camino=dijkstra(G,mi_peso,origen, destino)


"""
def peso_lon(G: nx.DiGraph, u: object, v: object) -> float:
    '''Función que calcula el peso de una arista entre dos nodos en función que la longitud de la calle a la que representa. 
    
    Args: 
        G (Digraph): grafo dirigido que contiene los nodos. 
        u, v (object): par de nodos unidos por una arista de la cuál queremos calcular su peso. 
    Returns: 
        long (float): valor de la longitud en kilometros de la arista que une ambos nodos. 
    '''
    return G[u][v]['length']

def peso_t(G: nx.DiGraph, u: object, v: object) -> float: 
    '''Función que calcula el peso de una arista que une dos nodos en función del tiempo que se tardaría en recorrer la calle a la que representa. Para
    realizar este cálculo supondremos que el vehículo va a la velocidad máxima de la via que recorre.  
    
     Args: 
        G (Digraph): grafo dirigido que contiene los nodos. 
        u, v (object): par de nodos unidos por una arista de la cuál queremos calcular su peso. 
    Returns: 
        t_en_s (float): el tiempo en segundos que empleamos en llegar del nodo u al v. 
    '''
    dist_en_km = G[u][v]['length']/1000               # Calculamos la longitud en metros. 
    t_en_s = dist_en_km/(G[u][v]['maxspeed'])*3600    # Calculamos el tiempo en segundos que tardamos en recorrer la calle. 
    return t_en_s

def peso_sem(G: nx.DiGraph, u: object, v: object) -> float: 
    '''Función que calcula el peso de una arista qie une dos nodos en función del tiempo que se tardaría en recorrer la calle a la que representa. Ahora se 
    valorará si hay intersecciones el esa calle, en caso de haberlas tenemos un 80% de probabilidades que tener que pararnos un total de 30 segundos. 
    Primero calculamos el tiempo que permaneceríamos parados (o 30 segundos o 0 segundos) y luego sumamos este tiempo al tiempo que tardamos en recorrer 
    la calle sin paradas. 
    
    Args: 
        G (Digraph): grafo dirigido que contiene los nodos. 
        u, v (object): par de nodos unidos por una arista de la cuál queremos calcular su peso. 
    Returns: 
        tiempo_total (float): el tiempo en segundos que empleamos en llegar del nodo u al v sin paradas + lo que tendríamos que esperar si tenemos que detenernos. 
    '''
    if 'junction' in G[u][v]:   # Si hay intersecciones en la calle calculamos el tiempo que estaremos detenidos. 
        tiempo_det = random.choices([0,30], weights=[0.2,0.8])[0]
    else:                       # # Si no hay intersecciones el tiempo es 0. 
        tiempo_det = 0
    tiempo_total = peso_t(G, u, v) + tiempo_det 

    return tiempo_total

def dijkstra(G:Union[nx.Graph, nx.DiGraph], peso:Union[Callable[[nx.Graph,object,object],float], Callable[[nx.DiGraph,object,object],float]], origen:object)-> Dict[object,object]:
    """ Calcula un Árbol de Caminos Mínimos para el grafo pesado partiendo
    del vértice "origen" usando el algoritmo de Dijkstra. Calcula únicamente
    el árbol de la componente conexa que contiene a "origen".
    
    Args:
        origen (object): vértice del grafo de origen
    Returns:
        Dict[object,object]: Devuelve un diccionario que indica, para cada vértice alcanzable
            desde "origen", qué vértice es su padre en el árbol de caminos mínimos.
    Raises:
        TypeError: Si origen no es "hashable".
    Example:
        Si G.dijksra(1)={2:1, 3:2, 4:1} entonces 1 es padre de 2 y de 4 y 2 es padre de 3.
        En particular, un camino mínimo desde 1 hasta 3 sería 1->2->3.
    """
    try:
        hash(origen)
    except: 
        raise TypeError("El vertice 'origen' no es hasheable")
    
    padre = {}
    visitado = {v: False for v in G.nodes}
    distancia = {v: INFTY for v in G.nodes}

    distancia[origen] = 0.0
 
    # Cola de prioridad de tuplas (distancia, contador, vertice).
    Q = []
    contador = 0
    heapq.heappush(Q, (0.0, contador, origen))
    contador += 1

    while Q:
        # Extraemos el vertice con menor distancia.
        d_v, _, v = heapq.heappop(Q)

        # Si ya esta visitado -> ignoramos la entrada de la cola.
        if visitado[v] == False: 
            visitado[v] = True

            # Comprobamos si el camino que llega a x pasando por v es mejor que el que teniamos -> si si, actualizamos distancia y padre.
            for x in G.neighbors(v):
                w_vx = peso(G, v, x)
                if distancia[x] > distancia[v] + w_vx:
                    distancia[x] = distancia[v] + w_vx
                    padre[x] = v
                    # Insertamos nueva entrada actualizada para x.
                    heapq.heappush(Q, (distancia[x], contador, x))
                    contador += 1
    return padre


def camino_minimo(G:Union[nx.Graph, nx.DiGraph], peso:Union[Callable[[nx.Graph,object,object],float], Callable[[nx.DiGraph,object,object],float]] ,origen:object,destino:object)->List[object]:
    """ Calcula el camino mínimo desde el vértice origen hasta el vértice
    destino utilizando el algoritmo de Dijkstra.
    
    Args:
        G (nx.Graph o nx.Digraph): grafo a grado dirigido
        peso (función): función que recibe un grafo o grafo dirigido y dos vértices del mismo y devuelve el peso de la arista que los conecta
        origen (object): vértice del grafo de origen
        destino (object): vértice del grafo de destino
    Returns:
        List[object]: Devuelve una lista con los vértices del grafo por los que pasa
            el camino más corto entre el origen y el destino. El primer elemento de
            la lista es origen y el último destino.
    Example:
        Si dijksra(G,peso,1,4)=[1,5,2,4] entonces el camino más corto en G entre 1 y 4 es 1->5->2->4.
    Raises:
        TypeError: Si origen o destino no son "hashable".
    """
    try:
        hash(origen)
        hash(destino)
    except:
        raise TypeError("'Origen' y 'destino' deben ser vertices hasheables")
    
    if origen == destino:               # Caso especial para que no nos devuelva [].
        return [origen] 
    
    padre = dijkstra(G, peso, origen)
    
    # Reconstruimos el camino (destino -> origen).
    camino = [destino]
    v = destino

    while v != origen:
        if v not in padre:
            # No hay camino desde el origen.
            return []
        v = padre[v]
        camino.append(v)
    
    camino.reverse()
    return camino


def prim(G:nx.Graph, peso:Callable[[nx.Graph,object,object],float])-> Dict[object,object]:
    """ Calcula un Árbol Abarcador Mínimo para el grafo pesado
    usando el algoritmo de Prim.
    
    Args: None
    Returns:
        G (nx.Graph): grafo
        peso (función): función que recibe un grafo y dos vértices del grafo y devuelve el peso de la arista que los conecta
        Dict[object,object]: Devuelve un diccionario que indica, para cada vértice del
            grafo, qué vértice es su padre en el árbol abarcador mínimo.
    Raises: None
    Example:
        Si prim(G,peso)={1: None, 2:1, 3:2, 4:1} entonces en un árbol abarcador mínimo tenemos que:
            1 es una raíz (no tiene padre)
            1 es padre de 2 y de 4
            2 es padre de 3
    """
    padre = {}
    coste_minimo = {}
    visitado = {}

    # Cola de prioridad (coste_minimo, contador, vertice).
    Q = []
    contador = 0

    # Inicializamos todos los vertices.
    for v in G.nodes:
        padre[v] = None
        coste_minimo[v] = INFTY
        visitado[v] = False
        heapq.heappush(Q, (coste_minimo[v], contador, v))
        contador += 1

    while Q:
        coste_v, _, v = heapq.heappop(Q)
        # Si ya esta visitado -> ignoramos la entrada de la cola.
        if visitado[v] == False:
            visitado[v] = True
            
            # Para cada vecino x que aun no haya salido de Q.
            for x in G.neighbors(v):
                if not visitado[x]:
                    w_vx = peso(G, v, x)
                    # Actualizamos si encontramos una arista mas barata hacia x.
                    if w_vx < coste_minimo[x]:
                        coste_minimo[x] = w_vx
                        padre[x] = v
                        # Para actualizar el peso de x en Q insertamos una nueva entrada.
                        heapq.heappush(Q, (coste_minimo[x], contador, x))
                        contador += 1
    return padre
                

def kruskal(G:nx.Graph, peso:Callable[[nx.Graph,object,object],float])-> List[Tuple[object,object]]:
    """ Calcula un Árbol Abarcador Mínimo para el grafo
    usando el algoritmo de Kruskal.
    
    Args:
        G (nx.Graph): grafo
        peso (función): función que recibe un grafo y dos vértices del grafo y devuelve el peso de la arista que los conecta
    Returns:
        List[Tuple[object,object]]: Devuelve una lista [(s1,t1),(s2,t2),...,(sn,tn)]
            de los pares de vértices del grafo que forman las aristas
            del arbol abarcador mínimo.
    Raises: None
    Example:
        En el ejemplo anterior en que prim(G,peso)={1:None, 2:1, 3:2, 4:1} podríamos tener, por ejemplo,
        kruskal(G,peso)=[(1,2),(1,4),(3,2)]
    """
    # Creamos lista L de aristas ordenada por su peso.
    L = []
    for u, v in G.edges:
        w_uv = peso(G, u, v)
        L.append((u, v, w_uv))

    L.sort(key=lambda x:x[2])           # Ordena L por el tercer elemento de cada elemento (peso) de la lista (creciente).

    # Creamos componente C[v] = {v} para cada vertice.
    C = {}
    for v in G.nodes:
        C[v] = {v}
    
    aristas_aam = []

    # Mientras L no este vacia.
    for u, v, _ in L:
        # Si u y v estan en componentes distintas.
        if C[u] is not C[v]:            # Usamos is not en vez de != porque queremos saber si u y v estan en componentes
                                        # distintas (objetos distintos), no si sus conjuntos tienen contenido diferente
            # Añadimos arista a la lista del arbol abarcador minimo.
            aristas_aam.append((u, v))
            
            # Unificamos los componentes.
            nuevo_comp = C[u] | C[v]    # El operador | trabaja con sets y es equivalente a hacer la union.

            # Para cada vertice w en la nueva componente actualizamos C[w].
            for w in nuevo_comp:
                C[w] = nuevo_comp
    return aristas_aam

