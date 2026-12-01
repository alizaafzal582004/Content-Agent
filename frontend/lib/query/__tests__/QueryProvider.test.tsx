import { useQueryClient } from "@tanstack/react-query";
import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { getQueryClient } from "../query-client";
import { QueryProvider } from "../QueryProvider";

function Probe() {
  const client = useQueryClient();
  return <p>{client === getQueryClient() ? "shared-client" : "other-client"}</p>;
}

describe("QueryProvider", () => {
  it("renders children with the shared QueryClient", () => {
    render(
      <QueryProvider>
        <Probe />
      </QueryProvider>,
    );
    expect(screen.getByText("shared-client")).toBeInTheDocument();
  });
});
