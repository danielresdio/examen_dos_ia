# alg_genetico_horario_back

Backend (API) en Python para ejecutar un algoritmo genético que optimiza un horario de estudio semanal.

## Requisitos

- Python 3.10+ (recomendado)

## Instalación

1) Crear y activar entorno virtual (opcional pero recomendado)

En Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2) Instalar dependencias

```powershell
pip install -r requirements.txt
```

## Ejecución

```powershell
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

La API quedará en:

- http://localhost:8000
- Documentación Swagger: http://localhost:8000/docs

## Endpoint

- `POST /run`

Recibe la definición de materias y parámetros del GA y retorna la mejor solución, el historial de fitness y datos para graficar la estructura del cromosoma.
