import type { SkillGap } from "../types/analysis";

interface Props {
  gaps: SkillGap[];
}

export default function SkillGapAnalysis({ gaps }: Props) {
  return (
    <section className="section">
      <div className="section-heading">
        <div>
          <p className="section-kicker">Skill Intelligence</p>
          <h2 className="section-title">Current → future skill gaps</h2>
        </div>
        <span className="count-pill">{gaps.length} roles</span>
      </div>

      <div className="skill-gap-grid">
        {gaps.map((gap) => (
          <article className="skill-gap-card" key={gap.role_id}>
            <div className="role-header">
              <div>
                <p className="role-id">ROLE {gap.role_id}</p>
                <h3 className="role-name">{gap.role}</h3>
              </div>
              <span className="gap-count">
                {gap.skill_gaps.length} gaps
              </span>
            </div>

            <SkillList title="Current skills" values={gap.current_skills} />
            <SkillList
              title="Required future skills"
              values={gap.required_future_skills}
            />
            <SkillList title="Skill gaps" values={gap.skill_gaps} />
          </article>
        ))}
      </div>
    </section>
  );
}

function SkillList({
  title,
  values,
}: {
  title: string;
  values: string[];
}) {
  return (
    <div className="skill-list">
      <h4>{title}</h4>
      {values.length ? (
        <div className="tag-list">
          {values.map((value, index) => (
            <span className="skill-tag" key={`${value}-${index}`}>
              {value}
            </span>
          ))}
        </div>
      ) : (
        <p className="muted">None identified</p>
      )}
    </div>
  );
}
