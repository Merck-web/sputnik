"use client";

import { Badge } from "react-bootstrap";

function getProcessingVariant(status: string) {
  if (status === "failed") return "danger";
  if (status === "processing") return "warning";
  if (status === "processed") return "success";
  return "secondary";
}

function getLevelVariant(level: string) {
  if (level === "critical") return "danger";
  if (level === "warning") return "warning";
  return "success";
}

export function ProcessingBadge({ status }: { status: string }) {
  return <Badge bg={getProcessingVariant(status)}>{status}</Badge>;
}

export function ScanBadge({
  scanStatus,
  requiresAttention,
  scanDetails,
}: {
  scanStatus: string | null;
  requiresAttention: boolean;
  scanDetails: string | null;
}) {
  return (
    <div className="d-flex flex-column gap-1">
      <Badge bg={requiresAttention ? "warning" : "success"}>
        {scanStatus ?? "pending"}
      </Badge>
      <span className="small text-secondary">
        {scanDetails ?? "Ожи��ает обработки"}
      </span>
    </div>
  );
}

export function AlertLevelBadge({ level }: { level: string }) {
  return <Badge bg={getLevelVariant(level)}>{level}</Badge>;
}
