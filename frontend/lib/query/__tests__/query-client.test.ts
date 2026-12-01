import { describe, expect, it } from "vitest";

import { ApiError } from "@/lib/api/errors";

import { getQueryClient, makeQueryClient, shouldRetry } from "../query-client";

describe("shouldRetry", () => {
  it("never retries 4xx ApiErrors", () => {
    expect(shouldRetry(0, new ApiError("bad", 400))).toBe(false);
    expect(shouldRetry(0, new ApiError("unauth", 401))).toBe(false);
    expect(shouldRetry(0, new ApiError("missing", 404))).toBe(false);
  });

  it("retries server/network errors up to 2 times", () => {
    expect(shouldRetry(0, new ApiError("down", 503))).toBe(true);
    expect(shouldRetry(1, new ApiError("offline", null))).toBe(true);
    expect(shouldRetry(2, new ApiError("down", 500))).toBe(false);
    expect(shouldRetry(1, new Error("other"))).toBe(true);
  });
});

describe("query client", () => {
  it("applies project defaults", () => {
    const { queries, mutations } = makeQueryClient().getDefaultOptions();
    expect(queries?.staleTime).toBe(60_000);
    expect(queries?.refetchOnWindowFocus).toBe(false);
    expect(queries?.retry).toBe(shouldRetry);
    expect(mutations?.retry).toBe(false);
  });

  it("reuses one client in the browser", () => {
    expect(getQueryClient()).toBe(getQueryClient());
  });
});
