from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.genetic_algorithm import (
    FREE_SUBJECT_ID,
    GAConfig,
    Subject,
    blocks_by_subject as blocks_by_subject_fn,
    decode_schedule,
    run_genetic_algorithm,
)
from app.schemas import GeneOut, RunRequest, RunResponse


app = FastAPI(title="Algoritmo Genético - Horario de Estudio", version="1.0.0")

# Permite que el frontend (React) consuma el backend durante desarrollo.
# En producción, conviene restringir los orígenes.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/run", response_model=RunResponse)
def run_ga(payload: RunRequest) -> RunResponse:
    subjects = [
        Subject(
            id=s.id,
            name=s.name,
            difficulty=s.difficulty,
            importance=s.importance,
        )
        for s in payload.subjects
    ]

    config = GAConfig(
        population_size=payload.params.population_size,
        generations=payload.params.generations,
        crossover_rate=payload.params.crossover_rate,
        mutation_rate=payload.params.mutation_rate,
        elitism=payload.params.elitism,
        tournament_k=payload.params.tournament_k,
        random_seed=payload.params.random_seed,
        days=payload.days,
        blocks_per_day=payload.blocks_per_day,
        allow_free_blocks=payload.allow_free_blocks,
    )

    result = run_genetic_algorithm(subjects, config)
    best = result["best_individual"]

    subjects_by_id = {s.id: s for s in subjects}

    schedule = decode_schedule(best, subjects_by_id, payload.days, payload.blocks_per_day)
    blocks_by_subject = blocks_by_subject_fn(best, subjects_by_id)

    chromosome_structure: list[GeneOut] = []
    for idx, subject_id in enumerate(best):
        day_index = idx // payload.blocks_per_day
        block_index = idx % payload.blocks_per_day
        if subject_id == FREE_SUBJECT_ID:
            subject_name = "Libre"
        else:
            subject_name = subjects_by_id[subject_id].name

        chromosome_structure.append(
            GeneOut(
                index=idx,
                day_index=day_index,
                block_index=block_index,
                subject_id=subject_id,
                subject_name=subject_name,
            )
        )

    return RunResponse(
        best_fitness=float(result["best_fitness"]),
        schedule=schedule,
        blocks_by_subject=blocks_by_subject,
        fitness_history=result["fitness_history"],
        chromosome_structure=chromosome_structure,
        chromosome_raw=best,
    )
