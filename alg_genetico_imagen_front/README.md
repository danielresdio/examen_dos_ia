# alg_genetico_imagen_front

Frontend en React para enviar una **imagen objetivo** al backend y visualizar la imagen aproximada generada por un algoritmo genético basado en **formas geométricas**.

## Requisitos

- Node.js 18+ (recomendado)

## Instalación

Desde la carpeta `alg_genetico_imagen_front/`:

```powershell
npm install
```

## Ejecución

> Nota: este frontend usa el puerto **5174** para no interferir con el frontend del horario.

```powershell
npm run dev
```

- App: http://localhost:5174

## Configuración del backend

Este frontend consume el backend desde:

- `http://localhost:8001`

Si cambias el puerto/host del backend, ajusta `src/config.js`.
