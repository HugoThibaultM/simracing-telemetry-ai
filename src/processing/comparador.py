import pandas as pd
import plotly.graph_objects as go

def comparar_vueltas(path1, path2):
    v1 = pd.read_csv(path1)
    v2 = pd.read_csv(path2)

    # Crear figura con subplots (Velocidad y Delta)
    from plotly.subplots import make_subplots
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, 
                        vertical_spacing=0.1,
                        subplot_titles=("Comparación de Velocidad", "Delta de Tiempo (v1 vs v2)"))

    # Graficar Velocidades
    fig.add_trace(go.Scatter(x=v1['distancia'], y=v1['velocidad'], name="Vuelta 1 (Tú)"), row=1, col=1)
    fig.add_trace(go.Scatter(x=v2['distancia'], y=v2['velocidad'], name="Vuelta 2 (Pro)"), row=1, col=1)

    # Calcular Delta aproximado (Simplificado para el TFG)
    # Delta = v1_velocidad - v2_velocidad (Si es negativo, vas más lento)
    delta = v1['velocidad'] - v2['velocidad']
    
    fig.add_trace(go.Scatter(x=v1['distancia'], y=delta, name="Diferencia Velocidad", 
                             line=dict(color='red', dash='dot')), row=2, col=1)

    fig.update_layout(height=800, title_text="Análisis Comparativo de Telemetría")
    fig.show()

if __name__ == "__main__":
    comparar_vueltas('data/vuelta_1.csv', 'data/vuelta_2.csv')