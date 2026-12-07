import { useState, type FormEvent } from "react";
import { fetchDashboard, type DashboardComparison } from "./dashboardApi";
import { QueryPanel } from "./QueryPanel";
import "./App.css";

const topicLabels = {
  delivery: "Entrega",
  support: "Soporte",
  product: "Producto",
  pending_review: "Pendiente de revisión",
  unclassified: "Sin clasificar",
};

const topics = Object.keys(topicLabels) as (keyof typeof topicLabels)[];
const numberFormat = new Intl.NumberFormat("es-CO", {
  maximumFractionDigits: 1,
});

function formatMetric(value: number | null, unit = "") {
  return value === null ? "—" : `${numberFormat.format(value)}${unit}`;
}

function App() {
  const [comparison, setComparison] = useState<DashboardComparison | null>(
    null,
  );
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  // Shared by the dashboard and the query panel, so the analyst signs in once.
  const [organizationId, setOrganizationId] = useState("");
  const [token, setToken] = useState("");

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const data = new FormData(event.currentTarget);
    const dates = {
      first_start: String(data.get("first_start")),
      first_end: String(data.get("first_end")),
      second_start: String(data.get("second_start")),
      second_end: String(data.get("second_end")),
    };

    setError("");
    setComparison(null);

    if (!organizationId || !token.trim()) {
      setError("Ingresa el ID de organización y el token de acceso.");
      return;
    }

    if (
      dates.first_start > dates.first_end ||
      dates.second_start > dates.second_end
    ) {
      setError("La fecha de inicio debe ser anterior o igual a la de fin.");
      return;
    }

    setLoading(true);
    try {
      const result = await fetchDashboard(
        Number(organizationId),
        token.trim(),
        dates,
      );
      setComparison(result);
    } catch (error) {
      setError(
        error instanceof Error
          ? error.message
          : "No se pudo completar la consulta.",
      );
    } finally {
      setLoading(false);
    }
  }
  return (
    <main className="dashboard">
      <header>
        <p>Enterprise AI Feedback Intelligence</p>
        <h1>Comparación de periodos</h1>
      </header>

      <fieldset className="access">
        <legend>Acceso a la demo</legend>
        <label>
          ID de organización
          <input
            type="number"
            min={1}
            max={2147483647}
            value={organizationId}
            onChange={(event) => setOrganizationId(event.target.value)}
          />
        </label>
        <label>
          Token de acceso
          <input
            type="password"
            autoComplete="off"
            value={token}
            onChange={(event) => setToken(event.target.value)}
          />
        </label>
      </fieldset>

      <form onSubmit={handleSubmit}>
        <section aria-label="Periodos de comparación" className="periods">
          <fieldset>
            <legend>Primer periodo</legend>
            <label>
              Fecha de inicio <input name="first_start" type="date" required />
            </label>
            <label>
              Fecha de fin <input name="first_end" type="date" required />
            </label>
          </fieldset>
          <fieldset>
            <legend>Segundo periodo</legend>
            <label>
              Fecha de inicio <input name="second_start" type="date" required />
            </label>
            <label>
              Fecha de fin <input name="second_end" type="date" required />
            </label>
          </fieldset>
        </section>

        <button type="submit" disabled={loading}>
          {loading ? "Consultando…" : "Comparar periodos"}
        </button>
      </form>

      {error && <p role="alert">{error}</p>}
      {comparison && (
        <section aria-live="polite">
          <h2>Resultados</h2>
          <p>Primer periodo: {comparison.first.total} comentarios</p>
          <p>Segundo periodo: {comparison.second.total} comentarios</p>
          <p>
            Puntuación promedio: {formatMetric(comparison.first.average_rating)}{" "}
            en el primer periodo y{" "}
            {formatMetric(comparison.second.average_rating)} en el segundo.
          </p>
          {comparison.change_percentage_points === null && (
            <p>Sin datos en uno o ambos periodos. El cambio no se calcula.</p>
          )}
          <div className="results-table">
            <table>
              <caption>Distribución de comentarios por tema</caption>
              <thead>
                <tr>
                  <th scope="col">Tema</th>
                  <th scope="col">Primer periodo</th>
                  <th scope="col">Segundo periodo</th>
                  <th scope="col">Cambio</th>
                </tr>
              </thead>
              <tbody>
                {topics.map((topic) => (
                  <tr key={topic}>
                    <th scope="row">{topicLabels[topic]}</th>
                    <td>
                      {comparison.first.topic_counts[topic]} (
                      {formatMetric(
                        comparison.first.topic_percentages[topic],
                        " %",
                      )}
                      )
                    </td>
                    <td>
                      {comparison.second.topic_counts[topic]} (
                      {formatMetric(
                        comparison.second.topic_percentages[topic],
                        " %",
                      )}
                      )
                    </td>
                    <td>
                      {formatMetric(
                        comparison.change_percentage_points?.[topic] ?? null,
                        " pp",
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}

      <QueryPanel organizationId={Number(organizationId)} token={token.trim()} />
    </main>
  );
}

export default App;
