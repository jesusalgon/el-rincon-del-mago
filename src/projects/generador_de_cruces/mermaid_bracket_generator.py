import base64
import math

import requests

from src.projects.generador_de_cruces.tournament_seeder import TournamentSeeder


class MermaidBracketVisualizer:

    def __init__(self, seeder: TournamentSeeder):
        self.seeder = seeder
        self.N_real = seeder.N
        self.bracket_size = seeder.calcular_siguiente_potencia_de_dos(self.N_real)
        self.num_rondas = int(math.log2(self.bracket_size))
        self.cruces = seeder.generar_cruces()

    def _parse_name(self, name: str, n_padding: int = 35) -> str:
        return "**" + name + "**"

    def _generate_mermaid_code(self) -> str:
        """Genera el código Mermaid para el bracket completo."""

        mermaid_code = ["graph TD"]
        generic_node_fill = f"{'_' * 35}\nVS\n{'_' * 35}"
        generic_pass_node_fill = f"{'_' * 35}\n&nbsp\nPase Directo"
        winner_node_fill = f"**GANADOR**\n{'_' * 35}"

        # 1. Definir los participantes de R1 como nodos
        # Usaremos identificadores únicos para cada match en cada ronda.
        node_counter = 0
        ronda_nodes = [[] for _ in range(self.num_rondas)]  # Para guardar los IDs de los nodos por ronda

        # Ronda 1 - Nodos de participantes (P1, P2, o P1 y BYE)
        for i, match in enumerate(self.cruces):
            p1_name, p2_name = match
            node_name = f"{self._parse_name(p1_name)}\nVS\n{self._parse_name(p2_name)}" if p2_name != "BYE" else f"{self._parse_name(p1_name)}\n&nbsp\nPase Directo"

            # Nodo para P1
            node_id_p1 = f"P{node_counter}"
            mermaid_code.append(f'    {node_id_p1}["{node_name}"]')
            ronda_nodes[0].append(node_id_p1)
            node_counter += 1

        # 2. Conectar con el resto de nodos sin rellenar
        for r_idx in range(0, self.num_rondas):  # r_idx 1 es R2, r_idx 2 es R3, etc.

            prev_ronda_nodes = ronda_nodes[r_idx]

            if len(prev_ronda_nodes) == 1:  # Solo queda el nodo del ganador
                break

            current_ronda_match_counter = 0
            is_odd = len(prev_ronda_nodes) % 2 != 0
            range_limit = len(prev_ronda_nodes) - 1 if is_odd else len(prev_ronda_nodes)
            for i in range(0, range_limit, 2):
                node_id_prev1 = prev_ronda_nodes[i]
                node_id_prev2 = prev_ronda_nodes[i + 1]

                # Nombre de la ronda actual (ej. R3, R4)
                current_round_num = r_idx + 2

                # Si es la última ronda antes del ganador (la final)
                if current_round_num == self.num_rondas:
                    match_node_id = f"FINAL_M{current_ronda_match_counter}"
                    mermaid_code.append(f'    {match_node_id}["{generic_node_fill}"]')
                else:
                    match_node_id = f"R{current_round_num}_M{current_ronda_match_counter}"
                    mermaid_code.append(
                        f'    {match_node_id}["{generic_node_fill}"]')

                ronda_nodes[r_idx + 1].append(match_node_id)

                # Conexiones
                mermaid_code.append(f"    {node_id_prev1} --> {match_node_id}")
                mermaid_code.append(f"    {node_id_prev2} --> {match_node_id}")
                current_ronda_match_counter += 1
            if is_odd:
                # Como es impar, hay que crear un nuevo nodo de Pase directo
                node_id_prev = prev_ronda_nodes[-1]
                match_node_id = f"R{current_round_num}_M{current_ronda_match_counter}"
                mermaid_code.append(
                    f'    {match_node_id}["{generic_pass_node_fill}"]')
                ronda_nodes[r_idx + 1].append(match_node_id)
                mermaid_code.append(f"    {node_id_prev} --> {match_node_id}")


        # 4. Añadir el nodo Ganador Final
        final_winner_node_id = f"GANADOR_FINAL"
        mermaid_code.append(f'    {final_winner_node_id}["{winner_node_fill}"]')

        # Conectar el último nodo de la última ronda al Ganador Final
        last_round_winner_node = ronda_nodes[self.num_rondas - 1][0]
        mermaid_code.append(f"    {last_round_winner_node} --> {final_winner_node_id}")

        return "\n".join(mermaid_code)

    def visualizar(self, file_suffix=""):
        """
        Genera el código Mermaid y lo guarda en un archivo .mmd.
        Requiere `mmdc` (Mermaid CLI) instalado para renderizar a PNG/PDF.
        """
        mermaid_code = self._generate_mermaid_code()
        print("Código Mermaid generado:")
        print(mermaid_code)

        # Codificar el diagrama en base64 (URL-safe)
        encoded_bytes = base64.urlsafe_b64encode(mermaid_code.encode("utf-8"))
        encoded_str = encoded_bytes.decode("utf-8")

        url = f"https://mermaid.ink/pdf/{encoded_str}?theme=neutral&landscape&fill"

        # Descargar la imagen
        response = requests.get(url)
        response.raise_for_status()  # Lanza error si algo falla

        file_name = f"cruces_{file_suffix}.pdf" if file_suffix else "cruces.pdf"
        file_path = f"projects/generador_de_cruces/data/{file_name}"
        with open(file_path, "wb") as f:
            f.write(response.content)

        return file_path
