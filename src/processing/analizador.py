import pandas as pd

def analizar_vuelta(file_path):
    # 1. Cargar datos
    df = pd.read_csv(file_path)
    
    # 2. Detectar inicio de frenada
    # Buscamos el primer punto donde el freno > 0.1 (10%)
    frenada = df[df['freno'] > 0.1]
    
    if not frenada.empty:
        punto_inicio = frenada.iloc[0]['distancia']
        vel_inicio = frenada.iloc[0]['velocidad']
        punto_fin = frenada.iloc[-1]['distancia']
        distancia_frenada = punto_fin - punto_inicio
        
        print(f"--- ANÁLISIS DE TELEMETRÍA: {file_path} ---")
        print(f"Punto de inicio de frenada: {punto_inicio:.2f} metros")
        print(f"Velocidad al frenar: {vel_inicio:.2f} km/h")
        print(f"Distancia total de frenada: {distancia_frenada:.2f} metros")
    else:
        print("No se detectaron maniobras de frenada.")

if __name__ == "__main__":
    analizar_vuelta('data/vuelta_1.csv')