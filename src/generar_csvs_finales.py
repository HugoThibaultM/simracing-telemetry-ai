import fastf1
import pandas as pd
import os

# Configuración básica
print("🏎️ Iniciando descarga de datos de la FIA... (Esto puede tardar unos segundos)")

# Crear carpeta data si no existe
if not os.path.exists('data'):
    os.makedirs('data')

# 1. Cargamos la sesión de Clasificación de Mónaco 2023 (Pista corta y técnica)
session = fastf1.get_session(2023, 'Monaco', 'Q')
session.load()

# 2. Seleccionamos dos vueltas: La Pole (Verstappen) y la de Alonso
print("📊 Procesando vuelta de Verstappen (Pro)...")
lap_ver = session.laps.pick_driver('VER').pick_fastest()
telemetry_ver = lap_ver.get_telemetry()

print("📊 Procesando vuelta de Alonso (Usuario)...")
lap_alo = session.laps.pick_driver('ALO').pick_fastest()
telemetry_alo = lap_alo.get_telemetry()

# 3. FUNCIÓN DE LIMPIEZA (Para que encaje con tu TFG)
def preparar_csv(telemetry_data, filename):
    # Seleccionamos solo lo útil
    df = telemetry_data[['Distance', 'Speed', 'Throttle', 'Brake', 'RPM', 'nGear']]
    
    # RENOMBRAMOS las columnas al español para que tu app.py las entienda
    df.columns = ['distancia', 'velocidad', 'acelerador', 'freno', 'rpm', 'marcha']
    
    # Convertimos pedales a escala 0-1 (a veces vienen en 0-100)
    df['acelerador'] = df['acelerador'] / 100.0
    df['freno'] = df['freno'] / 100.0 # Ojo: en F1 el freno es presión, a veces es > 100, pero normalizamos
    
    # Guardamos
    path = f'data/{filename}'
    df.to_csv(path, index=False)
    print(f"✅ Archivo guardado: {path}")

# 4. Generamos los archivos
preparar_csv(telemetry_ver, 'vuelta_pro.csv')      # Esta será tu referencia
preparar_csv(telemetry_alo, 'vuelta_usuario.csv')  # Esta será "tu" vuelta

print("\n🎉 ¡LISTO! Ya tienes los CSVs en la carpeta 'data'.")
print("Ahora ve a tu Dashboard y sube 'vuelta_usuario.csv' y 'vuelta_pro.csv'")