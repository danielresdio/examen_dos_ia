from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.image_ga import GAConfig, decode_base64_image, encode_png_base64, run_genetic_algorithm
from app.schemas import RunRequest, RunResponse, ShapeOut


app = FastAPI(title="Algoritmo Genético - Generación de Imagen", version="1.0.0")

# Permite consumo desde el frontend durante desarrollo.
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
    target_rgb = decode_base64_image(payload.target_image_base64, payload.width, payload.height)

    config = GAConfig(
        population_size=payload.params.population_size,
        generations=payload.params.generations,
        crossover_rate=payload.params.crossover_rate,
        mutation_rate=payload.params.mutation_rate,
        elitism=payload.params.elitism,
        tournament_k=payload.params.tournament_k,
        random_seed=payload.params.random_seed,
        width=payload.width,
        height=payload.height,
        num_shapes=payload.num_shapes,
    )

    result = run_genetic_algorithm(target_rgb, config)

    best_image_base64 = encode_png_base64(result["best_render"])

    chromosome_structure = []
    for i, g in enumerate(result["best_individual"]):
        chromosome_structure.append(
            ShapeOut(
                index=i,
                kind=g.kind,
                x=float(g.x),
                y=float(g.y),
                w=float(g.w) if g.w is not None else None,
                h=float(g.h) if g.h is not None else None,
                r=float(g.r) if g.r is not None else None,
                color=[int(g.color[0]), int(g.color[1]), int(g.color[2])],
                alpha=float(g.alpha),
            )
        )

    return RunResponse(
        best_fitness=float(result["best_fitness"]),
        best_image_base64=best_image_base64,
        fitness_history=result["fitness_history"],
        chromosome_structure=chromosome_structure,
    )
