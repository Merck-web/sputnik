"use client";

import { useState } from "react";
import { Alert, Col, Container, Row } from "react-bootstrap";
import { useFiles } from "@/hooks/useFiles";
import { useAlerts } from "@/hooks/useAlerts";
import { Header } from "@/components/Header";
import { FileTable } from "@/components/FileTable";
import { AlertTable } from "@/components/AlertTable";
import { UploadModal } from "@/components/UploadModal";

export default function Page() {
  const [showModal, setShowModal] = useState(false);
  const { files, isLoading: filesLoading, error: filesError, reload: reloadFiles } = useFiles();
  const { alerts, isLoading: alertsLoading, error: alertsError, reload: reloadAlerts } = useAlerts();

  const error = filesError || alertsError;

  function handleRefresh() {
    void reloadFiles();
    void reloadAlerts();
  }

  return (
    <Container fluid className="py-4 px-4 bg-light min-vh-100">
      <Row className="justify-content-center">
        <Col xxl={10} xl={11}>
          <Header onRefresh={handleRefresh} onAdd={() => setShowModal(true)} />
          {error && <Alert variant="danger" className="shadow-sm">{error}</Alert>}
          <FileTable files={files} isLoading={filesLoading} />
          <AlertTable alerts={alerts} isLoading={alertsLoading} />
        </Col>
      </Row>
      <UploadModal
        show={showModal}
        onHide={() => setShowModal(false)}
        onSuccess={handleRefresh}
      />
    </Container>
  );
}
