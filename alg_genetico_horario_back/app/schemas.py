from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class SubjectInput(BaseModel):
    """Materia disponible para el horario.

    - `id`: identificador único (usado en el cromosoma).
    - `name`: nombre para mostrar.
    - `difficulty`: 1..5 (más alto = más difícil, se busca asignar más bloques).
    - `importance`: 1..5 (más alto = más importante, se penaliza no estudiar).
    """

    id: int = Field(ge=0)
    name: str = Field(min_length=1)
    difficulty: int = Field(ge=1, le=5)
    importance: int = Field(ge=1, le=5)


class GAParams(BaseModel):
    """Parámetros del algoritmo genético."""

    population_size: int = Field(default=80, ge=10, le=2000)
    generations: int = Field(default=120, ge=1, le=5000)
    crossover_rate: float = Field(default=0.9, ge=0.0, le=1.0)
    mutation_rate: float = Field(default=0.08, ge=0.0, le=1.0)
    elitism: int = Field(default=2, ge=0, le=50)
    tournament_k: int = Field(default=3, ge=2, le=10)
    random_seed: int | None = None


class RunRequest(BaseModel):
    """Entrada del endpoint.

    La semana se modela como 5 días, con hasta 3 bloques por día.

    La representación interna del cromosoma será de 15 genes (5 * 3),
    donde cada gen indica qué materia se estudia en ese bloque o `-1` para libre.
    """

    subjects: list[SubjectInput] = Field(min_length=1)
    params: GAParams = Field(default_factory=GAParams)

    # Si es True, se permite que existan bloques libres (-1). Si es False,
    # el cromosoma se llena siempre con materias.
    allow_free_blocks: bool = True

    days: list[str] = Field(
        default_factory=lambda: ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes"]
    )
    blocks_per_day: int = Field(default=3, ge=1, le=6)


class GeneOut(BaseModel):
    index: int
    day_index: int
    block_index: int
    subject_id: int
    subject_name: str


class RunResponse(BaseModel):
    """Salida del endpoint.

    Incluye:
    - mejor horario encontrado
    - resumen por materia (equivalente al ejemplo [2,1,3,0,2,1])
    - historial de fitness para graficar evolución
    - estructura del cromosoma para graficar (lista de genes)
    """

    best_fitness: float

    schedule: dict[str, list[str]]
    blocks_by_subject: dict[str, int]

    fitness_history: dict[Literal["best", "avg"], list[float]]

    chromosome_structure: list[GeneOut]
    chromosome_raw: list[int]
