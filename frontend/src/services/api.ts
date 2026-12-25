import axios from "axios";
import type {
  DashboardStatsResponse,
  ExampleItem,
  LLMStatus,
  ReviewDetailResponse,
  ReviewListItem,
  ReviewProgressResponse,
} from "../types/review";

const api = axios.create({
  baseURL: "/api/v1",
  timeout: 30000,
});

export async function getHealth(): Promise<{ status: string; database: string }> {
  const { data } = await api.get("/health");
  return data;
}

export async function getLLMStatus(): Promise<LLMStatus> {
  const { data } = await api.get<LLMStatus>("/llm/status");
  return data;
}

export async function getDashboardStats(): Promise<DashboardStatsResponse> {
  const { data } = await api.get<DashboardStatsResponse>("/dashboard");
  return data;
}

export async function getExamples(): Promise<ExampleItem[]> {
  const { data } = await api.get<ExampleItem[]>("/examples");
  return data;
}

export async function createReview(payload: {
  filename: string;
  source_code: string;
  business_requirements?: string;
}): Promise<ReviewProgressResponse> {
  const { data } = await api.post<ReviewProgressResponse>("/reviews", payload);
  return data;
}

export async function uploadReviewFile(
  file: File,
  businessRequirements?: string
): Promise<ReviewProgressResponse> {
  const formData = new FormData();
  formData.append("file", file);
  if (businessRequirements && businessRequirements.trim()) {
    formData.append("business_requirements", businessRequirements);
  }
  const { data } = await api.post<ReviewProgressResponse>("/reviews/upload", formData, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return data;
}

export async function getReviewStatus(reviewId: string): Promise<ReviewProgressResponse> {
  const { data } = await api.get<ReviewProgressResponse>(`/reviews/${reviewId}/status`);
  return data;
}

export async function getReviewDetail(reviewId: string): Promise<ReviewDetailResponse> {
  const { data } = await api.get<ReviewDetailResponse>(`/reviews/${reviewId}`);
  return data;
}

export async function listReviews(
  search?: string,
  status?: string
): Promise<ReviewListItem[]> {
  const { data } = await api.get<ReviewListItem[]>("/reviews", {
    params: {
      search: search || undefined,
      status: status && status !== "all" ? status : undefined,
    },
  });
  return data;
}

export async function deleteReview(reviewId: string): Promise<void> {
  await api.delete(`/reviews/${reviewId}`);
}

export function getReportDownloadUrl(reviewId: string): string {
  return `/api/v1/reviews/${reviewId}/report?download=true`;
}
