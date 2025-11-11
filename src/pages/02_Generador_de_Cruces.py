import base64
from pathlib import Path
from logging import getLogger

import streamlit as st
import pandas as pd

from src.projects.generador_de_cruces.mermaid_bracket_generator import MermaidBracketVisualizer
from src.projects.generador_de_cruces.tournament_seeder import TournamentSeeder
from src.projects.generador_de_cruces.utils import Pareja, Competidor

logger = getLogger(__name__)

st.set_page_config(
    page_title="Generador de Cruces",
    page_icon=":material/social_leaderboard:",
    layout="wide"
)

# Título de la aplicación
st.title(":material/social_leaderboard: Generador de cruces")

def generate_cruces(df, mode, category):
    df_filter = df[df['Categoria'] == category]
    if mode == "Parejas":
        df_filter = df_filter.rename(columns={"UKE": "Uke"})
        competidores_data = df_filter[['Tori', 'Uke', 'Equipo']].values.tolist()
        competidores = [
            Pareja(tori=t, uke=u, equipo=e, id=i)
            for i, (t, u, e) in enumerate(competidores_data)
        ]
    else:
        competidores_data = df_filter[['Tori', 'Equipo']].values.tolist()
        competidores = [
            Competidor(tori=t, equipo=e, id=i)
            for i, (t, e) in enumerate(competidores_data)
        ]

    if len(competidores) < 2:
        st.warning("Se requieren al menos 2 competidores para generar los cruces.")

    # 1. Inicializar y ejecutar el Seeder
    seeder = TournamentSeeder(competidores, mode)
    cruces = seeder.generar_cruces()
    print("\n--- Resumen del Seeding Óptimo ---")
    if mode == "Parejas":
        seeding_names = [f"{i + 1}. ({p.tori}/{p.uke}, {p.equipo})" for i, p in enumerate(seeder.optimal_seeding)]
    else:
        seeding_names = [f"{i + 1}. ({p.tori}, {p.equipo})" for i, p in enumerate(seeder.optimal_seeding)]
    print("\n".join(seeding_names))

    visualizer = MermaidBracketVisualizer(seeder)
    try:
        ruta_pdf = visualizer.visualizar(category)
        ruta_pdf = Path(ruta_pdf)
    except Exception as e:
        logger.error(e)
        st.error("Ha habido un error al generar el pdf")

    if ruta_pdf.exists():
        # Leer el archivo PDF
        with open(ruta_pdf, "rb") as f:
            pdf_bytes = f.read()

        # Mostrar el PDF embebido
        base64_pdf = base64.b64encode(pdf_bytes).decode("utf-8")
        pdf_display = f'''
            <iframe src="data:application/pdf;base64,{base64_pdf}" width="700" height="900" type="application/pdf"></iframe>
            '''
        st.markdown(pdf_display, unsafe_allow_html=True)

        # Botón para descargar el PDF
        st.download_button(
            label="📥 Descargar PDF",
            data=pdf_bytes,
            file_name=ruta_pdf.name,
            mime="application/pdf"
        )
    else:
        st.error(f"No se encontró el archivo: {ruta_pdf}")

# Cuadro para subir un archivo
archivo = st.file_uploader("Sube tu archivo CSV", type=["csv"])
if archivo is not None:
    st.success(f"Archivo subido correctamente: {archivo.name}")
    df = pd.read_csv(archivo)
    df['Tori'] = df['NOMBRE'] + " " + df['APELLIDOS']
    df = df.rename(columns={'CLUB': 'Equipo', 'CATEGORÍA': 'Categoria'})

    # Desplegable para seleccionar el modo
    mode = st.selectbox(
        "Selecciona el modo:",
        ["Individual", "Parejas"]
    )

    # Filtro por categoría
    category = st.selectbox("Selecciona la categoria:", df['Categoria'].unique())
    if st.button("Generar Cruces"):
        generate_cruces(df, mode, category)
