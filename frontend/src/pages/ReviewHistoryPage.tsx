import React, { useCallback, useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { Search, Trash2 } from "lucide-react";
import { deleteReview, listReviews } from "../services/api";
import type { ReviewListItem } from "../types/review";
import { ReviewStatusBadge } from "../components/StatusBadge";

export const ReviewHistoryPage: React.FC = () => {
  const navigate = useNavigate();
  const [reviews, setReviews] = useState<ReviewListItem[]>([]);
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("all");
  const [loading, setLoading] = useState(true);
  const [confirmDeleteId, setConfirmDeleteId] = useState<string | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const data = await listReviews(search, statusFilter);
      setReviews(data);
    } finally {
      setLoading(false);
    }
  }, [search, statusFilter]);

  useEffect(() => {
    load();
  }, [load]);

  const handleDelete = async (id: string) => {
    await deleteReview(id);
    setConfirmDeleteId(null);
    await load();
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div>
        <h1 className="text-2xl font-semibold text-[#F1F5F9]">Review History</h1>
        <p className="text-sm text-[#94A3B8] mt-0.5">
          Access, inspect, or remove persisted SQLite review reports
        </p>
      </div>

      {/* Search & Filter */}
      <div className="flex flex-wrap items-center gap-3">
        <div className="relative flex-1 min-w-[240px]">
          <Search className="w-4 h-4 text-[#94A3B8] absolute left-3 top-2.5" />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search by filename..."
            className="w-full pl-9 pr-3 py-2 rounded-md bg-[#151D2B] border border-[#263244] text-xs text-[#F1F5F9] placeholder-[#94A3B8] focus:outline-none focus:border-[#6366F1]"
          />
        </div>

        <select
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
          aria-label="Filter by status"
          className="px-3 py-2 rounded-md bg-[#151D2B] border border-[#263244] text-xs text-[#F1F5F9] focus:outline-none focus:border-[#6366F1]"
        >
          <option value="all">All Statuses</option>
          <option value="completed">Completed</option>
          <option value="partially_completed">Partial (No LLM)</option>
          <option value="failed">Failed</option>
        </select>
      </div>

      {/* Table */}
      <div className="rounded-lg bg-[#151D2B] border border-[#263244] overflow-hidden">
        {loading ? (
          <div className="p-8 text-center text-xs text-[#94A3B8]">Loading history...</div>
        ) : reviews.length === 0 ? (
          <div className="p-8 text-center text-xs text-[#94A3B8]">
            No reviews found matching your criteria.
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm text-left">
              <thead className="bg-[#101722] text-xs uppercase text-[#94A3B8] border-b border-[#263244]">
                <tr>
                  <th className="px-5 py-3">Review ID</th>
                  <th className="px-5 py-3">File Name</th>
                  <th className="px-5 py-3">Date &amp; Time</th>
                  <th className="px-5 py-3">Status</th>
                  <th className="px-5 py-3">Observations</th>
                  <th className="px-5 py-3">Duration</th>
                  <th className="px-5 py-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#263244]">
                {reviews.map((item) => (
                  <tr key={item.id} className="hover:bg-[#101722]/60">
                    <td className="px-5 py-3 font-mono text-xs text-[#94A3B8]">{item.id}</td>
                    <td className="px-5 py-3 font-mono text-xs text-[#F1F5F9]">{item.filename}</td>
                    <td className="px-5 py-3 text-xs text-[#94A3B8]">
                      {new Date(item.created_at).toLocaleString()}
                    </td>
                    <td className="px-5 py-3">
                      <ReviewStatusBadge status={item.status} />
                    </td>
                    <td className="px-5 py-3 text-xs text-[#F1F5F9]">
                      {item.total_observations}
                    </td>
                    <td className="px-5 py-3 font-mono text-xs text-[#94A3B8]">
                      {item.processing_duration !== null && item.processing_duration !== undefined
                        ? `${item.processing_duration.toFixed(2)}s`
                        : "—"}
                    </td>
                    <td className="px-5 py-3 text-right space-x-3">
                      <button
                        onClick={() => navigate(`/reviews/${item.id}`)}
                        className="text-xs text-[#38BDF8] hover:underline font-medium"
                      >
                        View Report
                      </button>
                      <button
                        onClick={() => setConfirmDeleteId(item.id)}
                        className="text-xs text-[#EF4444] hover:underline inline-flex items-center gap-1"
                      >
                        <Trash2 className="w-3.5 h-3.5" />
                        <span>Delete</span>
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Confirmation Modal */}
      {confirmDeleteId && (
        <div className="fixed inset-0 bg-black/60 flex items-center justify-center p-4 z-50">
          <div className="bg-[#151D2B] border border-[#263244] rounded-lg max-w-sm w-full p-5 space-y-4">
            <h2 className="text-base font-semibold text-[#F1F5F9]">Delete Review?</h2>
            <p className="text-xs text-[#94A3B8]">
              This will permanently remove review{" "}
              <span className="font-mono text-[#F1F5F9]">{confirmDeleteId}</span> and its
              findings from SQLite.
            </p>
            <div className="flex justify-end gap-2">
              <button
                onClick={() => setConfirmDeleteId(null)}
                className="px-3 py-1.5 rounded bg-[#0B0F17] border border-[#263244] text-xs text-[#94A3B8]"
              >
                Cancel
              </button>
              <button
                onClick={() => handleDelete(confirmDeleteId)}
                className="px-3 py-1.5 rounded bg-[#EF4444] hover:bg-[#DC2626] text-xs text-white font-medium"
              >
                Confirm Delete
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
