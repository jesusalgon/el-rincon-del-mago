import streamlit as st

st.set_page_config(
    page_title="El Rincón del Mago",
    page_icon=":material/home:",
    layout="wide"
)

projects = {
    ":material/social_leaderboard: Generador de cruces": {
        "description": "Genera cruces por parejas (Random Attacks) o individual (Ground Fight, Sports Fighting...).",
        "file": "02_Generador_de_Cruces"
    }
}

for name, data in projects.items():
    with st.expander(name):  # Expander para mostrar la descripción al hacer click
        st.write(data["description"])  # Muestra la descripción del proyecto
        if st.button(f":material/search: Acceder a {name}", key=name):
            st.switch_page(f"pages/{data['file']}.py")
