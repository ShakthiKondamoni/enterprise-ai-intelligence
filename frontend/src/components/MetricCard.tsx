interface MetricCardProps {
  title: string;
  value: string | number;
  description: string;
}

export default function MetricCard({
  title,
  value,
  description,
}: MetricCardProps) {
  return (
    <article className="metric-card">
      <p className="metric-card-title">{title}</p>
      <p className="metric-card-value">{value}</p>
      <p className="metric-card-description">{description}</p>
    </article>
  );
}
