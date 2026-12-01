import { AxiosError, AxiosHeaders, type InternalAxiosRequestConfig } from "axios";
import { describe, expect, it } from "vitest";

import { ApiError, toApiError } from "../errors";

const config = { headers: new AxiosHeaders() } as InternalAxiosRequestConfig;

function axiosErrorWith(status: number, data: unknown): AxiosError {
  return new AxiosError("Request failed", "ERR_BAD_RESPONSE", config, null, {
    status,
    statusText: "",
    headers: {},
    config,
    data,
  });
}

describe("toApiError", () => {
  it("uses FastAPI string detail as message", () => {
    const err = toApiError(axiosErrorWith(401, { detail: "Not authenticated" }));
    expect(err).toBeInstanceOf(ApiError);
    expect(err.status).toBe(401);
    expect(err.message).toBe("Not authenticated");
  });

  it("joins FastAPI validation messages", () => {
    const detail = [{ msg: "field required" }, { msg: "too short" }];
    const err = toApiError(axiosErrorWith(422, { detail }));
    expect(err.status).toBe(422);
    expect(err.message).toBe("field required; too short");
    expect(err.detail).toEqual(detail);
  });

  it("falls back to axios message when body has no detail", () => {
    const err = toApiError(axiosErrorWith(500, "<html>oops</html>"));
    expect(err.status).toBe(500);
    expect(err.message).toBe("Request failed");
    expect(err.detail).toBeNull();
  });

  it("reports network errors with null status", () => {
    const err = toApiError(new AxiosError("Network Error", "ERR_NETWORK", config));
    expect(err.status).toBeNull();
    expect(err.message).toMatch(/network error/i);
  });

  it("passes ApiError through unchanged", () => {
    const original = new ApiError("x", 403);
    expect(toApiError(original)).toBe(original);
  });

  it("wraps plain errors and unknown values", () => {
    expect(toApiError(new Error("boom")).message).toBe("boom");
    expect(toApiError("weird").message).toBe("Unknown error");
  });
});
