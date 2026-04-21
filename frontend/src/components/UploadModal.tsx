"use client";

import { Button, Form, Modal } from "react-bootstrap";
import { useFileUpload } from "@/hooks/useFileUpload";
import { Alert } from "react-bootstrap";

type UploadModalProps = {
  show: boolean;
  onHide: () => void;
  onSuccess: () => void;
};

export function UploadModal({ show, onHide, onSuccess }: UploadModalProps) {
  const {
    title,
    setTitle,
    setSelectedFile,
    isSubmitting,
    error,
    handleSubmit,
    reset,
  } = useFileUpload(() => {
    onHide();
    onSuccess();
  });

  function handleClose() {
    reset();
    onHide();
  }

  return (
    <Modal show={show} onHide={handleClose} centered>
      <Form onSubmit={handleSubmit}>
        <Modal.Header closeButton>
          <Modal.Title>Добавить файл</Modal.Title>
        </Modal.Header>
        <Modal.Body>
          {error && <Alert variant="danger">{error}</Alert>}
          <Form.Group className="mb-3">
            <Form.Label>Название</Form.Label>
            <Form.Control
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              placeholder="Например, Договор с подрядчиком"
            />
          </Form.Group>
          <Form.Group>
            <Form.Label>Файл</Form.Label>
            <Form.Control
              type="file"
              onChange={(e) =>
                setSelectedFile(
                  (e.target as HTMLInputElement).files?.[0] ?? null,
                )
              }
            />
          </Form.Group>
        </Modal.Body>
        <Modal.Footer>
          <Button variant="outline-secondary" onClick={handleClose}>
            Отмена
          </Button>
          <Button type="submit" variant="primary" disabled={isSubmitting}>
            {isSubmitting ? "Загрузка..." : "Сохранить"}
          </Button>
        </Modal.Footer>
      </Form>
    </Modal>
  );
}
