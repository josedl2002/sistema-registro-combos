"""
Dashboard de Estadísticas de Retiros por Departamento
=====================================================
Este script usa Streamlit para mostrar la gráfica de retiros por departamento.

Ejecución:
    streamlit run dashboard_estadisticas.py
"""

import streamlit as st
import psycopg2
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Estadísticas de Retiros",
    page_icon="📊",
    layout="wide"
)

DB_CONFIG = {
    'dbname': 'combo_retiro_db',
    'user': 'postgres',
    'password': '123456',
    'host': 'localhost',
    'port': '5432'
}

def conectar_db():
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        return conn
    except Exception as e:
        st.error(f"Error al conectar a la base de datos: {e}")
        return None

def obtener_departamentos_con_retiros():
    conn = conectar_db()
    if conn is None:
        return pd.DataFrame()
    
    query = """
        SELECT 
            t.unidad_adscripcion AS departamento,
            COUNT(r.id) AS total_retiros,
            COUNT(DISTINCT t.cedula) AS trabajadores
        FROM combos_registroretiro r
        JOIN combos_trabajador t ON r.trabajador_id = t.id
        WHERE t.unidad_adscripcion IS NOT NULL AND t.unidad_adscripcion != ''
        GROUP BY t.unidad_adscripcion
        ORDER BY total_retiros DESC
    """
    
    try:
        df = pd.read_sql(query, conn)
        return df
    except Exception as e:
        st.error(f"Error al obtener datos: {e}")
        return pd.DataFrame()
    finally:
        conn.close()

st.title("📊 Estadísticas de Retiros")

df_retiros = obtener_departamentos_con_retiros()

if not df_retiros.empty:
    df_top10 = df_retiros.head(10)
    
    fig = px.bar(
        df_top10,
        x='departamento',
        y='total_retiros',
        color='total_retiros',
        color_continuous_scale='Blues',
        title="Oficinas con Retiros de Combos",
        labels={
            'departamento': 'Oficina',
            'total_retiros': 'Total Retiros'
        },
        text='total_retiros'
    )
    
    fig.update_layout(
        xaxis_tickangle=-45,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(family="Arial", size=12),
        height=500
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
else:
    st.info("No hay datos de retiros registrados aún.")

st.markdown("---")
st.markdown("<small>Sistema de Retiro de Combos</small>", unsafe_allow_html=True)
