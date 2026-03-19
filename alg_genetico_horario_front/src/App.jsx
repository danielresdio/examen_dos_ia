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

const defaultSubjects = [
  { id: 0, name: 'Materia 1', difficulty: 4, importance: 5 },
  { id: 1, name: 'Materia 2', difficulty: 3, importance: 4 },
  { id: 2, name: 'Materia 3', difficulty: 5, importance: 5 },
  { id: 3, name: 'Materia 4', difficulty: 2, importance: 3 },
  { id: 4, name: 'Materia 5', difficulty: 4, importance: 4 },
  { id: 5, name: 'Materia 6', difficulty: 3, importance: 3 }
]

export default function App() {
  const [subjects, setSubjects] = useState(defaultSubjects)

  const [populationSize, setPopulationSize] = useState(80)
  const [generations, setGenerations] = useState(120)
  const [crossoverRate, setCrossoverRate] = useState(0.9)
  const [mutationRate, setMutationRate] = useState(0.08)
  const [elitism, setElitism] = useState(2)
  const [tournamentK, setTournamentK] = useState(3)
  const [allowFreeBlocks, setAllowFreeBlocks] = useState(true)

  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [result, setResult] = useState(null)

  const canRun = subjects.length > 0

  const fitnessChart = useMemo(() => {
    if (!result?.fitness_history) return null
    const best = result.fitness_history.best || []
    const avg = result.fitness_history.avg || []

    return {
      labels: best.map((_, i) => `${i + 1}`),
      datasets: [
        {
          label: 'Mejor fitness',
          data: best,
          borderColor: '#6a5cff',
          backgroundColor: 'rgba(106, 92, 255, 0.15)',
          tension: 0.25
        },
        {
          label: 'Promedio fitness',
          data: avg,
          borderColor: '#2dd4bf',
          backgroundColor: 'rgba(45, 212, 191, 0.12)',
          tension: 0.25
        }
      ]
    }
  }, [result])

  const chromosomeChart = useMemo(() => {
    if (!result?.blocks_by_subject) return null
    const labels = Object.keys(result.blocks_by_subject)
    const values = Object.values(result.blocks_by_subject)

    return {
      labels,
      datasets: [
        {
          label: 'Bloques asignados',
          data: values,
          backgroundColor: 'rgba(106, 92, 255, 0.35)',
          borderColor: '#6a5cff',
          borderWidth: 1
        }
      ]
    }
  }, [result])

  const onSubjectChange = (idx, key, value) => {
    setSubjects((prev) => {
      const next = prev.map((s) => ({ ...s }))
      next[idx][key] = value
      return next
    })
  }

  const run = async () => {
    setLoading(true)
    setError(null)
    setResult(null)

    try {
      const payload = {
        subjects: subjects.map((s) => ({
          id: Number(s.id),
          name: String(s.name),
          difficulty: Number(s.difficulty),
          importance: Number(s.importance)
        })),
        params: {
          population_size: Number(populationSize),
          generations: Number(generations),
          crossover_rate: Number(crossoverRate),
          mutation_rate: Number(mutationRate),
          elitism: Number(elitism),
          tournament_k: Number(tournamentK),
          random_seed: null
        },
        allow_free_blocks: Boolean(allowFreeBlocks)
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

  return (
    <div className="container">
      <div className="header">
        <h1>Algoritmo Genético - Optimización de Horario de Estudio</h1>
        <div className="sub">Backend: {API_BASE_URL}</div>
      </div>

      <div className="grid">
        <div className="card">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 12 }}>
            <div>
              <div className="badge">Entrada</div>
              <div className="muted" style={{ fontSize: 12, marginTop: 6 }}>
                Define materias y parámetros del algoritmo genético.
              </div>
            </div>
          </div>

          <div style={{ marginTop: 14 }}>
            <div className="badge">Materias (6)</div>
            <div style={{ marginTop: 10, display: 'grid', gap: 10 }}>
              {subjects.map((s, idx) => (
                <div key={s.id} className="card" style={{ padding: 12, background: '#0e152b' }}>
                  <div style={{ fontWeight: 700, fontSize: 13, marginBottom: 10 }}>
                    Materia {idx + 1}
                  </div>
                  <div style={{ display: 'grid', gap: 10 }}>
                    <div>
                      <label>Nombre</label>
                      <input value={s.name} onChange={(e) => onSubjectChange(idx, 'name', e.target.value)} />
                    </div>
                    <div className="row">
                      <div>
                        <label>Dificultad (1-5)</label>
                        <input
                          type="number"
                          min={1}
                          max={5}
                          value={s.difficulty}
                          onChange={(e) => onSubjectChange(idx, 'difficulty', e.target.value)}
                        />
                      </div>
                      <div>
                        <label>Importancia (1-5)</label>
                        <input
                          type="number"
                          min={1}
                          max={5}
                          value={s.importance}
                          onChange={(e) => onSubjectChange(idx, 'importance', e.target.value)}
                        />
                      </div>
                    </div>
                  </div>
                </div>
              ))}
            </div>

            <div style={{ marginTop: 14 }}>
              <div className="badge">Parámetros del GA</div>
              <div style={{ marginTop: 10, display: 'grid', gap: 10 }}>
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
                  <label>Permitir bloques libres</label>
                  <select value={allowFreeBlocks ? 'yes' : 'no'} onChange={(e) => setAllowFreeBlocks(e.target.value === 'yes')}>
                    <option value="yes">Sí</option>
                    <option value="no">No</option>
                  </select>
                </div>
              </div>

              <div style={{ marginTop: 14 }}>
                <button onClick={run} disabled={!canRun || loading}>
                  {loading ? 'Ejecutando...' : 'Generar horario'}
                </button>
                {error ? <div className="error" style={{ marginTop: 10 }}>{error}</div> : null}
              </div>
            </div>
          </div>
        </div>

        <div className="card">
          <div className="badge">Resultados</div>

          {!result ? (
            <div className="muted" style={{ marginTop: 10 }}>
              Ejecuta el algoritmo para ver la mejor solución.
            </div>
          ) : (
            <div style={{ marginTop: 10, display: 'grid', gap: 16 }}>
              <div>
                <div style={{ display: 'flex', gap: 10, alignItems: 'center' }}>
                  <div className="badge">Mejor fitness</div>
                  <div style={{ fontWeight: 800 }}>{Number(result.best_fitness).toFixed(2)}</div>
                </div>
              </div>

              <div>
                <div className="badge">Horario semanal</div>
                <div style={{ marginTop: 10, overflowX: 'auto' }}>
                  <table className="table">
                    <thead>
                      <tr>
                        <th>Día</th>
                        <th>Bloque 1</th>
                        <th>Bloque 2</th>
                        <th>Bloque 3</th>
                      </tr>
                    </thead>
                    <tbody>
                      {Object.entries(result.schedule).map(([day, blocks]) => (
                        <tr key={day}>
                          <td style={{ fontWeight: 700 }}>{day}</td>
                          {blocks.map((b, i) => (
                            <td key={i}>{b}</td>
                          ))}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>

              <div>
                <div className="badge">Estructura del cromosoma (bloques por materia)</div>
                {chromosomeChart ? (
                  <div style={{ marginTop: 10 }}>
                    <Bar
                      data={chromosomeChart}
                      options={{
                        responsive: true,
                        plugins: { legend: { display: false } },
                        scales: {
                          y: { beginAtZero: true, ticks: { stepSize: 1 } }
                        }
                      }}
                    />
                  </div>
                ) : null}
              </div>

              <div>
                <div className="badge">Evolución del fitness</div>
                {fitnessChart ? (
                  <div style={{ marginTop: 10 }}>
                    <Line
                      data={fitnessChart}
                      options={{
                        responsive: true,
                        plugins: { legend: { position: 'bottom' } }
                      }}
                    />
                  </div>
                ) : null}
              </div>

              <div>
                <div className="badge">Cromosoma crudo (15 genes)</div>
                <div className="muted" style={{ marginTop: 8, fontFamily: 'ui-monospace, SFMono-Regular, Menlo, monospace' }}>
                  {JSON.stringify(result.chromosome_raw)}
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
