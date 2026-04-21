import type { AlertItem } from "@/types";
import { apiFetch } from "./api";

export function getAlerts(): Promise<AlertItem[]> {
  return apiFetch<AlertItem[]>("/alerts");
}
