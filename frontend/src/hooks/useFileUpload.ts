import { FormEvent, useState } from "react";
import { createFile } from "@/services/fileService";

export function useFileUpload(onSuccess: () => void) {
  const [title, setTitle] = useState("");
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    if (!title.trim() || !selectedFile) {
      setError("Укажите название и выберите файл");
      return;
    }

    setIsSubmitting(true);
    setError(null);

    try {
      await createFile(title.trim(), selectedFile);
      setTitle("");
      setSelectedFile(null);
      onSuccess();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Не удалось загрузить файл");
    } finally {
      setIsSubmitting(false);
    }
  }

  function reset() {
    setTitle("");
    setSelectedFile(null);
    setError(null);
  }

  return {
    title,
    setTitle,
    selectedFile,
    setSelectedFile,
    isSubmitting,
    error,
    handleSubmit,
    reset,
  };
}
