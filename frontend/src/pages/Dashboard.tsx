import { useCallback, useEffect, useMemo, useState } from "react";

import {
  getProcessActivities,
  getProcessSummary,
  getProcesses,
  getRecommendations,
  getSkillGaps,
  runProcessAnalysis,
} from "../services/api";

import type {
  ActivityAnalysisResponse,
  AnalysisSummary,
  Recommendation,
  SkillGap,
} from "../types/analysis";

import type { Process } from "../types/process";

import MetricCard from "../components/MetricCard";
import ExecutiveSummary from "../components/ExecutiveSummary";
import WorkforceImpact from "../components/WorkforceImpact";
import ActivityAnalysis from "../components/ActivityAnalysis";
import ProcessSelector from "../components/ProcessSelector";
import SkillGapAnalysis from "../components/SkillGapAnalysis";
import Recommendations from "../components/Recommendations";

export default function Dashboard() {
  const [processes, setProcesses] = useState<Process[]>([]);
  const [selectedProcessId, setSelectedProcessId] =
    useState<number | null>(null);

  const [summary, setSummary] =
    useState<AnalysisSummary | null>(null);

  const [activityAnalysis, setActivityAnalysis] =
    useState<ActivityAnalysisResponse | null>(null);

  const [skillGaps, setSkillGaps] = useState<SkillGap[]>([]);
  const [recommendations, setRecommendations] =
    useState<Recommendation[]>([]);

  const [loadingProcesses, setLoadingProcesses] = useState(true);
  const [loadingAnalysis, setLoadingAnalysis] = useState(false);

  const [error, setError] = useState<string | null>(null);

  const [isRunningAnalysis, setIsRunningAnalysis] =
    useState(false);

  const [analysisMessage, setAnalysisMessage] =
    useState<string | null>(null);

  const [analysisError, setAnalysisError] =
    useState<string | null>(null);

  // ==========================================================
  // LOAD PROCESSES
  // ==========================================================

  useEffect(() => {
    let cancelled = false;

    async function loadProcesses() {
      try {
        setLoadingProcesses(true);
        setError(null);

        const data = await getProcesses();

        if (cancelled) return;

        setProcesses(data);

        if (data.length > 0) {
          setSelectedProcessId(data[0].id);
        } else {
          setError("No business processes are available.");
        }
      } catch (err) {
        if (!cancelled) {
          setError(
            err instanceof Error
              ? err.message
              : "Failed to load business processes.",
          );
        }
      } finally {
        if (!cancelled) {
          setLoadingProcesses(false);
        }
      }
    }

    loadProcesses();

    return () => {
      cancelled = true;
    };
  }, []);

  // ==========================================================
  // LOAD ANALYSIS
  // ==========================================================

  const loadAnalysis = useCallback(async (processId: number) => {
    try {
      setLoadingAnalysis(true);
      setError(null);

      const results = await Promise.allSettled([
        getProcessSummary(processId),
        getProcessActivities(processId),
        getSkillGaps(processId),
        getRecommendations(processId),
      ]);

      const [
        summaryResult,
        activityResult,
        gapResult,
        recommendationResult,
      ] = results;

      if (summaryResult.status === "rejected") {
        throw summaryResult.reason;
      }

      if (activityResult.status === "rejected") {
        throw activityResult.reason;
      }

      const summaryData = summaryResult.value;
      const activityData = activityResult.value;

      setSummary(summaryData);
      setActivityAnalysis(activityData);

      // ------------------------------------------------------
      // Skill gaps
      // ------------------------------------------------------

      if (gapResult.status === "fulfilled") {
        setSkillGaps(
          gapResult.value.skill_gaps ?? [],
        );
      } else {
        setSkillGaps(
          summaryData.skill_gap_analysis ?? [],
        );
      }

      // ------------------------------------------------------
      // Recommendations
      // ------------------------------------------------------

      if (recommendationResult.status === "fulfilled") {
        setRecommendations(
          recommendationResult.value.recommendations ?? [],
        );
      } else {
        const fallback = summaryData.roles.flatMap(
          (role) =>
            role.recommendations.map(
              (recommendation) => ({
                role_id: role.role_id,
                role: role.role,
                skill:
                  role.skill_gaps[0] ??
                  "Future skill",
                priority:
                  role.impact === "High"
                    ? "High"
                    : "Medium",
                recommendation,
                reason:
                  "Recommended based on the role's identified workforce transformation needs.",
              }),
            ),
        );

        setRecommendations(fallback);
      }
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Failed to load process analysis.",
      );

      setSummary(null);
      setActivityAnalysis(null);
      setSkillGaps([]);
      setRecommendations([]);
    } finally {
      setLoadingAnalysis(false);
    }
  }, []);

  // ==========================================================
  // LOAD ANALYSIS WHEN PROCESS CHANGES
  // ==========================================================

  useEffect(() => {
    if (selectedProcessId === null) {
      return;
    }

    loadAnalysis(selectedProcessId);
  }, [selectedProcessId, loadAnalysis]);

  // ==========================================================
  // RUN AI ANALYSIS
  // ==========================================================

  const handleRunAnalysis = async () => {
    if (
      selectedProcessId === null ||
      isRunningAnalysis
    ) {
      return;
    }

    try {
      setIsRunningAnalysis(true);

      setAnalysisMessage(null);
      setAnalysisError(null);

      await runProcessAnalysis(
        selectedProcessId,
      );

      setAnalysisMessage(
        "AI analysis completed successfully.",
      );

      // Reload all dashboard data
      await loadAnalysis(
        selectedProcessId,
      );
    } catch (err) {
      console.error(
        "Failed to run AI analysis:",
        err,
      );

      setAnalysisError(
        err instanceof Error
          ? err.message
          : "Failed to run AI analysis.",
      );
    } finally {
      setIsRunningAnalysis(false);
    }
  };

  // ==========================================================
  // SELECTED PROCESS
  // ==========================================================

  const selectedProcess = useMemo(
    () =>
      processes.find(
        (process) =>
          process.id === selectedProcessId,
      ),
    [
      processes,
      selectedProcessId,
    ],
  );

  // ==========================================================
  // INITIAL LOADING
  // ==========================================================

  if (
    loadingProcesses &&
    !processes.length
  ) {
    return (
      <FullPageState
        message="Loading business processes..."
      />
    );
  }

  // ==========================================================
  // ERROR
  // ==========================================================

  if (error && !summary) {
    return (
      <FullPageError
        message={error}
      />
    );
  }

  // ==========================================================
  // ANALYSIS LOADING
  // ==========================================================

  if (
    !summary ||
    !activityAnalysis
  ) {
    return (
      <FullPageState
        message="Preparing AI analysis..."
      />
    );
  }

  // ==========================================================
  // DASHBOARD
  // ==========================================================

  return (
    <main className="dashboard">

      {/* ====================================================
          HEADER
      ==================================================== */}

      <header className="dashboard-header">

        <div>
          <p className="eyebrow">
            ENTERPRISE AI INTELLIGENCE
          </p>

          <h1>
            {summary.process_name}
          </h1>

          <p className="header-description">
            AI-powered workforce and process
            transformation analysis
          </p>
        </div>

        <span className="analysis-status">
          <span className="status-dot" />

          {isRunningAnalysis
            ? "AI Analysis Running"
            : "AI Analysis Complete"}
        </span>

      </header>

      {/* ====================================================
          PROCESS SELECTOR
      ==================================================== */}

      <ProcessSelector
        processes={processes}
        selectedProcessId={
          selectedProcessId
        }
        onChange={(processId) => {
          setAnalysisMessage(null);
          setAnalysisError(null);

          setSelectedProcessId(
            processId,
          );
        }}
      />

      {/* ====================================================
          PROCESS DESCRIPTION
      ==================================================== */}

      {selectedProcess?.description && (
        <div className="process-description">

          <span>
            PROCESS CONTEXT
          </span>

          <p>
            {selectedProcess.description}
          </p>

        </div>
      )}

      {/* ====================================================
          RUN AI ANALYSIS
      ==================================================== */}

      <div className="analysis-controls">

        <button
          type="button"
          className="run-analysis-button"
          onClick={handleRunAnalysis}
          disabled={
            isRunningAnalysis ||
            loadingAnalysis
          }
        >
          {isRunningAnalysis ? (
            <>
              <span className="button-spinner" />
              Analyzing...
            </>
          ) : (
            <>
              Run AI Analysis
            </>
          )}
        </button>

        {analysisMessage && (
          <div className="analysis-success">
            ✓ {analysisMessage}
          </div>
        )}

        {analysisError && (
          <div className="analysis-error">
            ⚠ {analysisError}
          </div>
        )}

      </div>

      {/* ====================================================
          REFRESHING
      ==================================================== */}

      {loadingAnalysis && (
        <div className="refreshing">
          Updating analysis for the selected
          process…
        </div>
      )}

      {/* ====================================================
          METRICS
      ==================================================== */}

      <section className="metrics-grid">

        <MetricCard
          title="Automation"
          value={
            summary.automation
              .overall_level
          }
          description={`${summary.automation.activities_analyzed} activities analyzed`}
        />

        <MetricCard
          title="Roles Affected"
          value={
            summary.workforce_impact
              .roles_affected
          }
          description={`${summary.workforce_impact.high_impact_roles} high impact`}
        />

        <MetricCard
          title="Skill Gaps"
          value={
            summary.skill_gaps
              .total_gaps
          }
          description={`${summary.skill_gaps.high_priority_gaps} high priority`}
        />

        <MetricCard
          title="Reskilling"
          value={
            summary.reskilling
              .recommendations
          }
          description="Learning recommendations"
        />

      </section>

      {/* ====================================================
          EXECUTIVE SUMMARY
      ==================================================== */}

      <ExecutiveSummary
        summary={
          summary.executive_summary
        }
      />

      {/* ====================================================
          ACTIVITY ANALYSIS
      ==================================================== */}

      <ActivityAnalysis
        activities={
          activityAnalysis.opportunities
        }
      />

      {/* ====================================================
          WORKFORCE IMPACT
      ==================================================== */}

      <WorkforceImpact
        roles={summary.roles}
      />

      {/* ====================================================
          SKILL GAPS
      ==================================================== */}

      <SkillGapAnalysis
        gaps={skillGaps}
      />

      {/* ====================================================
          RECOMMENDATIONS
      ==================================================== */}

      <Recommendations
        recommendations={
          recommendations
        }
      />

      {/* ====================================================
          FOOTER
      ==================================================== */}

      <footer className="dashboard-footer">

        <span>
          Enterprise AI Intelligence
        </span>

        <span>
          AI-assisted transformation
          assessment
        </span>

      </footer>

    </main>
  );
}

// ============================================================
// FULL PAGE LOADING
// ============================================================

function FullPageState({
  message,
}: {
  message: string;
}) {
  return (
    <div className="full-page-state">

      <div className="loader" />

      <p>
        {message}
      </p>

    </div>
  );
}

// ============================================================
// FULL PAGE ERROR
// ============================================================

function FullPageError({
  message,
}: {
  message: string;
}) {
  return (
    <div className="full-page-state">

      <div className="error-icon">
        !
      </div>

      <h2>
        Unable to load dashboard
      </h2>

      <p>
        {message}
      </p>

      <p className="error-help">
        Make sure the FastAPI backend
        is running on port 8080.
      </p>

    </div>
  );
}