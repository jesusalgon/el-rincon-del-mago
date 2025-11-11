import math
import random
from typing import List, Dict, Tuple, Literal, Union

from src.projects.generador_de_cruces.utils import Pareja, Competidor


class TournamentSeeder:
    PENALTY_WEIGHT_INTEGRANTE: int = 5
    PENALTY_WEIGHT_EQUIPO: int = 2

    def __init__(self, competidores: List[Pareja | Competidor], mode: Literal['Individual', 'Parejas']):
        self.competidores = competidores
        self.mode = mode
        self.N = len(competidores)
        self.is_included_bye = False
        if self.N % 2 != 0:
            competidor_bye = self._generate_competidor_bye(self.N)
            self.competidores.append(competidor_bye)
            self.is_included_bye = True
        self.penalizaciones_precalculadas = self._precalcular_penalizaciones_base()
        self.optimal_seeding: List[Pareja | Competidor] = []
        self.final_cost: float = 0.0

    def calcular_siguiente_potencia_de_dos(self, n: int) -> int:
        """Calcula la potencia de 2 más pequeña mayor o igual a n."""
        if n <= 0: return 0
        k = 1
        while k < n: k <<= 1
        return k

    def _coincidencia_integrante(self, p1: Pareja, p2: Pareja) -> int:
        """Retorna 1 si las parejas comparten Tori o Uke."""
        if p1.tori in (p2.tori, p2.uke) or p1.uke in (p2.tori, p2.uke): return 1
        return 0

    def _coincidencia_equipo(self, p1: Pareja | Competidor, p2: Pareja | Competidor) -> int:
        """Retorna 1 si las parejas son del mismo equipo."""
        return 1 if p1.equipo == p2.equipo else 0

    def _precalcular_penalizaciones_base(self) -> Dict[Tuple[int, int], float]:
        """Precalcula la base de la penalización para cada par de parejas."""
        penalizaciones: Dict[Tuple[int, int], float] = {}

        for i in range(len(self.competidores)):
            for j in range(i + 1, len(self.competidores)):
                competidor1 = self.competidores[i]
                competidor2 = self.competidores[j]

                Ci = self._coincidencia_integrante(competidor1, competidor2) if self.mode == 'Parejas' else 0
                Ct = self._coincidencia_equipo(competidor1, competidor2)

                base_penalty = (self.PENALTY_WEIGHT_INTEGRANTE * Ci) + (self.PENALTY_WEIGHT_EQUIPO * Ct)
                penalizaciones[tuple(sorted((competidor1.id, competidor2.id)))] = float(base_penalty)

        return penalizaciones

    def calcular_puntuacion_total(self, seeding: List[Pareja | Competidor]) -> float:
        """Calcula la Puntuación Total del Bracket (Función de Costo SA)."""
        N = self.N + 1 if self.is_included_bye else self.N
        if N <= 1: return 0.0

        bracket_size = self.calcular_siguiente_potencia_de_dos(N)
        num_rondas = int(math.log2(bracket_size))
        total_score: float = 0.0

        for r in range(1, num_rondas + 1):
            group_size = 2 ** r

            for i in range(0, bracket_size, group_size):
                mid_point = i + group_size // 2

                for p1_index_seeding in range(i, min(mid_point, N)):
                    p1 = seeding[p1_index_seeding]

                    for p2_index_seeding in range(mid_point, min(i + group_size, N)):
                        p2 = seeding[p2_index_seeding]

                        id1, id2 = sorted((p1.id, p2.id))
                        base_penalty = self.penalizaciones_precalculadas[(id1, id2)]

                        # P_e = Base / R (Penalización inversamente proporcional a la ronda)
                        total_score += base_penalty / r

        return total_score

    def _generate_competidor_bye(self, id: int):
        if self.mode == 'Parejas':
            competidor_bye = Pareja(tori="BYE", uke='BYE', equipo="BYE", id=id)
        else:
            competidor_bye = Competidor(tori="BYE", equipo="BYE", id=id)

        return competidor_bye

    def run_simulated_annealing(
            self,
            T_initial: float = 100.0,
            T_min: float = 0.1,
            alpha: float = 0.999,
            max_iter: int = 100000
    ) -> List[Pareja | Competidor]:
        """Ejecuta el algoritmo de Simulated Annealing."""
        if self.N <= 1:
            self.optimal_seeding = self.competidores
            return self.competidores


        current_seeding = list(self.competidores)
        random.shuffle(current_seeding)

        current_cost = self.calcular_puntuacion_total(current_seeding)
        best_seeding = list(current_seeding)
        best_cost = current_cost

        T = T_initial
        iteration = 0

        print(f"--- Inicio SA | Costo Inicial: {current_cost:.2f} ---")

        while T > T_min and iteration < max_iter:
            i, j = random.sample(range(self.N + 1 if self.is_included_bye else self.N), 2)

            new_seeding = list(current_seeding)
            new_seeding[i], new_seeding[j] = new_seeding[j], new_seeding[i]

            new_cost = self.calcular_puntuacion_total(new_seeding)
            delta_E = new_cost - current_cost

            if delta_E < 0 or random.random() < math.exp(-delta_E / T):
                current_seeding = new_seeding
                current_cost = new_cost

                if new_cost < best_cost:
                    best_cost = new_cost
                    best_seeding = list(new_seeding)

            T *= alpha
            iteration += 1

        self.optimal_seeding = best_seeding
        self.final_cost = best_cost
        print(f"--- Fin SA | Mejor Costo: {best_cost:.2f} ---")

        return best_seeding

    def generar_cruces(self) -> List[Union[Tuple[str, str], Tuple[str, str]]]:
        """
        Genera los enfrentamientos de la Ronda 1.
        """
        N = self.N + 1 if self.is_included_bye else self.N
        if not self.optimal_seeding:
            self.optimal_seeding = self.run_simulated_annealing()

        enfrentamientos: List[Union[Tuple[str, str], Tuple[str, str]]] = []
        seeding_names = [f"{p.tori}" for p in self.optimal_seeding]

        last_enfrentamiento = None
        for i in range(0, N, 2):
            if seeding_names[i] == "BYE":
                last_enfrentamiento = (seeding_names[i + 1], seeding_names[i])
            elif seeding_names[i + 1] == "BYE":
                last_enfrentamiento = (seeding_names[i], seeding_names[i + 1])
            else:
                enfrentamientos.append((seeding_names[i], seeding_names[i + 1]))
        if last_enfrentamiento:
            enfrentamientos.append(last_enfrentamiento)

        return enfrentamientos


