import type { StatusResponse } from "./types";

/** Read the status data. Throws a plain-English error when the backend does not answer. */
export async function fetchStatus(signal?: AbortSignal): Promise<StatusResponse> {
  let response: Response;
  try {
    response = await fetch("/api/status", { signal });
  } catch (error) {
    if (error instanceof DOMException && error.name === "AbortError") throw error;
    throw new Error("The status service is not answering.");
  }
  if (!response.ok) {
    throw new Error(`The status service returned an error (${response.status}).`);
  }
  return (await response.json()) as StatusResponse;
}
