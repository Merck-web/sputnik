import { useCallback, useEffect, useState } from "react";
import type { AlertItem } from "@/types";
import { getAlerts } from "@/services/alertService";

export function useAlerts() {
  const [alerts, setAlerts] = useState<AlertItem[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const reload = useCallback(async () => {
    setIsLoading(true);
    setError(null);
    try {
      setAlerts(await getAlerts());
    } catch (err) {
      setError(err instanceof Error ? err.message : "Не удалось загрузить алерты");
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    void reload();
  }, [reload]);

  return { alerts, isLoading, error, reload };
}
