# alg_genetico_imagen_back

Backend (API) en Python para ejecutar un algoritmo genético que **aproxima una imagen objetivo** (32x32 RGB) usando un cromosoma compuesto por **formas geométricas**.

## Requisitos

- Python 3.10+ (recomendado)

## Instalación

En Windows PowerShell, desde la carpeta `alg_genetico_imagen_back/`:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Ejecución

> Nota: este backend usa el puerto **8001** para no interferir con el backend del horario.

```powershell
uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
```

- API: http://localhost:8001
- Swagger: http://localhost:8001/docs

## Endpoint

- `POST /run`

Recibe una imagen objetivo (base64) y parámetros del GA; retorna la mejor imagen generada (base64), historial de fitness y la estructura del cromosoma (lista de formas).
