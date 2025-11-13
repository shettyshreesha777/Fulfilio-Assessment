import React, { useState, useEffect } from "react";
import axios from "axios";

function ProductRow({ p, onDelete, onEdit }) {
  return (
    <tr>
      <td>{p.id}</td>
      <td>{p.sku}</td>
      <td>{p.name}</td>
      <td>{p.description}</td>
      <td>{p.price}</td>
      <td>{p.active ? "Yes" : "No"}</td>
      <td>
        <button onClick={() => onEdit(p)}>Edit</button>
        <button onClick={() => onDelete(p.id)} style={{ marginLeft: 8 }}>Delete</button>
      </td>
    </tr>
  );
}

export default function ProductTable() {
  const [products, setProducts] = useState([]);
  const [filters, setFilters] = useState({ sku: "", name: "", description: "", active: "" });
  const [page, setPage] = useState(1);
  const [perPage] = useState(25);
  const [editing, setEditing] = useState(null);
  const [showCreate, setShowCreate] = useState(false);

  const load = async () => {
    const params = { page, per_page: perPage };
    if (filters.sku) params.sku = filters.sku;
    if (filters.name) params.name = filters.name;
    if (filters.description) params.description = filters.description;
    if (filters.active !== "") params.active = filters.active === "true";
    const res = await axios.get("/api/products/", { params });
    setProducts(res.data);
  };

  useEffect(() => { load(); }, [page]);

  const doDelete = async (id) => {
    if (!confirm("Delete this product?")) return;
    await axios.delete(`/api/products/${id}`);
    load();
  };

  const bulkDelete = async () => {
    if (!confirm("Are you sure? This will delete ALL products")) return;
    await axios.delete(`/api/products/`);
    alert("Deleted all");
    load();
  };

  const saveProduct = async (p) => {
    if (p.id) {
      await axios.put(`/api/products/${p.id}`, {
        name: p.name, description: p.description, price: p.price, active: p.active
      });
    } else {
      await axios.post(`/api/products/`, {
        sku: p.sku, name: p.name, description: p.description, price: p.price, active: p.active
      });
    }
    setEditing(null);
    setShowCreate(false);
    load();
  };

  return (
    <div>
      <div style={{ display: "flex", gap: 8, marginBottom: 8 }}>
        <input placeholder="SKU" value={filters.sku} onChange={(e) => setFilters({ ...filters, sku: e.target.value })} />
        <input placeholder="Name" value={filters.name} onChange={(e) => setFilters({ ...filters, name: e.target.value })} />
        <select value={filters.active} onChange={(e) => setFilters({ ...filters, active: e.target.value })}>
          <option value="">Any</option>
          <option value="true">Active</option>
          <option value="false">Inactive</option>
        </select>
        <button onClick={() => { setPage(1); load(); }}>Filter</button>
        <button onClick={() => { setFilters({ sku: "", name: "", description: "", active: "" }); setPage(1); load(); }}>Clear</button>
        <button onClick={() => setShowCreate(true)} style={{ marginLeft: "auto" }}>Create Product</button>
        <button onClick={bulkDelete} style={{ marginLeft: 8, color: "red" }}>Delete All</button>
      </div>

      <table border="1" cellPadding="6" style={{ width: "100%", borderCollapse: "collapse" }}>
        <thead>
          <tr><th>ID</th><th>SKU</th><th>Name</th><th>Description</th><th>Price</th><th>Active</th><th>Actions</th></tr>
        </thead>
        <tbody>
          {products.map(p => <ProductRow key={p.id} p={p} onDelete={doDelete} onEdit={(obj) => setEditing(obj)} />)}
        </tbody>
      </table>

      <div style={{ marginTop: 8 }}>
        <button onClick={() => setPage(Math.max(1, page - 1))}>Prev</button>
        <span style={{ margin: "0 12px" }}>Page {page}</span>
        <button onClick={() => setPage(page + 1)}>Next</button>
      </div>

      {(editing || showCreate) && (
        <ProductModal product={editing} onClose={() => { setEditing(null); setShowCreate(false); }} onSave={saveProduct} />
      )}
    </div>
  );
}

function ProductModal({ product, onClose, onSave }) {
  const [p, setP] = useState(product || { sku: "", name: "", description: "", price: 0, active: true });

  useEffect(() => setP(product || { sku: "", name: "", description: "", price: 0, active: true }), [product]);

  return (
    <div style={{ position: "fixed", left: 0, top: 0, right: 0, bottom: 0, background: "rgba(0,0,0,.3)", display: "flex", alignItems: "center", justifyContent: "center" }}>
      <div style={{ background: "#fff", padding: 16, borderRadius: 8, minWidth: 420 }}>
        <h3>{p.id ? "Edit Product" : "Create Product"}</h3>
        {!p.id && <div><label>SKU</label><input value={p.sku} onChange={(e) => setP({ ...p, sku: e.target.value })} /></div>}
        <div><label>Name</label><input value={p.name} onChange={(e) => setP({ ...p, name: e.target.value })} /></div>
        <div><label>Description</label><input value={p.description} onChange={(e) => setP({ ...p, description: e.target.value })} /></div>
        <div><label>Price</label><input type="number" value={p.price} onChange={(e) => setP({ ...p, price: parseFloat(e.target.value) })} /></div>
        <div><label>Active</label><input type="checkbox" checked={p.active} onChange={(e) => setP({ ...p, active: e.target.checked })} /></div>
        <div style={{ marginTop: 12 }}>
          <button onClick={() => onSave(p)}>Save</button>
          <button onClick={onClose} style={{ marginLeft: 8 }}>Cancel</button>
        </div>
      </div>
    </div>
  );
}
