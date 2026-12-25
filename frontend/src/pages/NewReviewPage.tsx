import React, { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import Editor from "@monaco-editor/react";
import {
  AlertCircle,
  ArrowRight,
  BookOpen,
  Eraser,
  FileCode2,
  Play,
  Upload,
} from "lucide-react";
import {
  createReview,
  getExamples,
  uploadReviewFile,
} from "../services/api";
import type { ExampleItem } from "../types/review";
import { useReviewPolling } from "../hooks/useReviewPolling";
import { AgentTimeline } from "../components/AgentTimeline";

export const NewReviewPage: React.FC = () => {
  const navigate = useNavigate();
  const fileInputRef = useRef<HTMLInputElement | null>(null);

  const [filename, setFilename] = useState("submitted_code.py");
  const [sourceCode, setSourceCode] = useState<string>(
    "# Paste Python source code here, upload a .py file, or load a demonstration example.\n"
  );
  const [businessRequirements, setBusinessRequirements] = useState("");
  const [selectedFile, setSelectedFile] = useState<File | null>(null);

  const [examples, setExamples] = useState<ExampleItem[]>([]);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [activeReviewId, setActiveReviewId] = useState<string | null>(null);

  const { progress } = useReviewPolling(activeReviewId);

  useEffect(() => {
    getExamples()
      .then(setExamples)
      .catch(() => setExamples([]));
  }, []);

  const lineCount = sourceCode ? sourceCode.split("\n").length : 0;
  const charCount = sourceCode.length;

  const isTerminal =
    progress?.review_status === "completed" ||
    progress?.review_status === "partially_completed" ||
    progress?.review_status === "failed";

  const handleLoadExample = (exampleId: string) => {
    const ex = examples.find((e) => e.id === exampleId);
    if (!ex) return;
    setSelectedFile(null);
    setFilename(ex.filename);
    setSourceCode(ex.source_code);
    setBusinessRequirements(ex.business_requirements);
    setError(null);
  };

  const handleFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setError(null);

    if (!file.name.toLowerCase().endsWith(".py")) {
      setError("Only Python (.py) files are supported in Version 1.0.");
      return;
    }

    setSelectedFile(file);
    setFilename(file.name);
    const text = await file.text();
    setSourceCode(text);
  };

  const handleClear = () => {
    setSelectedFile(null);
    setFilename("submitted_code.py");
    setSourceCode("");
    setBusinessRequirements("");
    setError(null);
    setActiveReviewId(null);
  };

  const handleStartReview = async () => {
    setError(null);
    setSubmitting(true);
    try {
      const res = selectedFile
        ? await uploadReviewFile(selectedFile, businessRequirements)
        : await createReview({
            filename,
            source_code: sourceCode,
            business_requirements: businessRequirements || undefined,
          });
      setActiveReviewId(res.review_id);
    } catch (err: unknown) {
      const axiosErr = err as { response?: { data?: { detail?: string; error?: string } } };
      const msg =
        axiosErr?.response?.data?.detail ||
        axiosErr?.response?.data?.error ||
        (err instanceof Error ? err.message : "Failed to start review.");
      setError(msg);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="space-y-4 max-w-[1500px] mx-auto">
      {/* Top Bar */}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-semibold text-[#F1F5F9]">New Code Review</h1>
          <p className="text-xs text-[#94A3B8] mt-0.5">
            Static AST extraction + specialized multi-agent analysis
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          {/* Example Selector */}
          {examples.length > 0 && (
            <div className="flex items-center gap-1.5 bg-[#151D2B] border border-[#263244] rounded-md px-2.5 py-1.5">
              <BookOpen className="w-3.5 h-3.5 text-[#38BDF8]" />
              <select
                aria-label="Load demonstration example"
                defaultValue=""
                onChange={(e) => {
                  if (e.target.value) handleLoadExample(e.target.value);
                }}
                className="bg-transparent text-xs text-[#F1F5F9] focus:outline-none"
              >
                <option value="" disabled className="bg-[#101722]">
                  Load Example...
                </option>
                {examples.map((ex) => (
                  <option key={ex.id} value={ex.id} className="bg-[#101722]">
                    {ex.title} ({ex.filename})
                  </option>
                ))}
              </select>
            </div>
          )}

          {/* File Upload */}
          <input
            ref={fileInputRef}
            type="file"
            accept=".py"
            onChange={handleFileChange}
            className="hidden"
          />
          <button
            onClick={() => fileInputRef.current?.click()}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-md bg-[#151D2B] hover:bg-[#1E293B] border border-[#263244] text-xs font-medium text-[#F1F5F9]"
          >
            <Upload className="w-3.5 h-3.5 text-[#38BDF8]" />
            <span>Upload .py</span>
          </button>

          <button
            onClick={handleClear}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-md bg-[#151D2B] hover:bg-[#1E293B] border border-[#263244] text-xs font-medium text-[#94A3B8]"
          >
            <Eraser className="w-3.5 h-3.5" />
            <span>Clear</span>
          </button>

          <button
            onClick={handleStartReview}
            disabled={submitting || (activeReviewId !== null && !isTerminal)}
            className="inline-flex items-center gap-1.5 px-4 py-1.5 rounded-md bg-[#6366F1] hover:bg-[#5558E6] disabled:opacity-50 text-white text-xs font-medium transition-colors"
          >
            <Play className="w-3.5 h-3.5" />
            <span>{submitting ? "Submitting..." : "Start Review"}</span>
          </button>
        </div>
      </div>

      {error && (
        <div className="p-3 rounded-md bg-[#EF4444]/10 border border-[#EF4444]/40 flex items-start gap-2 text-xs text-[#EF4444]">
          <AlertCircle className="w-4 h-4 shrink-0 mt-0.5" />
          <span>{error}</span>
        </div>
      )}

      {/* Split Workspace */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
        {/* Left: Monaco Editor */}
        <div className="lg:col-span-7 rounded-lg bg-[#151D2B] border border-[#263244] overflow-hidden flex flex-col">
          <div className="px-4 py-2.5 bg-[#101722] border-b border-[#263244] flex items-center justify-between gap-3">
            <div className="flex items-center gap-2">
              <FileCode2 className="w-4 h-4 text-[#38BDF8]" />
              <input
                type="text"
                value={filename}
                onChange={(e) => {
                  setFilename(e.target.value);
                  setSelectedFile(null);
                }}
                aria-label="Filename"
                className="bg-[#0B0F17] border border-[#263244] rounded px-2 py-1 text-xs font-mono text-[#F1F5F9] focus:outline-none focus:border-[#6366F1]"
              />
            </div>

            <div className="flex items-center gap-3 text-[11px] font-mono text-[#94A3B8]">
              <span className="px-2 py-0.5 rounded bg-[#38BDF8]/10 text-[#38BDF8] border border-[#38BDF8]/30">
                Python 3
              </span>
              <span>{lineCount} lines</span>
              <span>{charCount} chars</span>
            </div>
          </div>

          <div className="h-[540px]">
            <Editor
              height="100%"
              defaultLanguage="python"
              language="python"
              theme="vs-dark"
              value={sourceCode}
              onChange={(val) => {
                setSourceCode(val ?? "");
                setSelectedFile(null);
              }}
              options={{
                minimap: { enabled: false },
                fontSize: 13,
                fontFamily: "JetBrains Mono, monospace",
                scrollBeyondLastLine: false,
                automaticLayout: true,
                padding: { top: 12 },
              }}
            />
          </div>
        </div>

        {/* Right: Configuration & Real-Time Agent Execution */}
        <div className="lg:col-span-5 space-y-4">
          <div className="p-4 rounded-lg bg-[#151D2B] border border-[#263244] space-y-2.5">
            <label className="block text-xs font-medium text-[#F1F5F9]">
              Business Requirements (Optional)
            </label>
            <textarea
              rows={5}
              value={businessRequirements}
              onChange={(e) => setBusinessRequirements(e.target.value)}
              placeholder="Document expected business rules, monetary precision rules, limits, or state transitions..."
              className="w-full rounded-md bg-[#0B0F17] border border-[#263244] p-3 text-xs text-[#F1F5F9] placeholder-[#94A3B8]/60 focus:outline-none focus:border-[#6366F1]"
            />
          </div>

          <div className="p-4 rounded-lg bg-[#151D2B] border border-[#263244] space-y-3">
            <div className="flex items-center justify-between">
              <h2 className="text-xs font-medium uppercase tracking-wider text-[#94A3B8]">
                Agent Execution Progress
              </h2>
              {isTerminal && activeReviewId && (
                <button
                  onClick={() => navigate(`/reviews/${activeReviewId}`)}
                  className="inline-flex items-center gap-1 text-xs font-medium text-[#22C55E] hover:underline"
                >
                  <span>Open Full Report</span>
                  <ArrowRight className="w-3.5 h-3.5" />
                </button>
              )}
            </div>

            {progress ? (
              <AgentTimeline stages={progress.stages} />
            ) : (
              <div className="p-6 rounded-md bg-[#0B0F17] border border-[#263244] text-center text-xs text-[#94A3B8]">
                Start a review to observe real-time AST parsing and multi-agent execution stages.
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
