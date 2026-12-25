import { useEffect, useState } from "react";
import { getReviewStatus } from "../services/api";
import type { ReviewProgressResponse } from "../types/review";

const TERMINAL_STATUSES = new Set(["completed", "partially_completed", "failed"]);

export function useReviewPolling(reviewId: string | null) {
  const [progress, setProgress] = useState<ReviewProgressResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!reviewId) {
      setProgress(null);
      return;
    }

    let cancelled = false;
    let timerId: number | undefined;

    const poll = async () => {
      try {
        const data = await getReviewStatus(reviewId);
        if (cancelled) return;
        setProgress(data);
        setError(null);

        if (!TERMINAL_STATUSES.has(data.review_status)) {
          timerId = window.setTimeout(poll, 750);
        }
      } catch (err: unknown) {
        if (cancelled) return;
        setError(err instanceof Error ? err.message : "Failed to poll review status.");
      }
    };

    poll();

    return () => {
      cancelled = true;
      if (timerId !== undefined) {
        window.clearTimeout(timerId);
      }
    };
  }, [reviewId]);

  return { progress, error };
}
