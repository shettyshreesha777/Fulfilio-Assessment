import React, { useEffect, useState } from "react";
import axios from "axios";

export default function WebhookManager() {
  const [list, setList] = useState([]);
  const [editing, setEditing] = useState(null);
  const [newW, setNewW] = useState({ url: "", event_type: "product.created", enabled: true });

  const load = async () => {
    const res = await axios.get("/api/webhooks/");
    setList(res.data);
  };
  useEffect(() => { load(); }, []);

  const create = async () => {
    await axios.post("/api/webhooks/", newW);
    setNewW({ url: "", event_type: "product.created", enabled: true });
    load();
  };
  const del = async (id) => {
    if (!confirm("Delete webhook?")) return;
    await axios.delete(`/api/webhooks/${id}`);
    load();
  };
  const test = async (id) => {
    await axios.post(`/api/webhooks/${id}/test`);
    alert("Test sent (async). See logs or endpoint for delivery result.");
  };

  const saveEdit = async () => {
    await axios.put(`/api/webhooks/${editing.id}`, editing);
    setEditing(null);
    load();
  };

  return (
    <div style={{ border: "1px solid #ddd", padding: 12, borderRadius: 8 }}>
      <div style={{ display: "flex", gap: 8 }}>
        <input placeholder="Webhook URL" value={newW.url} onChange={(e) => setNewW({ ...newW, url: e.target.value })} />
        <select value={newW.event_type} onChange={(e) => setNewW({ ...newW, event_type: e.target.value })}>
          <option value="product.created">product.created</option>
          <option value="product.deleted">product.deleted</option>
          <option value="product.updated">product.updated</option>
        </select>
        <button onClick={create}>Add</button>
      </div>

      <table style={{ width: "100%", marginTop: 12 }} border="1" cellPadding="6">
        <thead><tr><th>ID</th><th>URL</th><th>Event</th><th>Enabled</th><th>Actions</th></tr></thead>
        <tbody>
          {list.map(w => (
            <tr key={w.id}>
              <td>{w.id}</td>
              <td style={{ maxWidth: 300, overflow: "hidden", textOverflow: "ellipsis" }}>{w.url}</td>
              <td>{w.event_type}</td>
              <td>{w.enabled ? "Yes" : "No"}</td>
              <td>
                <button onClick={() => { setEditing(w); }}>Edit</button>
                <button onClick={() => del(w.id)} style={{ marginLeft: 8 }}>Delete</button>
                <button onClick={() => test(w.id)} style={{ marginLeft: 8 }}>Test</button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>

      {editing && (
        <div style={{ marginTop: 12 }}>
          <h4>Edit Webhook</h4>
          <input value={editing.url} onChange={(e) => setEditing({ ...editing, url: e.target.value })} />
          <select value={editing.event_type} onChange={(e) => setEditing({ ...editing, event_type: e.target.value })}>
            <option value="product.created">product.created</option>
            <option value="product.deleted">product.deleted</option>
            <option value="product.updated">product.updated</option>
          </select>
          <label>
            <input type="checkbox" checked={editing.enabled} onChange={(e) => setEditing({ ...editing, enabled: e.target.checked })} />
            Enabled
          </label>
          <div>
            <button onClick={saveEdit}>Save</button>
            <button onClick={() => setEditing(null)} style={{ marginLeft: 8 }}>Cancel</button>
          </div>
        </div>
      )}
    </div>
  );
}
