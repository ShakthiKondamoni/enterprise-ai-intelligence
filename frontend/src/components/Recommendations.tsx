import type { Recommendation } from "../types/analysis";

interface Props {
  recommendations: Recommendation[];
}

export default function Recommendations({ recommendations }: Props) {
  return (
    <section className="section">
      <div className="section-heading">
        <div>
          <p className="section-kicker">Reskilling</p>
          <h2 className="section-title">Recommended learning actions</h2>
        </div>
        <span className="count-pill">
          {recommendations.length} recommendations
        </span>
      </div>

      {recommendations.length === 0 ? (
        <p className="muted">No reskilling recommendations found.</p>
      ) : (
        <div className="recommendation-list">
          {recommendations.map((item, index) => (
            <article
              className="recommendation-card"
              key={`${item.role_id}-${item.skill}-${index}`}
            >
              <div className="recommendation-top">
                <div>
                  <p className="role-id">{item.role}</p>
                  <h3>{item.recommendation}</h3>
                </div>
                <span
                  className={`priority-badge priority-${item.priority.toLowerCase()}`}
                >
                  {item.priority} priority
                </span>
              </div>

              <p className="recommendation-skill">
                Target skill: <strong>{item.skill}</strong>
              </p>

              <p className="recommendation-reason">{item.reason}</p>
            </article>
          ))}
        </div>
      )}
    </section>
  );
}
