"""
callejero.py

Matemática Discreta - IMAT
ICAI, Universidad Pontificia Comillas

Grupo: GPxxx
Integrantes:
    - XX
    - XX

Descripción:
Librería con herramientas y clases auxiliares necesarias para la representación de un callejero en un grafo.
Librería de regex que permite filtrar y clasificar cadenas de caracteres. 
Librería con las herramientas y clases auxiliares necesarias para validar la exsistencia de ficheros. 
Libreía con las herramientas y las clases auxiliares necesarias para plotear un grafo dirigido. 
"""

import osmnx as ox
import networkx as nx
import pandas as pd
import re
import os
import matplotlib.pyplot as plt
from difflib import SequenceMatcher

from typing import Tuple

STREET_FILE_NAME="direcciones.csv"

PLACE_NAME = "Madrid, Spain"
MAP_FILE_NAME="madrid.graphml"

MAX_SPEEDS={'living_street': '20',
 'residential': '30',
 'primary_link': '40',
 'unclassified': '40',
 'secondary_link': '40',
 'trunk_link': '40',
 'secondary': '50',
 'tertiary': '50',
 'primary': '50',
 'trunk': '50',
 'tertiary_link':'50',
 'busway': '50',
 'motorway_link': '70',
 'motorway': '100'}


class ServiceNotAvailableError(Exception):
    "Excepción que indica que la navegación no está disponible en este momento"
    pass


class AdressNotFoundError(Exception):
    "Excepción que indica que una dirección buscada no existe en la base de datos"
    pass


############## Parte 2 ##############
def a_grados(cadena: str) -> float:  
    '''Función que convierte un string que representa las coordenadas de latitud o longitud de una
    calle del dataframe y lo convierte en grados pasandolo además a tipo float. Para ello emplea
    una expresión regular que divide el string recibido en varios grupos separando los grados, 
    los minutos, los segundos, y la orientación. Los tres primeros los pasa a grados y los suma. 
    Por último, si la orientación es hacia el Norte (N) o hacia el este (E) devuelve el valor de
    esa suma, si es hacia el Sur (S) o el Oeste (O) devuelve el valor negativo de esta suma. 
    
    Args: 
        cadena (str): la cadena que representa latitud o longitud que se desea transformar. 
    Returns: 
        tot (float): las coordenadas pasadas a grados en positivo o negativo según su orientación. 
    '''
    pattern = re.compile(r"(\d{1,2})\°(\d{1,2})\'(\d{1,2}(\.\d{1,2})?)\'{2}\s([NESW])")
    match = pattern.search(cadena)
    tot = float(match.group(1))+float(match.group(2))/60+float(match.group(3))/3600
    return tot if match.group(5) in ['N','E'] else -tot


def carga_callejero() -> pd.DataFrame:
    """ Función que carga el callejero de Madrid, lo procesa y devuelve
    un DataFrame con los datos procesados
    
    Args: None
    Returns:
        DataFrame: dataframe con los datos del callejero procesados.
    Raises:
        FileNotFoundError si el fichero csv con las direcciones no existe
    """
    # Calgamos los datos, solo las 5 columnas que se nos pide. Si el fichero no existe se lanza un FileNotFoundError. 
    df_calles = pd.read_csv('direcciones.csv',encoding='latin1', sep=';',usecols=["VIA_CLASE","VIA_PAR","VIA_NOMBRE","NUMERO","LATITUD","LONGITUD"])
    # Pasamos las coordanadas de latitud y longitud a grados. 
    df_calles[['LATITUD', 'LONGITUD']] = df_calles[['LATITUD', 'LONGITUD']].apply(lambda column: column.apply(a_grados))
    # Sustituimos los errores en la columna de VIA_PAR. Esto facilitará en proceso de búsqueda que se realiza más adelante.  
    df_calles['VIA_PAR'] = df_calles['VIA_PAR'].replace('DE ','DE')
    df_calles.loc[df_calles['VIA_PAR'].isna(), 'VIA_PAR'] = ''
    return df_calles


def busca_direccion(direccion:str, callejero:pd.DataFrame) -> Tuple[float,float]:
    """ Función que busca una dirección, dada en el formato
        calle, numero
    en el DataFrame callejero de Madrid y devuelve el par (latitud, longitud) en grados de la
    hubicación geográfica de dicha dirección
    
    Args:
        direccion (str): Nombre completo de la calle con número, en formato "Calle, num"
        callejero (DataFrame): DataFrame con la información de las calles
    Returns:
        Tuple[float,float]: Par de float (latitud,longitud) de la dirección buscada, expresados en grados
    Raises:
        AdressNotFoundError: Si la dirección no existe en la base de datos
    Example:
        busca_direccion("Calle de Alberto Aguilera, 23", data)=(40.42998055555555,-3.7112583333333333)
        busca_direccion("Calle de Alberto Aguilera, 25", data)=(40.43013055555555,-3.7126916666666667)
    """
    # Creamos el patrón de regex y buscamos match para separar la dirección y poder encontrarla en el DataFrame. 
    pattern = re.compile(r"^([A-ZÁÉÍÓÚ-]+)\s(?:(DE(?:L|\sLA(?:S)?|\sLO(?:S)?)?|A(?:L|\sLA)?)\s)?(.+)\,\s(\d+)$")
    match = pattern.search(direccion.upper())
    if match: 
        via_clase = match.group(1)                  # El grupo 1 se corresponde con la columna VIA_CLASE. 
        via_par = match.group(2) or ''              # El grupo 2 se corresponde con la columna VIA_PAR, si este grupo está vacío el valor de la columna es ''.
        via_nombre = match.group(3)                 # El grupo 3 se corresponde con la columna VIA_NOMBRE.
        numero = int(match.group(4))                # El grupo 4 se corresponde con la columna NUMERO, lo pasamos a formato int. 
        # Como en el df los nombres están guardados sin tildes debemos eliminarlas también de via_nombre. 
        # str.maketrans crea una correspondencia entre las dos cadenas, de tal modo que Á->A, É->E, etc. 
        cambios = str.maketrans("ÁÉÍÓÚ", "AEIOU") 
        # La función translate le aplica los cambios creados a la variable. 
        via_nombre = via_nombre.translate(cambios)
    else: 
        via_clase, via_par, via_nombre, numero = None, None, None, None
    
    # Buscamos la fila que contenga los datos extraidos de la dirección. Si existe devolvemos la latitud y longitud sino, devolvemos error. 
    fila = callejero[(callejero['VIA_CLASE'] == via_clase) & (callejero['VIA_PAR'] == via_par) & (callejero['VIA_NOMBRE'] == via_nombre) & (callejero['NUMERO'] == numero)]
    if len(fila) == 0: 
        # Apartado Opcional. pasamos a fuzzy search. 

        # Creamos una columna en el df que contenga el nombre total de la calle. 
        callejero['dir completa'] = (callejero['VIA_CLASE'] + ' ' + callejero['VIA_PAR'] + ' ' + callejero['VIA_NOMBRE'] + ', ' + callejero['NUMERO'].astype(str))
        # Buscamos la calle que más se parece a la introducida, buscamos un ratio > 0.8. 
        callejero['ratio'] = callejero['dir completa'].apply(lambda x: SequenceMatcher(None, direccion.upper(), x).ratio())
        
        indice = callejero['ratio'].idxmax()        # Obtenemos el índice de la fila con mayor coincidencia. 
        if callejero.loc[indice, 'ratio'] >= 0.8:   # Hemos encontrado una coicidencia lo suficientemente similar. 
            bool = input(f'La calle introducida no estaba en la base de datos.\nQuerías buscar: {callejero.loc[indice, 'dir completa']} (Y/N): ')
            if bool.upper() == 'Y': 
                return (callejero.loc[indice, 'LATITUD'], callejero.loc[indice, 'LONGITUD'])
        raise AdressNotFoundError('Esta dirección no existe en la base de datos. ')
    return tuple(fila[['LATITUD', 'LONGITUD']].values[0])
    
############## Parte 4 ##############


def carga_grafo() -> nx.MultiDiGraph:
    """ Función que recupera el quiver de calles de Madrid de OpenStreetMap.
    Args: None
    Returns:
        nx.MultiDiGraph: Quiver de las calles de Madrid.
    Raises:
        ServiceNotAvailableError: Si no es posible recuperar el grafo de OpenStreetMap.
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


def procesa_grafo(multidigrafo:nx.MultiDiGraph) -> nx.DiGraph:
    """ Función que recupera el quiver de calles de Madrid de OpenStreetMap.
    Args:
        multidigrafo: multidigrafo de las calles de Madrid obtenido de OpenStreetMap.
    Returns:
        nx.DiGraph: Grafo dirigido y sin bucles asociado al multidigrafo dado.
    Raises: None
    """
    # Pasamos de multidigrafo a digrafo y quitamos bucles.
    G_simp = ox.utils_graph.convert.to_digraph(multidigrafo)
    G_simp.remove_edges_from(nx.selfloop_edges(G_simp))

    # Normalizamos la informacion de las aristas.
    for u, v, data in G_simp.edges(data=True):

        # 1. Normalizamos highway a lista.
        atributo_highway = data['highway']
        
        if type(atributo_highway) == list:
            lista_highway = atributo_highway
        else:
            lista_highway = [atributo_highway]

        # 2. Construimos la lista de velocidades candidatas.
        candidatos_speed = []

        if 'maxspeed' in data:
            v_sucio = data['maxspeed']

            # Normalizamos a lista.
            if type(v_sucio) == list:
                lista_v_sucio = v_sucio
            else:
                lista_v_sucio = [v_sucio]
            
            for value in lista_v_sucio:
                if value is not None:
                    t = type(value)
                    if t == int or t == float:
                        candidatos_speed.append(float(value))
                    else:
                        # Lo tratamos como cadena y buscamos el primer numero.
                        s = str(value)
                        nums = re.findall(r'\d+', s)
                        if len(nums) > 0:
                            candidatos_speed.append(float(nums[0]))
        
        # 3. Elegimos la velocidad y el tipo de via coherente.
        if len(candidatos_speed) > 0:
            # Si tenemos candidatos a maxspeed elegimos la minima.
            min_speed = min(candidatos_speed)

            # Buscamos en la lista de highway uno cuyo valor en MAX_SPEEDS coincida.
            highway_elegido = None
            i = 0
            while i < len(lista_highway) and highway_elegido is None:
                h = lista_highway[i]
                if float(MAX_SPEEDS[h]) == min_speed:
                    highway_elegido = h
                i += 1
            # Si no encontramos ninguno que coincida, usamos el primero de la lista.
            if highway_elegido is None:
                highway_elegido = lista_highway[0]

        else:
            # Si no hay candidatos a maxspeed:
            # Recorremos todos los highways y elegimos la velocidad mas pequeña del diccionario
            # Inicializamos con el primer highway.
            highway_elegido = lista_highway[0]
            min_speed = float(MAX_SPEEDS[highway_elegido])

            i = 1
            while i < len(lista_highway):
                h = lista_highway[i]
                velocidad_h = float(MAX_SPEEDS[h])
                if velocidad_h < min_speed:
                    min_speed, highway_elegido = velocidad_h, h
                i += 1

        data['maxspeed'] = min_speed
        data['highway'] = highway_elegido


        # 4. Normalizamos el nombre: nos quedamos con el primero.
        if 'name' in data:                          
            atributo_name = data['name']

            if type(atributo_name) == list:
                lista_nombres = atributo_name
                i = 0
                nombre = None
                while nombre is None:
                    n = lista_nombres[i]
                    if n is not None and str(n).strip() != '':
                        nombre = n
                    i += 1
            else: 
                nombre = atributo_name

        data['name'] = nombre

    return G_simp

# Creamos dos funciones auxiliares para obtener la información del grafo creado. 
def plot_graph(G: nx.DiGraph, camino = None): 
    """Función que dibuja el digrafo recibido por argumentos empleando las librerías networkx y matplotlib. Acepta la opción de representar el grafo
    total y, en otro color, un cierto camino dado por argumentos. 
    
    Args: 
        G (Digraph): grafo dirigido que se desea pintar. 
        camino (list) (opcional): lista de nodos para representar un camino en el grafo total. 
    Returns: 
        None
    """
    # Primero debemos establecer en que posiciones queremos que se pinten los nodos del grafo. 
    # G.nodes extrae el identificador del nodo, n y sus atributos, data (en los que se encuentran sus coordenadas x, y)
    pos = {n: (data["x"], data["y"]) for n, data in G.nodes(data=True)}

    # Dibujamos primero el grafo total de gris. 
    nx.draw(G, pos, node_size=0, edge_color='lightgray', width=0.5, arrows=False)

    # Dibujamos si las hay las aristas del camino. 
    if camino is not None: 
        # A partir de la lista de nodos creamos lista de aristas del camino. 
        aristas = list(zip(camino, camino[1:]))     # Juntamos los nodos de dos en dos. 
        # Dibujamos solo las aristas del camino. 
        nx.draw_networkx_edges(G, pos, edgelist=aristas, edge_color='red', width=0.7, arrows=False)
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


def verifica_grafo(G:nx.DiGraph) -> None:
    """
    Verifica la coherencia del grafo procesado comprobando:
        1. Todas las aristas tienen 'maxspeed'.
        2. 'highway' esta normalizado y no es una lista.
        3. El nombre de la via 'name' esta normalizado
    Muestra ademas una muestra aleatoria de 10 aristas
    """
    # 1. Comprobación de maxspeed.
    faltan_speed = [(u, v) for u, v, data in G.edges(data=True) if 'maxspeed' not in data]

    if len(faltan_speed) == 0:
        print("OK: Todas las aristas tienen 'maxspeed'")
    else:
        print("ERROR:", len(faltan_speed), "aristas no tienen 'maxspeed'")

    # 2. Comprobación de highway normalizado.
    highways_invalidos = [(u, v) for u, v, data in G.edges(data=True) if type(data.get('highway')) == list]

    if len(highways_invalidos) == 0:
        print("OK: 'highway' está normalizado (ninguna arista tiene listas)")
    else:
        print(f"ERROR: {len(highways_invalidos)} aristas tienen 'highway' como lista")

    # 3. Comprobación del nombre normalizado
    nombres_invalidos = []
    for u, v, data in G.edges(data=True):
        n = data.get('name')
        if type(n) == list or (n is not None and str(n).strip() == ''):
            nombres_invalidos.append((u, v))

    if len(nombres_invalidos) == 0:
        print("OK: Los nombres están normalizados correctamente.")
    else:
        print("Advertencia:", len(nombres_invalidos),
              "aristas tienen nombres no válidos (puede ser normal).")

    # 4. Muestra aleatoria de 10 aristas
    print("\nMuestra aleatoria de 10 aristas tras procesar:\n")

    import random
    edges = list(G.edges(data=True))
    n = min(10, len(edges))
    sample = random.sample(edges, n)
    for u, v, data in sample:
        print("U:", u, "V:", v)
        print("  highway:", data.get('highway'))
        print("  maxspeed_kph:", data.get('maxspeed_kph'))
        print("  name:", data.get('name'))
        print()

if __name__ == '__main__':
    print("Cargando grafo original...")
    G_multi = carga_grafo()

    print("Procesando grafo...")
    G = procesa_grafo(G_multi)

    print("Resumen del grafo procesado:")
    print(resumen(G))

    verifica_grafo(G)

