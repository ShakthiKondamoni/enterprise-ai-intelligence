import type { RoleSummary } from "../types/analysis";

interface WorkforceImpactProps {
  roles: RoleSummary[];
}

function impactClass(impact: string) {
  const normalized = impact.toLowerCase();
  if (normalized === "high") return "impact-high";
  if (normalized === "low") return "impact-low";
  return "impact-medium";
}

export default function WorkforceImpact({
  roles,
}: WorkforceImpactProps) {
  return (
    <section className="section">
      <div className="section-heading">
        <div>
          <p className="section-kicker">Workforce Impact</p>
          <h2 className="section-title">Role transformation</h2>
          <p className="section-description">
            How AI changes responsibilities and the skills employees need.
          </p>
        </div>
        <span className="count-pill">{roles.length} roles</span>
      </div>

      {roles.length === 0 ? (
        <p className="muted">No workforce impact has been identified.</p>
      ) : (
        <div className="workforce-list">
          {roles.map((role) => (
            <article className="role-card" key={role.role_id}>
              <div className="role-header">
                <div>
                  <p className="role-id">ROLE {role.role_id}</p>
                  <h3 className="role-name">{role.role}</h3>
                </div>

                <span
                  className={`impact-badge ${impactClass(role.impact)}`}
                >
                  {role.impact} impact
                </span>
              </div>

              <div className="role-content">
                <RoleColumn
                  title="Skill Gaps"
                  values={role.skill_gaps}
                  empty="No skill gaps identified"
                />
                <RoleColumn
                  title="Reskilling Recommendations"
                  values={role.recommendations}
                  empty="No recommendations"
                />
              </div>
            </article>
          ))}
        </div>
      )}
    </section>
  );
}

function RoleColumn({
  title,
  values,
  empty,
}: {
  title: string;
  values: string[];
  empty: string;
}) {
  return (
    <div className="role-column">
      <h4>{title}</h4>
      {values.length ? (
        <ul>
          {values.map((value, index) => (
            <li key={`${value}-${index}`}>{value}</li>
          ))}
        </ul>
      ) : (
        <p className="muted">{empty}</p>
      )}
    </div>
  );
}
