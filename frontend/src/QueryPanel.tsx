import { useState, type FormEvent } from "react";
import {
  fetchQuery,
  fetchSource,
  type FeedbackSource,
  type QueryResult,
} from "./queryApi";

type Props = {
  organizationId: number;
  token: string;
};

function errorMessage(error: unknown) {
  return error instanceof Error ? error.message : "No se pudo completar la consulta.";
}

export function QueryPanel({ organizationId, token }: Props) {
  const [result, setResult] = useState<QueryResult | null>(null);
  const [sources, setSources] = useState<Record<number, FeedbackSource>>({});
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const question = String(new FormData(event.currentTarget).get("question")).trim();

    setError("");
    setResult(null);
    setSources({});

    if (!organizationId || !token) {
      setError("Ingresa el ID de organización y el token de acceso.");
      return;
    }

    setLoading(true);
    try {
      setResult(await fetchQuery(organizationId, token, question));
    } catch (error) {
      setError(errorMessage(error));
    } finally {
      setLoading(false);
    }
  }

  async function openSource(feedbackId: number) {
    setError("");
    try {
      const source = await fetchSource(organizationId, feedbackId, token);
      setSources((current) => ({ ...current, [feedbackId]: source }));
    } catch (error) {
      setError(errorMessage(error));
    }
  }

  return (
    <section aria-labelledby="query-title" className="query">
      <h2 id="query-title">Preguntar a los comentarios</h2>
      <form onSubmit={handleSubmit}>
        <label>
          Pregunta
          <input
            name="question"
            type="search"
            maxLength={500}
            placeholder="¿Qué dicen del soporte?"
            required
          />
        </label>
        <button type="submit" disabled={loading}>
          {loading ? "Buscando…" : "Buscar evidencia"}
        </button>
      </form>

      {error && <p role="alert">{error}</p>}
      {result && (
        <div aria-live="polite">
          {result.insufficient_evidence ? (
            <p className="no-evidence">
              No hay evidencia suficiente: ningún comentario respalda una
              respuesta a «{result.question}».
            </p>
          ) : (
            <ol className="citations">
              {result.citations.map((citation) => {
                const source = sources[citation.feedback_id];
                return (
                  <li key={citation.feedback_id}>
                    <blockquote>{citation.quote}</blockquote>
                    <p>
                      {citation.external_id} · {citation.submitted_on} ·{" "}
                      {citation.channel}
                    </p>
                    {source ? (
                      <dl>
                        <dt>Fuente verificada</dt>
                        <dd>{source.comment}</dd>
                        <dt>Puntuación</dt>
                        <dd>{source.rating ?? "Sin puntuación"}</dd>
                      </dl>
                    ) : (
                      <button
                        type="button"
                        onClick={() => openSource(citation.feedback_id)}
                      >
                        Ver fuente
                      </button>
                    )}
                  </li>
                );
              })}
            </ol>
          )}
        </div>
      )}
    </section>
  );
}
