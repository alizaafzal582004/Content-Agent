import { isAxiosError } from "axios";

/** Normalized error for every failed API call. */
export class ApiError extends Error {
  readonly status: number | null;
  readonly detail: unknown;

  constructor(message: string, status: number | null = null, detail: unknown = null) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.detail = detail;
  }
}

type FastApiValidationItem = { msg?: unknown };

/** Pull a readable message out of FastAPI's `detail` (string or validation list). */
function messageFromDetail(detail: unknown): string | null {
  if (typeof detail === "string" && detail.trim()) return detail;
  if (Array.isArray(detail)) {
    const msgs = detail
      .map((item: FastApiValidationItem) => (typeof item?.msg === "string" ? item.msg : null))
      .filter((m): m is string => m !== null);
    if (msgs.length) return msgs.join("; ");
  }
  return null;
}

export function toApiError(error: unknown): ApiError {
  if (error instanceof ApiError) return error;

  if (isAxiosError(error)) {
    const status = error.response?.status ?? null;
    const data: unknown = error.response?.data;
    const detail =
      data && typeof data === "object" && "detail" in data
        ? (data as { detail: unknown }).detail
        : null;
    const message =
      messageFromDetail(detail) ??
      (status === null ? "Network error — could not reach the server" : error.message);
    return new ApiError(message, status, detail);
  }

  if (error instanceof Error) return new ApiError(error.message);
  return new ApiError("Unknown error");
}
