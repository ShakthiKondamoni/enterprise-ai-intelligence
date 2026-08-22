import type { Process } from "../types/process";

interface ProcessSelectorProps {
  processes: Process[];
  selectedProcessId: number | null;
  onChange: (id: number) => void;
}

export default function ProcessSelector({
  processes,
  selectedProcessId,
  onChange,
}: ProcessSelectorProps) {
  return (
    <section className="process-selector">
      <div>
        <p className="process-selector-label">Business Process</p>
        <p className="process-selector-description">
          Select a process to analyze
        </p>
      </div>

      <select
        aria-label="Select business process"
        value={selectedProcessId ?? ""}
        onChange={(event) => onChange(Number(event.target.value))}
        disabled={processes.length === 0}
      >
        {processes.length === 0 ? (
          <option value="">No processes available</option>
        ) : (
          processes.map((process) => (
            <option key={process.id} value={process.id}>
              {process.name}
            </option>
          ))
        )}
      </select>
    </section>
  );
}
