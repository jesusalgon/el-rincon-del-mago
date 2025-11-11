import pandas as pd

from src.projects.generador_de_cruces.mermaid_bracket_generator import MermaidBracketVisualizer
from src.projects.generador_de_cruces.tournament_seeder import TournamentSeeder
from src.projects.generador_de_cruces.utils import Pareja, Competidor

if __name__ == '__main__':
    mode = 'parejas'

    # # Ejemplo con 7 parejas (N=7). Se necesita 1 Bye (8 - 7 = 1).
    # DATOS_EJEMPLO_CON_UN_BYE = [
    #     ("Tori_A", "Uke_A", "Equipo_1"),
    #     ("Tori_A", "Uke_G", "Equipo_1"),
    #     ("Tori_A", "Uke_B", "Equipo_2"),
    #     ("Tori_C", "Uke_C", "Equipo_1"),
    #     ("Tori_D", "Uke_D", "Equipo_4"),
    #     ("Tori_E", "Uke_E", "Equipo_5"),
    #     ("Tori_F", "Uke_F", "Equipo_6"),
    # ]
    #
    # df = pd.DataFrame(DATOS_EJEMPLO_CON_UN_BYE, columns=["Tori", "Uke", "Equipo"])
    # if df.empty or 'Tori' not in df.columns or 'Uke' not in df.columns or 'Equipo' not in df.columns:
    #     print("Error: El CSV debe contener las columnas 'Tori', 'Uke' y 'Equipo'.")

    archivo = '/Users/jesus.saldana/Downloads/INSCRIPCIONES CAMPEONATO 2025 FEJJYDA - RANDOM ATTACKS.csv'
    df = pd.read_csv(archivo)
    df['Tori'] = df['NOMBRE'] + " " + df['APELLIDOS']
    df = df.rename(columns={'CLUB': 'Equipo', 'CATEGORÍA': 'Categoria'})
    print(df.columns)
    df_filter = df[df['Categoria'] == 'CADETE']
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
        print("Se requieren al menos 2 competidores para generar un bracket.")

    # 1. Inicializar y ejecutar el Seeder
    seeder = TournamentSeeder(competidores, mode)
    cruces  = seeder.generar_cruces()
    print("\n--- Resumen del Seeding Óptimo ---")
    if mode == "Parejas":
        seeding_names = [f"{i + 1}. ({p.tori}/{p.uke}, {p.equipo})" for i, p in enumerate(seeder.optimal_seeding)]
    else:
        seeding_names = [f"{i + 1}. ({p.tori}, {p.equipo})" for i, p in enumerate(seeder.optimal_seeding)]
    print("\n".join(seeding_names))

    visualizer = MermaidBracketVisualizer(seeder)
    visualizer.visualizar()


