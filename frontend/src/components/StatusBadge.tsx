import React from "react";
import type { FindingPriority, ReviewStatus, StageState } from "../types/review";

export const PriorityBadge: React.FC<{ priority: FindingPriority }> = ({ priority }) => {
  const styles: Record<FindingPriority, string> = {
    High: "bg-[#EF4444]/15 text-[#EF4444] border-[#EF4444]/40",
    Medium: "bg-[#F59E0B]/15 text-[#F59E0B] border-[#F59E0B]/40",
    Low: "bg-[#38BDF8]/15 text-[#38BDF8] border-[#38BDF8]/40",
    Informational: "bg-[#94A3B8]/15 text-[#94A3B8] border-[#94A3B8]/40",
  };
  return (
    <span className={`inline-flex items-center px-2 py-0.5 rounded text-xs font-medium border ${styles[priority]}`}>
      {priority}
    </span>
  );
};

export const ReviewStatusBadge: React.FC<{ status: ReviewStatus }> = ({ status }) => {
  const map: Record<ReviewStatus, { label: string; cls: string }> = {
    pending: { label: "Pending", cls: "bg-[#94A3B8]/15 text-[#94A3B8] border-[#94A3B8]/40" },
    running: { label: "Running", cls: "bg-[#6366F1]/15 text-[#6366F1] border-[#6366F1]/40" },
    completed: { label: "Completed", cls: "bg-[#22C55E]/15 text-[#22C55E] border-[#22C55E]/40" },
    partially_completed: {
      label: "Partial (No LLM)",
      cls: "bg-[#F59E0B]/15 text-[#F59E0B] border-[#F59E0B]/40",
    },
    failed: { label: "Failed", cls: "bg-[#EF4444]/15 text-[#EF4444] border-[#EF4444]/40" },
  };
  const info = map[status] || map.pending;
  return (
    <span className={`inline-flex items-center px-2 py-0.5 rounded text-xs font-medium border ${info.cls}`}>
      {info.label}
    </span>
  );
};

export const StageBadge: React.FC<{ state: StageState }> = ({ state }) => {
  const map: Record<StageState, string> = {
    Pending: "bg-[#94A3B8]/10 text-[#94A3B8] border-[#263244]",
    Running: "bg-[#6366F1]/15 text-[#6366F1] border-[#6366F1]/40",
    Completed: "bg-[#22C55E]/15 text-[#22C55E] border-[#22C55E]/40",
    Failed: "bg-[#EF4444]/15 text-[#EF4444] border-[#EF4444]/40",
    Skipped: "bg-[#F59E0B]/15 text-[#F59E0B] border-[#F59E0B]/40",
  };
  return (
    <span className={`inline-flex items-center px-2 py-0.5 rounded text-xs font-medium border ${map[state]}`}>
      {state}
    </span>
  );
};
