import React, { useMemo, useState } from 'react'
import { Line, Bar } from 'react-chartjs-2'
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  Title,
  Tooltip,
  Legend
} from 'chart.js'

import { API_BASE_URL } from './config.js'

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  Title,
  Tooltip,
  Legend
)

function fileToBase64(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader()
    reader.onerror = () => reject(new Error('No fue posible leer el archivo.'))
    reader.onload = () => {
      const res = String(reader.result || '')
      // reader.result viene como data URL: data:image/png;base64,XXXX
      const parts = res.split(',')
      if (parts.length < 2) return reject(new Error('Formato base64 inválido.'))
      resolve(parts[1])
    }
    reader.readAsDataURL(file)
  })
}

export default function App() {
  const [targetFile, setTargetFile] = useState(null)
  const [targetPreviewUrl, setTargetPreviewUrl] = useState(null)

  const [populationSize, setPopulationSize] = useState(60)
  const [generations, setGenerations] = useState(200)
  const [crossoverRate, setCrossoverRate] = useState(0.9)
  const [mutationRate, setMutationRate] = useState(0.12)
  const [elitism, setElitism] = useState(2)
  const [tournamentK, setTournamentK] = useState(3)
  const [numShapes, setNumShapes] = useState(30)

  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [result, setResult] = useState(null)

  const canRun = Boolean(targetFile)

  const onPickFile = (file) => {
    setTargetFile(file)
    setResult(null)
    setError(null)

    if (!file) {
      setTargetPreviewUrl(null)
      return
    }

    const url = URL.createObjectURL(file)
    setTargetPreviewUrl(url)
  }

  const fitnessChart = useMemo(() => {
    if (!result?.fitness_history) return null
    const best = result.fitness_history.best || []
    const avg = result.fitness_history.avg || []

    return {
      labels: best.map((_, i) => `${i + 1}`),
      datasets: [
        {
          label: 'Mejor fitness (−MSE)',
          data: best,
          borderColor: '#22c55e',
          backgroundColor: 'rgba(34, 197, 94, 0.15)',
          tension: 0.25
        },
        {
          label: 'Promedio fitness',
          data: avg,
          borderColor: '#60a5fa',
          backgroundColor: 'rgba(96, 165, 250, 0.12)',
          tension: 0.25
        }
      ]
    }
  }, [result])

  const chromosomeChart = useMemo(() => {
    if (!result?.chromosome_structure) return null
    const shapes = result.chromosome_structure

    const rectCount = shapes.filter((s) => s.kind === 'rect').length
    const circleCount = shapes.filter((s) => s.kind === 'circle').length

    return {
      labels: ['Rectángulos', 'Círculos'],
      datasets: [
        {
          label: 'Cantidad de genes por tipo',
          data: [rectCount, circleCount],
          backgroundColor: ['rgba(96, 165, 250, 0.35)', 'rgba(34, 197, 94, 0.35)'],
          borderColor: ['#60a5fa', '#22c55e'],
          borderWidth: 1
        }
      ]
    }
  }, [result])

  const run = async () => {
    setLoading(true)
    setError(null)
    setResult(null)

    try {
      if (!targetFile) throw new Error('Debes seleccionar una imagen objetivo.')

      const base64 = await fileToBase64(targetFile)

      const payload = {
        target_image_base64: base64,
        width: 32,
        height: 32,
        num_shapes: Number(numShapes),
        params: {
          population_size: Number(populationSize),
          generations: Number(generations),
          crossover_rate: Number(crossoverRate),
          mutation_rate: Number(mutationRate),
          elitism: Number(elitism),
          tournament_k: Number(tournamentK),
          random_seed: null
        }
      }

      const res = await fetch(`${API_BASE_URL}/run`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      })

      if (!res.ok) {
        const msg = await res.text()
        throw new Error(msg || `HTTP ${res.status}`)
      }

      const data = await res.json()
      setResult(data)
    } catch (e) {
      setError(e?.message || String(e))
    } finally {
      setLoading(false)
    }
  }

  const generatedDataUrl = result?.best_image_base64
    ? `data:image/png;base64,${result.best_image_base64}`
    : null

  return (
    <div className="container">
      <div className="header">
        <h1>Algoritmo Genético - Aproximación de Imagen (32x32 RGB)</h1>
        <div className="sub">Backend: {API_BASE_URL}</div>
      </div>

      <div className="grid">
        <div className="card">
          <div className="badge">Entrada</div>
          <div className="muted" style={{ fontSize: 12, marginTop: 6 }}>
            Sube una imagen objetivo. El backend la redimensiona a 32x32 y usa un cromosoma compuesto por formas.
          </div>

          <div style={{ marginTop: 12, display: 'grid', gap: 10 }}>
            <div>
              <label>Imagen objetivo (PNG/JPG)</label>
              <input
                type="file"
                accept="image/png,image/jpeg"
                onChange={(e) => onPickFile(e.target.files?.[0] || null)}
              />
            </div>

            <div className="badge">Parámetros del GA</div>
            <div className="row">
              <div>
                <label>Población</label>
                <input type="number" min={10} value={populationSize} onChange={(e) => setPopulationSize(e.target.value)} />
              </div>
              <div>
                <label>Generaciones</label>
                <input type="number" min={1} value={generations} onChange={(e) => setGenerations(e.target.value)} />
              </div>
            </div>
            <div className="row">
              <div>
                <label>Prob. cruce (0-1)</label>
                <input
                  type="number"
                  step="0.01"
                  min={0}
                  max={1}
                  value={crossoverRate}
                  onChange={(e) => setCrossoverRate(e.target.value)}
                />
              </div>
              <div>
                <label>Prob. mutación (0-1)</label>
                <input
                  type="number"
                  step="0.01"
                  min={0}
                  max={1}
                  value={mutationRate}
                  onChange={(e) => setMutationRate(e.target.value)}
                />
              </div>
            </div>
            <div className="row">
              <div>
                <label>Elitismo</label>
                <input type="number" min={0} value={elitism} onChange={(e) => setElitism(e.target.value)} />
              </div>
              <div>
                <label>Torneo k</label>
                <input type="number" min={2} value={tournamentK} onChange={(e) => setTournamentK(e.target.value)} />
              </div>
            </div>
            <div>
              <label>Número de formas (genes)</label>
              <input type="number" min={1} value={numShapes} onChange={(e) => setNumShapes(e.target.value)} />
            </div>

            <button onClick={run} disabled={!canRun || loading}>
              {loading ? 'Ejecutando...' : 'Aproximar imagen'}
            </button>
            {error ? <div className="error">{error}</div> : null}
          </div>
        </div>

        <div className="card">
          <div className="badge">Resultados</div>

          {!result ? (
            <div className="muted" style={{ marginTop: 10 }}>
              Ejecuta el algoritmo para ver la imagen generada.
            </div>
          ) : (
            <div style={{ marginTop: 10, display: 'grid', gap: 16 }}>
              <div style={{ display: 'flex', gap: 10, alignItems: 'center' }}>
                <div className="badge">Mejor fitness</div>
                <div style={{ fontWeight: 800 }}>{Number(result.best_fitness).toFixed(2)}</div>
              </div>

              <div className="imgRow">
                <div className="imgWrap">
                  <div className="badge">Objetivo</div>
                  <div style={{ marginTop: 10 }}>
                    {targetPreviewUrl ? <img src={targetPreviewUrl} alt="target" /> : <div className="muted">Sin imagen</div>}
                  </div>
                </div>
                <div className="imgWrap">
                  <div className="badge">Generada (mejor)</div>
                  <div style={{ marginTop: 10 }}>
                    {generatedDataUrl ? <img src={generatedDataUrl} alt="generated" /> : <div className="muted">Sin imagen</div>}
                  </div>
                </div>
              </div>

              <div>
                <div className="badge">Evolución del fitness</div>
                {fitnessChart ? (
                  <div style={{ marginTop: 10 }}>
                    <Line data={fitnessChart} options={{ responsive: true, plugins: { legend: { position: 'bottom' } } }} />
                  </div>
                ) : null}
              </div>

              <div>
                <div className="badge">Estructura del cromosoma (tipos de forma)</div>
                {chromosomeChart ? (
                  <div style={{ marginTop: 10 }}>
                    <Bar
                      data={chromosomeChart}
                      options={{
                        responsive: true,
                        plugins: { legend: { display: false } },
                        scales: { y: { beginAtZero: true, ticks: { stepSize: 1 } } }
                      }}
                    />
                  </div>
                ) : null}
              </div>

              <div>
                <div className="badge">Genes (primeras 10 formas)</div>
                <div className="muted" style={{ marginTop: 10, overflowX: 'auto' }}>
                  <table className="table">
                    <thead>
                      <tr>
                        <th>#</th>
                        <th>Tipo</th>
                        <th>x</th>
                        <th>y</th>
                        <th>w</th>
                        <th>h</th>
                        <th>r</th>
                        <th>alpha</th>
                        <th>color</th>
                      </tr>
                    </thead>
                    <tbody>
                      {result.chromosome_structure.slice(0, 10).map((s) => (
                        <tr key={s.index}>
                          <td>{s.index}</td>
                          <td>{s.kind}</td>
                          <td>{Number(s.x).toFixed(2)}</td>
                          <td>{Number(s.y).toFixed(2)}</td>
                          <td>{s.w == null ? '-' : Number(s.w).toFixed(2)}</td>
                          <td>{s.h == null ? '-' : Number(s.h).toFixed(2)}</td>
                          <td>{s.r == null ? '-' : Number(s.r).toFixed(2)}</td>
                          <td>{Number(s.alpha).toFixed(2)}</td>
                          <td>[{s.color.join(', ')}]</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
