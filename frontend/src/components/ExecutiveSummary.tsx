interface ExecutiveSummaryProps {
  summary: string;
}

export default function ExecutiveSummary({
  summary,
}: ExecutiveSummaryProps) {
  return (
    <section className="executive-summary">
      <p className="section-kicker">Executive Summary</p>
      <h2>Transformation assessment</h2>
      <p>{summary}</p>
    </section>
  );
}
