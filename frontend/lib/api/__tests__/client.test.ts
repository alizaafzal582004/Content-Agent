import { AxiosError, type InternalAxiosRequestConfig } from "axios";
import { describe, expect, it } from "vitest";

import { API_BASE_URL, apiClient } from "../client";
import { ApiError } from "../errors";

describe("apiClient", () => {
  it("sends credentials and uses the API base URL", () => {
    expect(apiClient.defaults.withCredentials).toBe(true);
    expect(apiClient.defaults.baseURL).toBe(API_BASE_URL);
    expect(apiClient.defaults.timeout).toBe(30_000);
  });

  it("returns successful responses untouched", async () => {
    const res = await apiClient.get("/health", {
      adapter: async (config) => ({ data: { status: "ok" }, status: 200, statusText: "OK", headers: {}, config }),
    });
    expect(res.data).toEqual({ status: "ok" });
  });

  it("rejects failed requests with a normalized ApiError", async () => {
    const adapter = async (config: InternalAxiosRequestConfig) => {
      throw new AxiosError("Request failed", "ERR_BAD_REQUEST", config, null, {
        status: 404,
        statusText: "Not Found",
        headers: {},
        config,
        data: { detail: "Not Found" },
      });
    };
    const promise = apiClient.get("/missing", { adapter });
    await expect(promise).rejects.toBeInstanceOf(ApiError);
    await expect(promise).rejects.toMatchObject({ status: 404, message: "Not Found" });
  });
});
