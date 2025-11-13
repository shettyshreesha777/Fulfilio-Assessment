import React from "react";
import FileUploader from "./components/FileUploader";
import ProductTable from "./components/ProductTable";
import WebhookManager from "./components/WebhookManager";

export default function App() {
  return (
    <div style={{ padding: 20, fontFamily: "system-ui, sans-serif", maxWidth: 1100, margin: "0 auto" }}>
      <h1>Acme — Product Importer</h1>
      <section style={{ marginTop: 20 }}>
        <h3>Upload CSV</h3>
        <FileUploader />
      </section>

      <section style={{ marginTop: 30 }}>
        <h3>Products</h3>
        <ProductTable />
      </section>

      <section style={{ marginTop: 30 }}>
        <h3>Webhooks</h3>
        <WebhookManager />
      </section>
    </div>
  );
}
