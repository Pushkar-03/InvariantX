import React from "react";
import { CheckCircle2, Circle, Loader2, SkipForward, XCircle } from "lucide-react";
import type { AgentExecutionStatus, StageState } from "../types/review";
import { StageBadge } from "./StatusBadge";

const StageIcon: React.FC<{ state: StageState }> = ({ state }) => {
  switch (state) {
    case "Completed":
      return <CheckCircle2 className="w-4 h-4 text-[#22C55E] shrink-0" />;
    case "Running":
      return <Loader2 className="w-4 h-4 text-[#6366F1] animate-spin shrink-0" />;
    case "Failed":
      return <XCircle className="w-4 h-4 text-[#EF4444] shrink-0" />;
    case "Skipped":
      return <SkipForward className="w-4 h-4 text-[#F59E0B] shrink-0" />;
    default:
      return <Circle className="w-4 h-4 text-[#94A3B8]/50 shrink-0" />;
  }
};

export const AgentTimeline: React.FC<{ stages: AgentExecutionStatus[] }> = ({ stages }) => {
  return (
    <div className="space-y-2">
      {stages.map((stage, idx) => (
        <div
          key={stage.agent_name}
          className="p-3 rounded-md bg-[#0B0F17] border border-[#263244] flex items-start justify-between gap-3"
        >
          <div className="flex items-start gap-2.5 min-w-0">
            <div className="mt-0.5">
              <StageIcon state={stage.status} />
            </div>
            <div className="min-w-0">
              <div className="flex items-center gap-2">
                <span className="text-xs font-mono text-[#94A3B8]">
                  {String(idx + 1).padStart(2, "0")}
                </span>
                <span className="text-sm font-medium text-[#F1F5F9]">
                  {stage.agent_name}
                </span>
              </div>
              {stage.summary && (
                <p className="text-xs text-[#94A3B8] mt-1 leading-relaxed">
                  {stage.summary}
                </p>
              )}
              {stage.error_message && (
                <p className="text-xs text-[#EF4444] mt-1 leading-relaxed">
                  {stage.error_message}
                </p>
              )}
            </div>
          </div>

          <div className="flex flex-col items-end gap-1 shrink-0">
            <StageBadge state={stage.status} />
            {stage.execution_duration !== null && stage.execution_duration !== undefined && (
              <span className="text-[11px] font-mono text-[#94A3B8]">
                {stage.execution_duration.toFixed(2)}s
              </span>
            )}
          </div>
        </div>
      ))}
    </div>
  );
};
