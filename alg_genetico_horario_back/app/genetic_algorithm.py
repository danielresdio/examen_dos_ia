from __future__ import annotations

import random
from dataclasses import dataclass


FREE_SUBJECT_ID = -1


@dataclass(frozen=True)
class Subject:
    id: int
    name: str
    difficulty: int
    importance: int


@dataclass(frozen=True)
class GAConfig:
    population_size: int
    generations: int
    crossover_rate: float
    mutation_rate: float
    elitism: int
    tournament_k: int
    random_seed: int | None

    days: list[str]
    blocks_per_day: int
    allow_free_blocks: bool


def _chromosome_length(config: GAConfig) -> int:
    return len(config.days) * config.blocks_per_day


def _random_gene(subject_ids: list[int], allow_free_blocks: bool) -> int:
    if allow_free_blocks and random.random() < 0.20:
        return FREE_SUBJECT_ID
    return random.choice(subject_ids)


def create_individual(subject_ids: list[int], config: GAConfig) -> list[int]:
    """Crea un cromosoma (individuo) aleatorio.

    Cromosoma: lista de longitud `days * blocks_per_day`.
    Cada gen: `subject_id` o `-1` (bloque libre).

    Esta función corresponde a la **población inicial** del algoritmo genético.
    """

    length = _chromosome_length(config)
    return [_random_gene(subject_ids, config.allow_free_blocks) for _ in range(length)]


def decode_schedule(
    chromosome: list[int],
    subjects_by_id: dict[int, Subject],
    days: list[str],
    blocks_per_day: int,
) -> dict[str, list[str]]:
    schedule: dict[str, list[str]] = {}
    idx = 0
    for day in days:
        blocks: list[str] = []
        for _ in range(blocks_per_day):
            subject_id = chromosome[idx]
            if subject_id == FREE_SUBJECT_ID:
                blocks.append("Libre")
            else:
                blocks.append(subjects_by_id[subject_id].name)
            idx += 1
        schedule[day] = blocks
    return schedule


def blocks_by_subject(
    chromosome: list[int],
    subjects_by_id: dict[int, Subject],
) -> dict[str, int]:
    counts: dict[str, int] = {s.name: 0 for s in subjects_by_id.values()}
    for gene in chromosome:
        if gene == FREE_SUBJECT_ID:
            continue
        counts[subjects_by_id[gene].name] += 1
    return counts


def fitness(
    chromosome: list[int],
    subjects: list[Subject],
    config: GAConfig,
) -> float:
    """Función fitness.

    fitness = rendimiento_total - penalizaciones

    Rendimiento total:
    - Premia asignar bloques a materias difíciles e importantes.

    Penalizaciones:
    - No estudiar materias importantes.
    - Distribución desigual por día (balance de carga semanal).
    - Distribución desigual entre materias (evitar concentrar todo en pocas).

    Nota: la 'sobrecarga por día' se modela como desbalance: días con muchos bloques
    y otros con muy pocos (porque max por día es fijo).
    """

    subjects_by_id = {s.id: s for s in subjects}

    # Rendimiento: suma de peso por bloque asignado.
    total_score = 0.0
    for gene in chromosome:
        if gene == FREE_SUBJECT_ID:
            continue
        subj = subjects_by_id[gene]
        total_score += 1.0 * subj.difficulty + 1.2 * subj.importance

    # Conteos por materia.
    per_subject = {s.id: 0 for s in subjects}
    for gene in chromosome:
        if gene != FREE_SUBJECT_ID:
            per_subject[gene] += 1

    # Penalización: materia importante con 0 bloques.
    penalty_missing_important = 0.0
    for s in subjects:
        if s.importance >= 4 and per_subject[s.id] == 0:
            penalty_missing_important += 8.0 * s.importance

    # Penalización: desigualdad entre materias (varianza).
    subject_counts = list(per_subject.values())
    if subject_counts:
        mean = sum(subject_counts) / len(subject_counts)
        variance = sum((c - mean) ** 2 for c in subject_counts) / len(subject_counts)
    else:
        variance = 0.0
    penalty_subject_imbalance = 3.0 * variance

    # Penalización: desigualdad por día.
    day_loads: list[int] = []
    for d in range(len(config.days)):
        start = d * config.blocks_per_day
        end = start + config.blocks_per_day
        day_loads.append(sum(1 for g in chromosome[start:end] if g != FREE_SUBJECT_ID))

    mean_day = sum(day_loads) / len(day_loads)
    var_day = sum((x - mean_day) ** 2 for x in day_loads) / len(day_loads)
    penalty_day_imbalance = 4.0 * var_day

    # Penalización: demasiados bloques libres si allow_free_blocks.
    free_blocks = sum(1 for g in chromosome if g == FREE_SUBJECT_ID)
    penalty_too_free = 0.0
    if config.allow_free_blocks:
        penalty_too_free = 0.8 * free_blocks

    penalties = (
        penalty_missing_important
        + penalty_subject_imbalance
        + penalty_day_imbalance
        + penalty_too_free
    )

    return total_score - penalties


def tournament_selection(
    population: list[list[int]],
    fitnesses: list[float],
    k: int,
) -> list[int]:
    """Selección por torneo.

    Esta función corresponde a la fase de **selección**.
    """

    indices = random.sample(range(len(population)), k=k)
    best_idx = max(indices, key=lambda i: fitnesses[i])
    return population[best_idx]


def one_point_crossover(parent_a: list[int], parent_b: list[int]) -> tuple[list[int], list[int]]:
    """Cruce de 1 punto.

    Esta función corresponde a la fase de **cruce**.
    """

    if len(parent_a) != len(parent_b):
        raise ValueError("Parents must have the same length")

    if len(parent_a) < 2:
        return parent_a[:], parent_b[:]

    cut = random.randint(1, len(parent_a) - 1)
    child1 = parent_a[:cut] + parent_b[cut:]
    child2 = parent_b[:cut] + parent_a[cut:]
    return child1, child2


def mutate(individual: list[int], subject_ids: list[int], config: GAConfig) -> list[int]:
    """Mutación: cambia genes al azar.

    Esta función corresponde a la fase de **mutación**.
    """

    mutated = individual[:]
    for i in range(len(mutated)):
        if random.random() < config.mutation_rate:
            mutated[i] = _random_gene(subject_ids, config.allow_free_blocks)
    return mutated


def run_genetic_algorithm(subjects: list[Subject], config: GAConfig) -> dict:
    """Ejecuta el algoritmo genético completo."""

    if config.random_seed is not None:
        random.seed(config.random_seed)

    subject_ids = [s.id for s in subjects]

    # 1) Población inicial
    population = [create_individual(subject_ids, config) for _ in range(config.population_size)]

    best_history: list[float] = []
    avg_history: list[float] = []

    best_individual: list[int] | None = None
    best_fit = float("-inf")

    for _gen in range(config.generations):
        # 2) Evaluación
        fits = [fitness(ind, subjects, config) for ind in population]

        gen_best = max(fits)
        gen_avg = sum(fits) / len(fits)
        best_history.append(gen_best)
        avg_history.append(gen_avg)

        if gen_best > best_fit:
            best_fit = gen_best
            best_individual = population[max(range(len(population)), key=lambda i: fits[i])][:]

        # 3) Selección + 4) Cruce + 5) Mutación
        # Elitismo: mantener los N mejores.
        next_population: list[list[int]] = []
        if config.elitism > 0:
            elite_indices = sorted(range(len(population)), key=lambda i: fits[i], reverse=True)[: config.elitism]
            next_population.extend([population[i][:] for i in elite_indices])

        while len(next_population) < config.population_size:
            parent_a = tournament_selection(population, fits, k=config.tournament_k)
            parent_b = tournament_selection(population, fits, k=config.tournament_k)

            if random.random() < config.crossover_rate:
                child1, child2 = one_point_crossover(parent_a, parent_b)
            else:
                child1, child2 = parent_a[:], parent_b[:]

            child1 = mutate(child1, subject_ids, config)
            child2 = mutate(child2, subject_ids, config)

            next_population.append(child1)
            if len(next_population) < config.population_size:
                next_population.append(child2)

        # 6) Repetir
        population = next_population

    if best_individual is None:
        best_individual = population[0]
        best_fit = fitness(best_individual, subjects, config)

    return {
        "best_individual": best_individual,
        "best_fitness": best_fit,
        "fitness_history": {"best": best_history, "avg": avg_history},
    }
