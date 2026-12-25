import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  Activity,
  AlertTriangle,
  ArrowRight,
  CheckCircle2,
  Cpu,
  FileCode2,
  FolderOpen,
  Play,
} from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { getDashboardStats, getLLMStatus } from "../services/api";
import type { DashboardStatsResponse, LLMStatus } from "../types/review";
import { ReviewStatusBadge } from "../components/StatusBadge";

const PRIORITY_COLORS: Record<string, string> = {
  High: "#EF4444",
  Medium: "#F59E0B",
  Low: "#38BDF8",
  Informational: "#94A3B8",
};

export const DashboardPage: React.FC = () => {
  const navigate = useNavigate();
  const [stats, setStats] = useState<DashboardStatsResponse | null>(null);
  const [llmStatus, setLlmStatus] = useState<LLMStatus | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    async function load() {
      try {
        const [dash, llm] = await Promise.all([getDashboardStats(), getLLMStatus()]);
        if (!active) return;
        setStats(dash);
        setLlmStatus(llm);
      } catch (err: unknown) {
        if (!active) return;
        setError(err instanceof Error ? err.message : "Failed to load dashboard.");
      } finally {
        if (active) setLoading(false);
      }
    }
    load();
    return () => {
      active = false;
    };
  }, []);

  if (loading) {
    return (
      <div className="space-y-4">
        <div className="h-8 w-56 bg-[#151D2B] rounded animate-pulse" />
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="h-28 bg-[#151D2B] border border-[#263244] rounded-lg animate-pulse" />
          ))}
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="p-6 rounded-lg bg-[#151D2B] border border-[#EF4444]/40 text-[#F1F5F9]">
        <h2 className="text-base font-semibold text-[#EF4444]">Backend Connection Error</h2>
        <p className="text-sm text-[#94A3B8] mt-1">{error}</p>
      </div>
    );
  }

  const priorityData = Object.entries(stats?.priority_distribution || {}).map(([name, value]) => ({
    name,
    value,
    color: PRIORITY_COLORS[name] || "#6366F1",
  }));

  const categoryData = Object.entries(stats?.category_distribution || {}).map(([name, value]) => ({
    name,
    count: value,
  }));

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      {/* Header */}
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-[#F1F5F9]">
            Engineering Dashboard
          </h1>
          <p className="text-sm text-[#94A3B8] mt-0.5">
            Evidence-driven Python AST &amp; multi-agent code review telemetry
          </p>
        </div>

        <div className="flex items-center gap-3">
          {/* LLM Status Pill */}
          <div className="px-3 py-1.5 rounded-md bg-[#151D2B] border border-[#263244] flex items-center gap-2 text-xs">
            <Cpu className="w-3.5 h-3.5 text-[#38BDF8]" />
            <span className="text-[#94A3B8]">LLM:</span>
            {llmStatus?.available && llmStatus?.model_installed ? (
              <span className="text-[#22C55E] font-medium">
                Connected ({llmStatus.model})
              </span>
            ) : llmStatus?.available ? (
              <span className="text-[#F59E0B] font-medium">
                Model Missing ({llmStatus.model})
              </span>
            ) : (
              <span className="text-[#F59E0B] font-medium">
                Not Configured (AST-Only Mode)
              </span>
            )}
          </div>

          <button
            onClick={() => navigate("/review/new")}
            className="inline-flex items-center gap-2 px-4 py-2 rounded-md bg-[#6366F1] hover:bg-[#5558E6] text-white text-sm font-medium transition-colors"
          >
            <Play className="w-4 h-4" />
            <span>Start New Review</span>
          </button>
        </div>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <MetricCard
          label="Total Reviews"
          value={stats?.total_reviews ?? 0}
          icon={<FileCode2 className="w-4 h-4 text-[#38BDF8]" />}
        />
        <MetricCard
          label="Completed Reviews"
          value={stats?.completed_reviews ?? 0}
          icon={<CheckCircle2 className="w-4 h-4 text-[#22C55E]" />}
        />
        <MetricCard
          label="Total Observations"
          value={stats?.total_observations ?? 0}
          icon={<Activity className="w-4 h-4 text-[#6366F1]" />}
        />
        <MetricCard
          label="Requiring Attention"
          value={stats?.reviews_requiring_attention ?? 0}
          icon={<AlertTriangle className="w-4 h-4 text-[#F59E0B]" />}
        />
      </div>

      {/* Empty State or Charts + Recent Reviews */}
      {stats && stats.total_reviews === 0 ? (
        <div className="p-10 rounded-lg bg-[#151D2B] border border-[#263244] text-center space-y-3">
          <FolderOpen className="w-10 h-10 text-[#94A3B8] mx-auto" />
          <h2 className="text-lg font-medium text-[#F1F5F9]">No Code Reviews Yet</h2>
          <p className="text-sm text-[#94A3B8] max-w-md mx-auto">
            Submit a Python module or load one of the built-in financial service examples to inspect
            AST structure and multi-agent review findings.
          </p>
          <div className="pt-2">
            <button
              onClick={() => navigate("/review/new")}
              className="inline-flex items-center gap-2 px-4 py-2 rounded-md bg-[#6366F1] hover:bg-[#5558E6] text-white text-sm font-medium transition-colors"
            >
              <span>Create First Review</span>
              <ArrowRight className="w-4 h-4" />
            </button>
          </div>
        </div>
      ) : (
        <>
          {/* Charts */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
            <div className="p-5 rounded-lg bg-[#151D2B] border border-[#263244]">
              <h2 className="text-sm font-medium text-[#F1F5F9] mb-4">
                Findings by Priority
              </h2>
              {priorityData.length === 0 ? (
                <p className="text-xs text-[#94A3B8] py-12 text-center">
                  No observations recorded yet.
                </p>
              ) : (
                <div className="h-60">
                  <ResponsiveContainer width="100%" height="100%">
                    <PieChart>
                      <Pie
                        data={priorityData}
                        dataKey="value"
                        nameKey="name"
                        cx="50%"
                        cy="50%"
                        innerRadius={52}
                        outerRadius={82}
                        paddingAngle={3}
                      >
                        {priorityData.map((entry) => (
                          <Cell key={entry.name} fill={entry.color} />
                        ))}
                      </Pie>
                      <Tooltip
                        contentStyle={{
                          backgroundColor: "#101722",
                          borderColor: "#263244",
                          color: "#F1F5F9",
                          fontSize: "12px",
                        }}
                      />
                    </PieChart>
                  </ResponsiveContainer>
                </div>
              )}
            </div>

            <div className="p-5 rounded-lg bg-[#151D2B] border border-[#263244]">
              <h2 className="text-sm font-medium text-[#F1F5F9] mb-4">
                Observations by Category
              </h2>
              {categoryData.length === 0 ? (
                <p className="text-xs text-[#94A3B8] py-12 text-center">
                  No category data recorded yet.
                </p>
              ) : (
                <div className="h-60">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={categoryData}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#263244" />
                      <XAxis dataKey="name" stroke="#94A3B8" fontSize={11} />
                      <YAxis stroke="#94A3B8" fontSize={11} allowDecimals={false} />
                      <Tooltip
                        contentStyle={{
                          backgroundColor: "#101722",
                          borderColor: "#263244",
                          color: "#F1F5F9",
                          fontSize: "12px",
                        }}
                      />
                      <Bar dataKey="count" fill="#6366F1" radius={[4, 4, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              )}
            </div>
          </div>

          {/* Recent Review History */}
          <div className="rounded-lg bg-[#151D2B] border border-[#263244] overflow-hidden">
            <div className="px-5 py-4 border-b border-[#263244] flex items-center justify-between">
              <h2 className="text-sm font-medium text-[#F1F5F9]">Recent Reviews</h2>
              <button
                onClick={() => navigate("/history")}
                className="text-xs text-[#38BDF8] hover:underline"
              >
                View all history
              </button>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-sm text-left">
                <thead className="bg-[#101722] text-xs uppercase text-[#94A3B8] border-b border-[#263244]">
                  <tr>
                    <th className="px-5 py-3">File</th>
                    <th className="px-5 py-3">Status</th>
                    <th className="px-5 py-3">Observations</th>
                    <th className="px-5 py-3">Duration</th>
                    <th className="px-5 py-3 text-right">Action</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[#263244]">
                  {stats?.recent_reviews.map((item) => (
                    <tr key={item.id} className="hover:bg-[#101722]/60">
                      <td className="px-5 py-3 font-mono text-xs text-[#F1F5F9]">
                        {item.filename}
                      </td>
                      <td className="px-5 py-3">
                        <ReviewStatusBadge status={item.status} />
                      </td>
                      <td className="px-5 py-3 text-[#94A3B8]">
                        {item.total_observations}
                        {item.high_priority_count > 0 && (
                          <span className="ml-2 text-xs text-[#EF4444]">
                            ({item.high_priority_count} high)
                          </span>
                        )}
                      </td>
                      <td className="px-5 py-3 font-mono text-xs text-[#94A3B8]">
                        {item.processing_duration !== null && item.processing_duration !== undefined
                          ? `${item.processing_duration.toFixed(2)}s`
                          : "—"}
                      </td>
                      <td className="px-5 py-3 text-right">
                        <button
                          onClick={() => navigate(`/reviews/${item.id}`)}
                          className="text-xs text-[#38BDF8] hover:underline font-medium"
                        >
                          View Report
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </>
      )}
    </div>
  );
};

const MetricCard: React.FC<{
  label: string;
  value: number;
  icon: React.ReactNode;
}> = ({ label, value, icon }) => (
  <div className="p-5 rounded-lg bg-[#151D2B] border border-[#263244]">
    <div className="flex items-center justify-between">
      <span className="text-xs font-medium text-[#94A3B8]">{label}</span>
      {icon}
    </div>
    <div className="text-2xl font-semibold text-[#F1F5F9] mt-2 font-mono">{value}</div>
  </div>
);
