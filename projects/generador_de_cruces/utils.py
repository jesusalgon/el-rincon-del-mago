from dataclasses import dataclass


@dataclass(frozen=True)
class Pareja:
    """Clase para representar a una pareja de competidores."""
    tori: str
    uke: str
    equipo: str
    id: int # ID único para el algoritmo


@dataclass(frozen=True)
class Competidor:
    """Clase para representar a un competidor."""
    tori: str
    equipo: str
    id: int  # ID único para el algoritmo
