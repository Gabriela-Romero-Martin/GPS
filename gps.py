# Importamos las librerías necesarias. 

# Importamos los ficheros necesarios. 
import callejero as f
import pandas as pd


# Creamos las funciones necesarias. 
def validate_coord(mensaje: str, direcciones: pd.DataFrame) -> tuple:
    ''''''
    while True: 
        try: 
            return f.busca_direccion(input(mensaje), direcciones)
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
        # Calculamos las coordenadas de origen y destino del trayecto. 
        coods_origen = validate_coord('Elige un punto de partida: ', direcciones)
        coords_destino = validate_coord('Elige un destino: ', direcciones)
    except f.ServiceNotAvailableError as error: 
        print(error)