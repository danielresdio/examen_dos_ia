from __future__ import annotations

import base64
import io
import random
from dataclasses import dataclass
from typing import Literal

from PIL import Image, ImageDraw


ShapeKind = Literal["rect", "circle"]


@dataclass
class ShapeGene:
    """Gen (forma) del cromosoma.

    Cada gen representa una forma geométrica semitransparente que se dibuja sobre un canvas.

    Representación interna:
    - `kind`: "rect" o "circle"
    - `x`, `y`: posición normalizada [0,1]
    - `w`, `h` o `r`: tamaño normalizado [0,1]
    - `color`: (r,g,b)
    - `alpha`: opacidad [0,1]
    """

    kind: ShapeKind
    x: float
    y: float
    w: float | None
    h: float | None
    r: float | None
    color: tuple[int, int, int]
    alpha: float


@dataclass(frozen=True)
class GAConfig:
    population_size: int
    generations: int
    crossover_rate: float
    mutation_rate: float
    elitism: int
    tournament_k: int
    random_seed: int | None

    width: int
    height: int
    num_shapes: int


def decode_base64_image(image_base64: str, width: int, height: int) -> Image.Image:
    """Decodifica una imagen base64 a una imagen Pillow RGB (width, height)."""

    raw = base64.b64decode(image_base64)
    img = Image.open(io.BytesIO(raw)).convert("RGB")
    return img.resize((width, height), Image.Resampling.NEAREST)


def encode_png_base64(rgb_image: Image.Image) -> str:
    """Codifica una imagen Pillow (RGB) a PNG base64."""

    img = rgb_image.convert("RGB")
    buff = io.BytesIO()
    img.save(buff, format="PNG")
    return base64.b64encode(buff.getvalue()).decode("utf-8")


def _rand01() -> float:
    return random.random()


def _rand_color() -> tuple[int, int, int]:
    return (random.randint(0, 255), random.randint(0, 255), random.randint(0, 255))


def random_gene() -> ShapeGene:
    """Crea un gen aleatorio (forma).

    Esto se usa al generar población inicial y al mutar genes.
    """

    kind: ShapeKind = "rect" if random.random() < 0.6 else "circle"

    x = _rand01()
    y = _rand01()

    if kind == "rect":
        w = random.uniform(0.05, 0.7)
        h = random.uniform(0.05, 0.7)
        r = None
    else:
        r = random.uniform(0.03, 0.5)
        w = None
        h = None

    color = _rand_color()
    alpha = random.uniform(0.05, 0.6)

    return ShapeGene(kind=kind, x=x, y=y, w=w, h=h, r=r, color=color, alpha=alpha)


def create_individual(config: GAConfig) -> list[ShapeGene]:
    """Crea un cromosoma (individuo) aleatorio.

    Esta función corresponde a la **población inicial** del algoritmo genético.
    """

    return [random_gene() for _ in range(config.num_shapes)]


def render_individual(individual: list[ShapeGene], width: int, height: int) -> Image.Image:
    """Renderiza un individuo a una imagen Pillow RGB."""

    base = Image.new("RGBA", (width, height), (0, 0, 0, 255))

    for g in individual:
        layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(layer)

        fill = (g.color[0], g.color[1], g.color[2], int(g.alpha * 255))

        if g.kind == "rect":
            x0 = int(g.x * (width - 1))
            y0 = int(g.y * (height - 1))
            x1 = int(min(1.0, g.x + (g.w or 0.0)) * (width - 1))
            y1 = int(min(1.0, g.y + (g.h or 0.0)) * (height - 1))
            if x1 <= x0:
                x1 = min(width - 1, x0 + 1)
            if y1 <= y0:
                y1 = min(height - 1, y0 + 1)
            draw.rectangle([x0, y0, x1, y1], fill=fill)
        else:
            cx = int(g.x * (width - 1))
            cy = int(g.y * (height - 1))
            rr = int((g.r or 0.1) * min(width, height))
            rr = max(1, rr)
            draw.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=fill)

        base = Image.alpha_composite(base, layer)

    return base.convert("RGB")


def fitness(rendered_rgb: Image.Image, target_rgb: Image.Image) -> float:
    """Función fitness.

    Se busca **maximizar** fitness, por lo que se utiliza:

    fitness = -MSE(rendered, target)

    donde MSE es el error cuadrático medio por pixel en RGB.
    Cuanto más se parezca la imagen generada a la imagen objetivo, menor el MSE
    y, por tanto, mayor el fitness.
    """

    # Ambas imágenes son 32x32 RGB.
    r_px = list(rendered_rgb.getdata())
    t_px = list(target_rgb.getdata())

    if len(r_px) != len(t_px):
        raise ValueError("Rendered and target images must have the same number of pixels")

    # MSE en RGB por pixel.
    total = 0.0
    for (r1, g1, b1), (r2, g2, b2) in zip(r_px, t_px):
        dr = float(r1 - r2)
        dg = float(g1 - g2)
        db = float(b1 - b2)
        total += dr * dr + dg * dg + db * db

    mse = total / (len(r_px) * 3.0)
    return -float(mse)


def tournament_selection(population: list[list[ShapeGene]], fitnesses: list[float], k: int) -> list[ShapeGene]:
    """Selección por torneo.

    Esta función corresponde a la fase de **selección**.
    """

    indices = random.sample(range(len(population)), k=k)
    best_idx = max(indices, key=lambda i: fitnesses[i])
    return population[best_idx]


def one_point_crossover(a: list[ShapeGene], b: list[ShapeGene]) -> tuple[list[ShapeGene], list[ShapeGene]]:
    """Cruce de un punto.

    Esta función corresponde a la fase de **cruce**.
    """

    if len(a) != len(b):
        raise ValueError("Parents must have same length")

    if len(a) < 2:
        return a[:], b[:]

    cut = random.randint(1, len(a) - 1)
    c1 = a[:cut] + b[cut:]
    c2 = b[:cut] + a[cut:]
    return c1, c2


def _mutate_gene(g: ShapeGene) -> ShapeGene:
    # Con distintas probabilidades, mutamos atributos de la forma.
    kind = g.kind

    x = g.x
    y = g.y
    w = g.w
    h = g.h
    r = g.r
    color = g.color
    alpha = g.alpha

    if random.random() < 0.10:
        kind = "rect" if kind == "circle" else "circle"
        # Ajuste de campos dependientes.
        if kind == "rect":
            w = random.uniform(0.05, 0.7)
            h = random.uniform(0.05, 0.7)
            r = None
        else:
            r = random.uniform(0.03, 0.5)
            w = None
            h = None

    if random.random() < 0.35:
        x = min(1.0, max(0.0, x + random.uniform(-0.15, 0.15)))
    if random.random() < 0.35:
        y = min(1.0, max(0.0, y + random.uniform(-0.15, 0.15)))

    if kind == "rect":
        if random.random() < 0.30:
            w = float(min(0.95, max(0.02, (w or 0.2) + random.uniform(-0.2, 0.2))))
        if random.random() < 0.30:
            h = float(min(0.95, max(0.02, (h or 0.2) + random.uniform(-0.2, 0.2))))
        r = None
    else:
        if random.random() < 0.35:
            r = float(min(0.85, max(0.01, (r or 0.1) + random.uniform(-0.15, 0.15))))
        w = None
        h = None

    if random.random() < 0.35:
        color = _rand_color()

    if random.random() < 0.35:
        alpha = float(min(1.0, max(0.02, alpha + random.uniform(-0.25, 0.25))))

    return ShapeGene(kind=kind, x=x, y=y, w=w, h=h, r=r, color=color, alpha=alpha)


def mutate(individual: list[ShapeGene], config: GAConfig) -> list[ShapeGene]:
    """Mutación.

    Recorre los genes y con probabilidad `mutation_rate` aplica un cambio al gen.
    Esta función corresponde a la fase de **mutación**.
    """

    out: list[ShapeGene] = []
    for g in individual:
        if random.random() < config.mutation_rate:
            # 80% mutación sobre el gen, 20% reemplazo total por gen aleatorio.
            if random.random() < 0.8:
                out.append(_mutate_gene(g))
            else:
                out.append(random_gene())
        else:
            out.append(g)
    return out


def run_genetic_algorithm(target_rgb: Image.Image, config: GAConfig) -> dict:
    """Ejecuta el algoritmo genético completo."""

    if config.random_seed is not None:
        random.seed(config.random_seed)

    # 1) Población inicial
    population = [create_individual(config) for _ in range(config.population_size)]

    best_history: list[float] = []
    avg_history: list[float] = []

    best_individual: list[ShapeGene] | None = None
    best_fit = float("-inf")
    best_render: Image.Image | None = None

    for _gen in range(config.generations):
        # 2) Evaluación
        renders = [render_individual(ind, config.width, config.height) for ind in population]
        fits = [fitness(img, target_rgb) for img in renders]

        gen_best = max(fits)
        gen_avg = sum(fits) / len(fits)
        best_history.append(float(gen_best))
        avg_history.append(float(gen_avg))

        if gen_best > best_fit:
            best_fit = float(gen_best)
            idx_best = max(range(len(population)), key=lambda i: fits[i])
            best_individual = population[idx_best][:]
            best_render = renders[idx_best]

        # 3) Selección + 4) Cruce + 5) Mutación
        next_population: list[list[ShapeGene]] = []

        # Elitismo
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

            child1 = mutate(child1, config)
            child2 = mutate(child2, config)

            next_population.append(child1)
            if len(next_population) < config.population_size:
                next_population.append(child2)

        population = next_population

    if best_individual is None:
        best_individual = population[0]
        best_render = render_individual(best_individual, config.width, config.height)
        best_fit = float(fitness(best_render, target_rgb))

    if best_render is None:
        best_render = render_individual(best_individual, config.width, config.height)

    return {
        "best_individual": best_individual,
        "best_render": best_render,
        "best_fitness": best_fit,
        "fitness_history": {"best": best_history, "avg": avg_history},
    }
