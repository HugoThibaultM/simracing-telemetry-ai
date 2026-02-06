import pandas as pd
import numpy as np
import os

def generar_datos_vuelo():
    # 1. Crear la carpeta data si no existe
    if not os.path.exists('data'):
        os.makedirs('data')
    
    # 2. Simular una vuelta de 1000 metros
    distancia = np.linspace(0, 1000, 1000)
    
    # Simular velocidad: el coche va a 200, frena a 80 en el metro 500 y acelera
    velocidad = 200 - 120 * np.exp(-(distancia - 500)**2 / 3000)
    
    # Simular pedales (1.0 es 100%)
    acelerador = np.where(distancia < 400, 1.0, 0.0)
    acelerador = np.where(distancia > 600, 1.0, acelerador)
    freno = np.where((distancia >= 400) & (distancia <= 550), 0.9, 0.0)

    # 3. Guardar en un CSV
    df = pd.DataFrame({
        'distancia': distancia,
        'velocidad': velocidad,
        'acelerador': acelerador,
        'freno': freno
    })
    
    df.to_csv('data/vuelta_1.csv', index=False)
    print("✅ ¡Archivo data/vuelta_1.csv generado con éxito!")

if __name__ == "__main__":
    generar_datos_vuelo()

# En main.py, añade o modifica para crear la vuelta_2
def generar_vuelta_2():
    distancia = np.linspace(0, 1000, 1000)
    # Frenada más temprana (metro 450) y más lenta
    velocidad = 200 - 130 * np.exp(-(distancia - 450)**2 / 4000)
    freno = np.where((distancia >= 380) & (distancia <= 500), 0.85, 0.0)
    
    df = pd.DataFrame({'distancia': distancia, 'velocidad': velocidad, 'freno': freno})
    df.to_csv('data/vuelta_2.csv', index=False)
    print("✅ vuelta_2.csv generada (Referencia)")

generar_vuelta_2()