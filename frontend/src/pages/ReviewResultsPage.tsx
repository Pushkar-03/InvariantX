import React, { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import {
  AlertTriangle,
  ChevronDown,
  ChevronRight,
  Download,
  Info,
  ShieldAlert,
} from "lucide-react";
import { getReportDownloadUrl, getReviewDetail } from "../services/api";
import type { Finding, FindingPriority, ReviewDetailResponse } from "../types/review";
import { PriorityBadge, ReviewStatusBadge } from "../components/StatusBadge";
import { AgentTimeline } from "../components/AgentTimeline";

type TabId = "overview" | "ast" | "findings" | "recommendations" | "agents";

export const ReviewResultsPage: React.FC = () => {
  const { reviewId } = useParams<{ reviewId: string }>();
  const [detail, setDetail] = useState<ReviewDetailResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<TabId>("overview");
  const [priorityFilter, setPriorityFilter] = useState<string>("all");
  const [expandedRecs, setExpandedRecs] = useState<Record<string, boolean>>({});

  useEffect(() => {
    if (!reviewId) return;
    let active = true;
    setLoading(true);
    getReviewDetail(reviewId)
      .then((data) => {
        if (active) setDetail(data);
      })
      .catch((err: unknown) => {
        if (active) setError(err instanceof Error ? err.message : "Failed to load review.");
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [reviewId]);

  if (loading) {
    return <div className="p-8 text-sm text-[#94A3B8]">Loading review report...</div>;
  }

  if (error || !detail) {
    return (
      <div className="p-6 rounded-lg bg-[#151D2B] border border-[#EF4444]/40 text-sm text-[#EF4444]">
        {error || "Review not found."}
      </div>
    );
  }

  const filteredFindings = detail.findings.filter(
    (f) => priorityFilter === "all" || f.priority === priorityFilter
  );

  const toggleRec = (id: string) => {
    setExpandedRecs((prev) => ({ ...prev, [id]: !prev[id] }));
  };

  const tabs: { id: TabId; label: string }[] = [
    { id: "overview", label: "Overview" },
    { id: "ast", label: "Code Intelligence" },
    { id: "findings", label: `Findings (${detail.findings.length})` },
    {
      id: "recommendations",
      label: `Recommendations (${detail.findings.filter((f) => f.recommendation).length})`,
    },
    { id: "agents", label: "Agent Activity" },
  ];

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      {/* Header */}
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-3">
            <h1 className="text-xl font-semibold font-mono text-[#F1F5F9]">
              {detail.filename}
            </h1>
            <ReviewStatusBadge status={detail.status} />
          </div>
          <p className="text-xs text-[#94A3B8] mt-1 font-mono">
            Review ID: {detail.id} · Duration:{" "}
            {detail.processing_duration !== null && detail.processing_duration !== undefined
              ? `${detail.processing_duration.toFixed(2)}s`
              : "—"}
          </p>
        </div>

        <a
          href={getReportDownloadUrl(detail.id)}
          download={`invariantx-report-${detail.id}.json`}
          className="inline-flex items-center gap-2 px-4 py-2 rounded-md bg-[#151D2B] hover:bg-[#1E293B] border border-[#263244] text-xs font-medium text-[#F1F5F9]"
        >
          <Download className="w-4 h-4 text-[#38BDF8]" />
          <span>Download JSON Report</span>
        </a>
      </div>

      {/* Tabs */}
      <div className="border-b border-[#263244] flex flex-wrap gap-1">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={`px-4 py-2.5 text-xs font-medium border-b-2 transition-colors ${
              activeTab === tab.id
                ? "border-[#6366F1] text-[#F1F5F9]"
                : "border-transparent text-[#94A3B8] hover:text-[#F1F5F9]"
            }`}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {/* Tab Content */}
      {activeTab === "overview" && (
        <div className="space-y-4">
          <div className="p-5 rounded-lg bg-[#151D2B] border border-[#263244] space-y-2">
            <h2 className="text-sm font-medium text-[#F1F5F9]">Review Summary</h2>
            <p className="text-sm text-[#94A3B8]">
              {detail.review_summary?.overview || "No summary available."}
            </p>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
            {(["High", "Medium", "Low", "Informational"] as FindingPriority[]).map((p) => (
              <div key={p} className="p-4 rounded-lg bg-[#151D2B] border border-[#263244]">
                <PriorityBadge priority={p} />
                <div className="text-2xl font-mono font-semibold text-[#F1F5F9] mt-2">
                  {detail.review_summary?.observations_by_priority[p] ?? 0}
                </div>
              </div>
            ))}
          </div>

          {/* Limitations */}
          <div className="p-5 rounded-lg bg-[#151D2B] border border-[#F59E0B]/30 space-y-2">
            <div className="flex items-center gap-2 text-xs font-medium text-[#F59E0B]">
              <Info className="w-4 h-4" />
              <span>Analysis Limitations &amp; Scope</span>
            </div>
            <ul className="list-disc list-inside text-xs text-[#94A3B8] space-y-1">
              {(detail.review_summary?.analysis_limitations || []).map((lim, i) => (
                <li key={i}>{lim}</li>
              ))}
            </ul>
          </div>
        </div>
      )}

      {activeTab === "ast" && (
        <div className="space-y-4">
          {detail.code_statistics ? (
            <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-6 gap-3">
              <StatBox label="Total Lines" value={detail.code_statistics.total_lines} />
              <StatBox label="Classes" value={detail.code_statistics.class_count} />
              <StatBox label="Functions" value={detail.code_statistics.function_count} />
              <StatBox label="Methods" value={detail.code_statistics.method_count} />
              <StatBox label="Conditionals" value={detail.code_statistics.conditional_count} />
              <StatBox label="Try/Except" value={detail.code_statistics.exception_block_count} />
            </div>
          ) : null}

          {detail.code_context && (
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
              <div className="p-4 rounded-lg bg-[#151D2B] border border-[#263244] space-y-3">
                <h3 className="text-xs font-medium uppercase tracking-wider text-[#94A3B8]">
                  Imports ({detail.code_context.imports.length})
                </h3>
                {detail.code_context.imports.length === 0 ? (
                  <p className="text-xs text-[#94A3B8]">No imports found.</p>
                ) : (
                  <ul className="space-y-1.5 text-xs font-mono">
                    {detail.code_context.imports.map((imp, i) => (
                      <li key={i} className="text-[#F1F5F9]">
                        <span className="text-[#94A3B8]">L{imp.line}:</span>{" "}
                        {imp.is_from_import
                          ? `from ${imp.module} import ${imp.names.join(", ")}`
                          : `import ${imp.module}`}
                      </li>
                    ))}
                  </ul>
                )}
              </div>

              <div className="p-4 rounded-lg bg-[#151D2B] border border-[#263244] space-y-3">
                <h3 className="text-xs font-medium uppercase tracking-wider text-[#94A3B8]">
                  Classes &amp; Functions
                </h3>
                <div className="space-y-2 text-xs font-mono">
                  {detail.code_context.classes.map((cls) => (
                    <div key={cls.name} className="p-2 rounded bg-[#0B0F17] border border-[#263244]">
                      <div className="text-[#38BDF8]">
                        class {cls.name} (L{cls.start_line}–L{cls.end_line})
                      </div>
                      <div className="text-[#94A3B8] mt-1">
                        Methods: {cls.methods.map((m) => m.name).join(", ") || "none"}
                      </div>
                    </div>
                  ))}
                  {detail.code_context.functions.map((fn) => (
                    <div key={fn.name} className="p-2 rounded bg-[#0B0F17] border border-[#263244]">
                      <div className="text-[#F1F5F9]">
                        def {fn.name}({fn.parameters.map((p) => p.name).join(", ")}) (L{fn.start_line}–L{fn.end_line})
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}
        </div>
      )}

      {activeTab === "findings" && (
        <div className="space-y-4">
          <div className="flex items-center gap-2">
            <span className="text-xs text-[#94A3B8]">Filter priority:</span>
            {["all", "High", "Medium", "Low", "Informational"].map((p) => (
              <button
                key={p}
                onClick={() => setPriorityFilter(p)}
                className={`px-2.5 py-1 rounded text-xs border ${
                  priorityFilter === p
                    ? "bg-[#6366F1]/20 border-[#6366F1] text-[#F1F5F9]"
                    : "bg-[#151D2B] border-[#263244] text-[#94A3B8]"
                }`}
              >
                {p === "all" ? "All" : p}
              </button>
            ))}
          </div>

          {filteredFindings.length === 0 ? (
            <div className="p-8 rounded-lg bg-[#151D2B] border border-[#263244] text-center text-xs text-[#94A3B8]">
              No observations match the selected filter.
            </div>
          ) : (
            <div className="space-y-3">
              {filteredFindings.map((f) => (
                <FindingCard key={f.finding_id} finding={f} excerpt={detail.code_context?.numbered_excerpt} />
              ))}
            </div>
          )}
        </div>
      )}

      {activeTab === "recommendations" && (
        <div className="space-y-3">
          {detail.findings.filter((f) => f.recommendation).length === 0 ? (
            <div className="p-8 rounded-lg bg-[#151D2B] border border-[#263244] text-center text-xs text-[#94A3B8]">
              No AI recommendations were generated for this review.
            </div>
          ) : (
            detail.findings
              .filter((f) => f.recommendation)
              .map((f) => {
                const rec = f.recommendation!;
                const open = expandedRecs[f.finding_id] ?? true;
                return (
                  <div
                    key={f.finding_id}
                    className="rounded-lg bg-[#151D2B] border border-[#263244] overflow-hidden"
                  >
                    <button
                      onClick={() => toggleRec(f.finding_id)}
                      className="w-full px-5 py-3.5 flex items-center justify-between text-left hover:bg-[#101722]/50"
                    >
                      <div className="flex items-center gap-3">
                        {open ? (
                          <ChevronDown className="w-4 h-4 text-[#94A3B8]" />
                        ) : (
                          <ChevronRight className="w-4 h-4 text-[#94A3B8]" />
                        )}
                        <span className="font-mono text-xs text-[#38BDF8]">{f.finding_id}</span>
                        <span className="text-sm font-medium text-[#F1F5F9]">{f.title}</span>
                      </div>
                      <span className="text-[11px] px-2 py-0.5 rounded bg-[#F59E0B]/10 text-[#F59E0B] border border-[#F59E0B]/30">
                        {rec.verification_label}
                      </span>
                    </button>

                    {open && (
                      <div className="px-5 pb-5 pt-2 border-t border-[#263244] space-y-3 text-xs">
                        <div>
                          <span className="text-[#94A3B8] font-medium">Engineering Issue: </span>
                          <span className="text-[#F1F5F9]">{rec.engineering_issue}</span>
                        </div>
                        <div>
                          <span className="text-[#94A3B8] font-medium">Defensive Improvement: </span>
                          <span className="text-[#F1F5F9]">{rec.defensive_improvement}</span>
                        </div>
                        <div>
                          <span className="text-[#94A3B8] font-medium">Refactoring Suggestion: </span>
                          <span className="text-[#F1F5F9]">{rec.refactoring_suggestion}</span>
                        </div>
                        {rec.corrective_example && (
                          <div>
                            <span className="block text-[#94A3B8] font-medium mb-1">
                              Advisory Example:
                            </span>
                            <pre className="p-3 rounded bg-[#0B0F17] border border-[#263244] font-mono text-xs text-[#F1F5F9] overflow-x-auto">
                              {rec.corrective_example}
                            </pre>
                          </div>
                        )}
                        {rec.unit_test_scenarios.length > 0 && (
                          <div>
                            <span className="block text-[#94A3B8] font-medium mb-1">
                              Suggested Unit Test Scenarios:
                            </span>
                            <ul className="list-disc list-inside text-[#F1F5F9] space-y-0.5">
                              {rec.unit_test_scenarios.map((t, i) => (
                                <li key={i}>{t}</li>
                              ))}
                            </ul>
                          </div>
                        )}
                        <div>
                          <span className="text-[#94A3B8] font-medium">Expected Benefit: </span>
                          <span className="text-[#22C55E]">{rec.expected_benefit}</span>
                        </div>
                      </div>
                    )}
                  </div>
                );
              })
          )}
        </div>
      )}

      {activeTab === "agents" && (
        <div className="p-5 rounded-lg bg-[#151D2B] border border-[#263244]">
          <h2 className="text-sm font-medium text-[#F1F5F9] mb-4">
            Workflow Stage Execution Timeline
          </h2>
          <AgentTimeline stages={detail.agent_executions} />
        </div>
      )}
    </div>
  );
};

const StatBox: React.FC<{ label: string; value: number }> = ({ label, value }) => (
  <div className="p-3.5 rounded-lg bg-[#151D2B] border border-[#263244]">
    <div className="text-[11px] text-[#94A3B8]">{label}</div>
    <div className="text-xl font-mono font-semibold text-[#F1F5F9] mt-1">{value}</div>
  </div>
);

const FindingCard: React.FC<{ finding: Finding; excerpt?: string }> = ({ finding, excerpt }) => {
  const highlightedLines = React.useMemo(() => {
    if (!excerpt || !finding.start_line) return null;
    const start = Math.max(1, finding.start_line - 1);
    const end = (finding.end_line || finding.start_line) + 1;
    return excerpt
      .split("\n")
      .filter((line) => {
        const match = line.match(/^\s*(\d+)\s*\|/);
        if (!match) return false;
        const num = Number(match[1]);
        return num >= start && num <= end;
      })
      .map((line) => {
        const match = line.match(/^\s*(\d+)\s*\|/);
        const num = match ? Number(match[1]) : 0;
        const isHit =
          finding.start_line !== null &&
          finding.start_line !== undefined &&
          num >= finding.start_line &&
          num <= (finding.end_line || finding.start_line);
        return { line, isHit };
      });
  }, [excerpt, finding.start_line, finding.end_line]);

  return (
    <div className="p-5 rounded-lg bg-[#151D2B] border border-[#263244] space-y-3">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2.5">
          <ShieldAlert className="w-4 h-4 text-[#38BDF8]" />
          <span className="font-mono text-xs text-[#38BDF8]">{finding.finding_id}</span>
          <h3 className="text-sm font-medium text-[#F1F5F9]">{finding.title}</h3>
        </div>
        <div className="flex items-center gap-2">
          <span className="text-xs px-2 py-0.5 rounded bg-[#0B0F17] border border-[#263244] text-[#94A3B8]">
            {finding.category}
          </span>
          <PriorityBadge priority={finding.priority} />
          <span className="text-xs px-2 py-0.5 rounded bg-[#0B0F17] border border-[#263244] text-[#94A3B8]">
            {finding.verification_status}
          </span>
        </div>
      </div>

      <p className="text-xs text-[#F1F5F9] leading-relaxed">{finding.description}</p>

      {finding.relevant_business_requirement && (
        <div className="p-2.5 rounded bg-[#0B0F17] border border-[#6366F1]/30 text-xs text-[#94A3B8]">
          <span className="text-[#6366F1] font-medium">Business Rule: </span>
          {finding.relevant_business_requirement}
        </div>
      )}

      <div className="text-xs">
        <div className="text-[#94A3B8] mb-1 font-mono">
          Evidence ({finding.filename}
          {finding.start_line ? `:${finding.start_line}` : ""}
          {finding.end_line && finding.end_line !== finding.start_line
            ? `-${finding.end_line}`
            : ""}
          ):
        </div>
        <pre className="p-2.5 rounded bg-[#0B0F17] border border-[#263244] font-mono text-xs text-[#F1F5F9] overflow-x-auto">
          {finding.supporting_evidence}
        </pre>
      </div>

      {highlightedLines && highlightedLines.length > 0 && (
        <div className="rounded bg-[#0B0F17] border border-[#263244] overflow-x-auto font-mono text-xs">
          {highlightedLines.map((item, idx) => (
            <div
              key={idx}
              className={`px-3 py-0.5 ${
                item.isHit ? "bg-[#F59E0B]/15 text-[#F1F5F9]" : "text-[#94A3B8]"
              }`}
            >
              {item.line}
            </div>
          ))}
        </div>
      )}

      {finding.verification_status === "Needs clarification" && (
        <div className="flex items-center gap-1.5 text-xs text-[#F59E0B]">
          <AlertTriangle className="w-3.5 h-3.5" />
          <span>Requires business requirement clarification from the developer.</span>
        </div>
      )}
    </div>
  );
};
