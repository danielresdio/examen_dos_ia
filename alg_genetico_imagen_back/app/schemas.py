from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class GAParams(BaseModel):
    """Parámetros del algoritmo genético."""

    population_size: int = Field(default=60, ge=10, le=2000)
    generations: int = Field(default=200, ge=1, le=5000)
    crossover_rate: float = Field(default=0.9, ge=0.0, le=1.0)
    mutation_rate: float = Field(default=0.12, ge=0.0, le=1.0)
    elitism: int = Field(default=2, ge=0, le=50)
    tournament_k: int = Field(default=3, ge=2, le=10)
    random_seed: int | None = None


class RunRequest(BaseModel):
    """Entrada del endpoint.

    - `target_image_base64`: imagen objetivo en base64 (preferiblemente PNG/JPG).
    - El algoritmo trabaja internamente con resolución fija de 32x32 en RGB.

    Cromosoma:
    - lista de formas geométricas (rectángulos y círculos).
    """

    target_image_base64: str = Field(min_length=16)

    # Resolución del canvas (fija por el ejercicio, pero se deja parametrizable).
    width: int = Field(default=32, ge=8, le=128)
    height: int = Field(default=32, ge=8, le=128)

    # Número de formas por cromosoma.
    num_shapes: int = Field(default=30, ge=1, le=400)

    params: GAParams = Field(default_factory=GAParams)


class ShapeOut(BaseModel):
    """Forma geométrica (gen) para explicar el cromosoma."""

    index: int
    kind: Literal["rect", "circle"]

    # Normalizados a [0, 1] para poder graficar y explicar el cromosoma.
    x: float
    y: float
    w: float | None = None
    h: float | None = None
    r: float | None = None

    # Color RGB [0..255]
    color: list[int] = Field(min_length=3, max_length=3)

    # Opacidad [0..1]
    alpha: float


class RunResponse(BaseModel):
    """Salida del endpoint.

    - `best_image_base64`: mejor imagen encontrada (PNG) en base64.
    - `fitness_history`: best/avg por generación.
    - `chromosome_structure`: lista de formas (genes) para visualizar la estructura del cromosoma.
    """

    best_fitness: float
    best_image_base64: str

    fitness_history: dict[Literal["best", "avg"], list[float]]
    chromosome_structure: list[ShapeOut]
