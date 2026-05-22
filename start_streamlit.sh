#!/bin/bash
cd /home/usuario/Escritorio/Proyectos/combo-retiro-system
source venv/bin/activate
streamlit run dashboard_estadisticas.py --server.port 8501 --server.address 0.0.0.0
