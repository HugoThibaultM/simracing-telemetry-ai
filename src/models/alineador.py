import numpy as np
from fastdtw import fastdtw
from scipy.spatial.distance import euclidean
import pandas as pd

def alinear_vueltas(df_usuario, df_pro, col_ref='velocidad'):
    """
    Utiliza Dynamic Time Warping para sincronizar la vuelta del usuario con la del pro.
    Devuelve los dataframes modificados para que coincidan pico con pico.
    """
    print("🤖 Iniciando alineación DTW... (Esto puede tardar un poco)")
    
    # 1. Extraemos las señales a comparar (ej. Velocidad)
    # Convertimos a array de numpy y limpiamos nulos
    s1 = np.array(df_usuario[col_ref].fillna(0))
    s2 = np.array(df_pro[col_ref].fillna(0))
    
    # 2. Aplicamos DTW
    # dist es la "distancia" total entre vueltas (qué tan diferentes son)
    # path es una lista de pares [(indice_u, indice_p), ...] que dice qué punto va con cual
    distancia, path = fastdtw(s1, s2, dist=euclidean)
    
    print(f"✅ Alineación completada. Distancia DTW: {distancia:.2f}")
    
    # 3. Reconstruimos las vueltas sincronizadas
    # Creamos listas vacías para guardar los datos reordenados
    new_idx_u = [x[0] for x in path] # Índices originales reordenados
    new_idx_p = [x[1] for x in path]
    
    # Reordenamos el DataFrame del usuario para que encaje con el del Pro
    # OJO: Aquí simplificamos creando un dataframe nuevo con los índices repetidos necesarios
    df_u_warped = df_usuario.iloc[new_idx_u].reset_index(drop=True)
    df_p_warped = df_pro.iloc[new_idx_p].reset_index(drop=True)
    
    # Ahora ambos tienen el mismo "largo" (len) y los eventos ocurren en la misma fila
    return df_u_warped, df_p_warped, distancia

if __name__ == "__main__":
    # Prueba rápida si ejecutamos este archivo solo
    try:
        df1 = pd.read_csv('data/vuelta_usuario.csv').head(500) # Solo 500 filas para probar rápido
        df2 = pd.read_csv('data/vuelta_pro.csv').head(500)
        u, p, d = alinear_vueltas(df1, df2)
        print(f"Longitud original: {len(df1)} -> Longitud alineada: {len(u)}")
    except:
        print("Para probar, asegúrate de tener los CSVs en la carpeta data/")