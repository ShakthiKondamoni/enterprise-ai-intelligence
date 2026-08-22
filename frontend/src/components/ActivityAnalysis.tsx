import type { ActivityOpportunity } from "../types/analysis";

interface ActivityAnalysisProps {
  activities: ActivityOpportunity[];
}

function getAutomationClass(level: string) {
  switch (level.toLowerCase()) {
    case "high":
      return "automation-high";
    case "medium":
      return "automation-medium";
    case "low":
      return "automation-low";
    default:
      return "";
  }
}

function getRiskClass(risk: string) {
  const value = risk.toLowerCase();

  if (value.includes("high")) return "risk-high";
  if (value.includes("medium")) return "risk-medium";
  if (value.includes("low")) return "risk-low";

  return "";
}

export default function ActivityAnalysis({
  activities,
}: ActivityAnalysisProps) {
  return (
    <section className="analysis-section">
      <div className="section-header">
        <div>
          <p className="section-eyebrow">PROCESS TRANSFORMATION</p>
          <h2>Activity Analysis</h2>
          <p className="section-description">
            AI opportunities and workforce implications across each business
            activity.
          </p>
        </div>

        <div className="activity-count">
          {activities.length} activities
        </div>
      </div>

      <div className="activity-list">
        {activities.map((item) => (
          <article
            className="activity-card"
            key={item.activity_id}
          >
            <div className="activity-card-header">
              <div className="activity-title">
                <span className="activity-number">
                  {String(item.activity_id).padStart(2, "0")}
                </span>

                <div>
                  <p className="activity-label">BUSINESS ACTIVITY</p>
                  <h3>{item.activity}</h3>
                </div>
              </div>

              <div className="activity-badges">
                <span
                  className={`automation-badge ${getAutomationClass(
                    item.automation_potential,
                  )}`}
                >
                  {item.automation_potential} automation
                </span>

                <span
                  className={`risk-badge ${getRiskClass(item.risk)}`}
                >
                  {item.risk}
                </span>
              </div>
            </div>

            <div className="activity-grid">
              <div className="activity-detail">
                <span>AI CAPABILITY</span>
                <p>{item.ai_capability}</p>
              </div>

              <div className="activity-detail">
                <span>HUMAN INVOLVEMENT</span>
                <p>{item.human_involvement}</p>
              </div>

              <div className="activity-detail">
                <span>BUSINESS BENEFIT</span>
                <p>{item.business_benefit}</p>
              </div>

              <div className="activity-detail">
                <span>ROLE IMPACT</span>
                <p>{item.role_impact}</p>
              </div>
            </div>

            <div className="activity-footer">
              <div>
                <span className="footer-label">SKILL IMPACT</span>

                <div className="skill-tags">
                  {item.skill_impact.map((skill) => (
                    <span
                      className="skill-tag"
                      key={skill}
                    >
                      {skill}
                    </span>
                  ))}
                </div>
              </div>
            </div>
          </article>
        ))}
      </div>
    </section>
  );
}