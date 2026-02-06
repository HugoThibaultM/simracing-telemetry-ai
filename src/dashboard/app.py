import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import numpy as np
from fastdtw import fastdtw

# ==========================================
# 1. BASE DE CONOCIMIENTO (MAPA DEL CIRCUITO)
# ==========================================
def obtener_sector(distancia):
    """
    Traduce metros a nombres reales de curvas de Mónaco (aprox 3.3km).
    """
    if 0 <= distancia < 250: return "Recta Principal / Santa Devota (C1)"
    elif 250 <= distancia < 550: return "Subida Beau Rivage"
    elif 550 <= distancia < 750: return "Massenet (C3)"
    elif 750 <= distancia < 950: return "Casino (C4)"
    elif 950 <= distancia < 1200: return "Mirabeau Haute (C5)"
    elif 1200 <= distancia < 1350: return "Grand Hotel Hairpin (Loews) (C6)"
    elif 1350 <= distancia < 1550: return "Mirabeau Bas (C7)"
    elif 1550 <= distancia < 1750: return "Portier (C8)"
    elif 1750 <= distancia < 2100: return "El Túnel"
    elif 2100 <= distancia < 2300: return "Nouvelle Chicane (C10)"
    elif 2300 <= distancia < 2600: return "Tabac (C12)"
    elif 2600 <= distancia < 2900: return "Zona Piscina (Swimming Pool)"
    elif 2900 <= distancia < 3100: return "La Rascasse (C18)"
    elif 3100 <= distancia < 3400: return "Anthony Noghes (C19)"
    else: return f"Recta (Metro {distancia:.0f})"

# ==========================================
# 2. MOTORES MATEMÁTICOS (DTW + ANÁLISIS)
# ==========================================

def alinear_vueltas(df_usuario, df_pro, col_ref='velocidad'):
    """
    Aplica Dynamic Time Warping (DTW) para sincronizar dos vueltas.
    """
    s1 = np.array(df_usuario[col_ref].fillna(0))
    s2 = np.array(df_pro[col_ref].fillna(0))
    
    # Usamos lambda para evitar el error "Input vector should be 1-D"
    distancia, path = fastdtw(s1, s2, dist=lambda x, y: abs(x - y))
    
    # Reconstrucción de índices sincronizados
    new_idx_u = [x[0] for x in path]
    new_idx_p = [x[1] for x in path]
    
    df_u_warped = df_usuario.iloc[new_idx_u].reset_index(drop=True)
    df_p_warped = df_pro.iloc[new_idx_p].reset_index(drop=True)
    
    return df_u_warped, df_p_warped, distancia

def generar_informe(df_u, df_p, distancia_dtw):
    """
    Analiza la diferencia y genera el reporte textual con nombres de curvas.
    """
    # Calculamos el delta (diferencia de velocidad)
    delta = df_u['velocidad'].reset_index(drop=True) - df_p['velocidad'].reset_index(drop=True)
    
    # Buscamos el punto donde la diferencia es más negativa (peor pérdida)
    peor_momento_idx = delta.idxmin()
    peor_delta = delta.min()
    
    try:
        distancia_problema = df_u.iloc[peor_momento_idx]['distancia']
        lugar_problema = obtener_sector(distancia_problema)
    except:
        distancia_problema = 0
        lugar_problema = "Zona desconocida"
    
    st.markdown("### 📝 Informe del Ingeniero de Pista")
    st.markdown("---")
    
    # Métricas clave
    col1, col2, col3 = st.columns(3)
    col1.metric("Similitud de Trazada (DTW)", f"{distancia_dtw:.0f}")
    col2.metric("Pérdida Crítica", f"{peor_delta:.1f} km/h", delta_color="inverse")
    col3.metric("Ubicación del Error", lugar_problema)
    
    # Diagnóstico Inteligente
    if peor_delta < -25:
        st.error(f"🚨 **PROBLEMA CRÍTICO EN {lugar_problema.upper()}:**\n\n"
                 f"Estás cediendo **{abs(peor_delta):.1f} km/h** contra la vuelta de referencia. "
                 "Posible causa: Frenada demasiado temprana o falta de tracción en la salida. Revisa los pedales abajo.")
    elif peor_delta < -10:
        st.warning(f"⚠️ **MEJORA POSIBLE EN {lugar_problema.upper()}:**\n\n"
                   f"Estás perdiendo **{abs(peor_delta):.1f} km/h**. "
                   "Intenta llevar más velocidad mínima (apex speed) en el centro de la curva.")
    else:
        st.success("✅ **RITMO COMPETITIVO:** Vuelta muy sólida. No se detectan errores graves de velocidad en ningún sector.")

# ==========================================
# 3. INTERFAZ GRÁFICA (STREAMLIT)
# ==========================================

st.set_page_config(page_title="SimRacing Engineer IA", layout="wide", page_icon="🏎️")
st.title("🏎️ Ingeniero Virtual con IA (TFG)")
st.markdown("**Sistema Avanzado de Análisis de Telemetría (Velocidad, Pedales y Marchas)**")

# --- BARRA LATERAL ---
st.sidebar.header("🎛️ Panel de Control")
suavizado = st.sidebar.slider("Filtro de Ruido (Rolling Mean)", 1, 50, 10)
usar_dtw = st.sidebar.checkbox("Activar IA de Alineación (DTW)", value=False)

st.sidebar.divider()
st.sidebar.subheader("📂 Carga de Datos")
archivo_u = st.sidebar.file_uploader("Tu Vuelta (CSV)", type=['csv'])
archivo_p = st.sidebar.file_uploader("Vuelta Pro (CSV)", type=['csv'])

# --- LÓGICA PRINCIPAL ---
if archivo_u and archivo_p:
    df_u = pd.read_csv(archivo_u)
    df_p = pd.read_csv(archivo_p)

    # 1. PROCESADO DE SEÑAL
    if 'velocidad' in df_u.columns:
        df_u['velocidad'] = df_u['velocidad'].rolling(window=suavizado, center=True).mean().fillna(df_u['velocidad'])
        df_p['velocidad'] = df_p['velocidad'].rolling(window=suavizado, center=True).mean().fillna(df_p['velocidad'])

    # 2. INTELIGENCIA ARTIFICIAL (DTW)
    if usar_dtw:
        with st.spinner("🤖 La IA está sincronizando las vueltas y analizando sectores..."):
            # Reducción de datos para la demo (1 de cada 5 puntos)
            df_u_red = df_u.iloc[::5]
            df_p_red = df_p.iloc[::5]
            
            # Ejecutamos DTW
            df_u, df_p, distancia = alinear_vueltas(df_u_red, df_p_red)
            
            # Generamos el informe textual
            generar_informe(df_u, df_p, distancia)

    # 3. VISUALIZACIÓN
    tab1, tab2 = st.tabs(["📈 Telemetría Completa", "⏱️ Análisis de Delta"])

    with tab1:
        st.subheader("📡 Telemetría Comparada: Usuario vs Pro")
        
        # --- A) GRÁFICA DE VELOCIDAD ---
        fig_speed = go.Figure()
        
        # Ejes inteligentes (Manejo de DTW)
        eje_x_u = df_u['distancia'] if not usar_dtw else list(range(len(df_u)))
        eje_x_p = df_p['distancia'] if not usar_dtw else list(range(len(df_p)))
        label_x = "Distancia (m)" if not usar_dtw else "Índice Sincronizado (Warped Time)"

        fig_speed.add_trace(go.Scatter(x=eje_x_u, y=df_u['velocidad'], name="Tú (Velocidad)", line=dict(color='cyan', width=2)))
        fig_speed.add_trace(go.Scatter(x=eje_x_p, y=df_p['velocidad'], name="Pro (Velocidad)", line=dict(color='#ff4b4b', width=2)))
        fig_speed.update_layout(template="plotly_dark", height=400, title="Velocidad (km/h)", margin=dict(b=0), xaxis_title=label_x)
        st.plotly_chart(fig_speed, use_container_width=True)

        # --- B) GRÁFICA DE PEDALES (INPUTS) ---
        st.markdown("#### 👣 Inputs de Pedales (Técnica de Conducción)")
        fig_pedals = go.Figure()
        
        # Normalización automática de pedales (si vienen en 0-1 los pasamos a 0-100)
        def normalizar_pedal(serie):
            if serie.max() <= 1.1: return serie * 100
            return serie

        freno_u = normalizar_pedal(df_u['freno'])
        freno_p = normalizar_pedal(df_p['freno'])
        acel_u = normalizar_pedal(df_u['acelerador'])
        acel_p = normalizar_pedal(df_p['acelerador'])

        # Pintamos Acelerador (Verdes)
        fig_pedals.add_trace(go.Scatter(x=eje_x_u, y=acel_u, name="Tu Acelerador", line=dict(color='#00ff00', width=1), fill='tozeroy', opacity=0.3))
        fig_pedals.add_trace(go.Scatter(x=eje_x_p, y=acel_p, name="Pro Acelerador", line=dict(color='#006400', width=2, dash='dot')))
        
        # Pintamos Freno (Rojos/Naranjas)
        fig_pedals.add_trace(go.Scatter(x=eje_x_u, y=freno_u, name="Tu Freno", line=dict(color='#ff8000', width=1.5)))
        fig_pedals.add_trace(go.Scatter(x=eje_x_p, y=freno_p, name="Pro Freno", line=dict(color='#8b0000', width=2, dash='dot')))

        fig_pedals.update_layout(template="plotly_dark", height=300, title="Pedales (%)", yaxis_title="Presión %", margin=dict(t=30, b=0))
        st.plotly_chart(fig_pedals, use_container_width=True)

        # --- C) GRÁFICA DE MARCHAS (GEAR) ---
        # Detectamos si la columna se llama 'marcha', 'nGear', 'gear', etc.
        col_marcha = None
        for c in ['marcha', 'nGear', 'gear', 'Gear']:
            if c in df_u.columns:
                col_marcha = c
                break
        
        if col_marcha:
            st.markdown("#### ⚙️ Selección de Marchas")
            fig_gear = go.Figure()
            # CORRECCIÓN: Usamos shape='hv' dentro de line=dict(...)
            fig_gear.add_trace(go.Scatter(x=eje_x_u, y=df_u[col_marcha], name="Tu Marcha", 
                                          line=dict(color='cyan', shape='hv')))
            fig_gear.add_trace(go.Scatter(x=eje_x_p, y=df_p[col_marcha], name="Pro Marcha", 
                                          line=dict(color='red', dash='dot', shape='hv')))
            
            fig_gear.update_layout(template="plotly_dark", height=200, title="Marchas", yaxis=dict(dtick=1))
            st.plotly_chart(fig_gear, use_container_width=True)

    with tab2:
        st.subheader("Diferencial de Rendimiento (Delta)")
        if len(df_u) == len(df_p):
            delta = df_u['velocidad'].reset_index(drop=True) - df_p['velocidad'].reset_index(drop=True)
            
            fig_delta = go.Figure()
            # Usamos el mismo eje X sincronizado
            eje_delta = list(range(len(delta)))
            
            fig_delta.add_trace(go.Scatter(x=eje_delta, y=delta, name="Delta Velocidad", fill='tozeroy', line=dict(color='yellow')))
            fig_delta.add_hline(y=0, line_dash="dash", line_color="gray")
            fig_delta.update_layout(template="plotly_dark", height=350, yaxis_title="Diferencia (km/h)", xaxis_title="Muestras")
            st.plotly_chart(fig_delta, use_container_width=True)
        else:
            st.info("💡 Activa la casilla **'Activar IA de Alineación'** para ver el Delta exacto.")

else:
    st.info("👋 Sube los archivos CSV para comenzar el análisis.")