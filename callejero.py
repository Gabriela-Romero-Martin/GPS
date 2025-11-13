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

Complétese esta descripción según las funcionalidades agregadas por el grupo.
"""

import osmnx as ox
import networkx as nx
import pandas as pd
import re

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
    df_calles = pd.read_csv('C:/2_IMAT/M_Disc/GPS/direcciones.csv',encoding='latin1', sep=';',usecols=["VIA_CLASE","VIA_PAR","VIA_NOMBRE","NUMERO","LATITUD","LONGITUD"])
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
    
    via_clase = match.group(1)        # El grupo 1 se corresponde con la columna VIA_CLASE. 
    via_par = match.group(2) or ''    # El grupo 2 se corresponde con la columna VIA_PAR, si este grupo está vacío el valor de la columna es ''.
    via_nombre = match.group(3)       # El grupo 3 se corresponde con la columna VIA_NOMBRE.
    numero = int(match.group(4))      # El grupo 4 se corresponde con la columna NUMERO, lo pasamos a formato int. 
    
    # Como en el df los nombres están guardados sin tildes debemos eliminarlas también de via_nombre. 
    # str.maketrans crea una correspondencia entre las dos cadenas, de tal modo que Á->A, É->E, etc. 
    cambios = str.maketrans("ÁÉÍÓÚ", "AEIOU") 
    # La función translate le aplica los cambios creados a la variable. 
    via_nombre = via_nombre.translate(cambios)
    print(via_nombre)
    # Buscamos la fila que contenga los datos extraidos de la dirección. Si existe devolvemos la latitud y longitud sino, devolvemos error. 
    fila = callejero[(callejero['VIA_CLASE'] == via_clase) & (callejero['VIA_PAR'] == via_par) & (callejero['VIA_NOMBRE'] == via_nombre) & (callejero['NUMERO'] == numero)]
    if len(fila) == 0: 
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
    pass


def procesa_grafo(multidigrafo:nx.MultiDiGraph) -> nx.DiGraph:
    """ Función que recupera el quiver de calles de Madrid de OpenStreetMap.
    Args:
        multidigrafo: multidigrafo de las calles de Madrid obtenido de OpenStreetMap.
    Returns:
        nx.DiGraph: Grafo dirigido y sin bucles asociado al multidigrafo dado.
    Raises: None
    """
    pass

