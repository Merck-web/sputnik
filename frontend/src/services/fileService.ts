import { API_BASE_URL } from "@/config";
import type { FileItem } from "@/types";
import { apiFetch } from "./api";

export function getFiles(): Promise<FileItem[]> {
  return apiFetch<FileItem[]>("/files");
}

export function createFile(title: string, file: File): Promise<FileItem> {
  const formData = new FormData();
  formData.append("title", title);
  formData.append("file", file);
  return apiFetch<FileItem>("/files", { method: "POST", body: formData });
}

export function getDownloadUrl(fileId: string): string {
  return `${API_BASE_URL}/files/${fileId}/download`;
}
