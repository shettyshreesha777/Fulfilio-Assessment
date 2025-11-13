import React, { useState, useEffect } from "react";
import axios from "axios";

export default function FileUploader() {
  const [file, setFile] = useState(null);
  const [taskId, setTaskId] = useState(null);
  const [progress, setProgress] = useState({ progress: 0, status: "" });

  const upload = async () => {
    if (!file) return alert("Select a file");
    const form = new FormData();
    form.append("file", file);
    try {
      const res = await axios.post("/api/products/upload", form, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      setTaskId(res.data.task_id);
    } catch (err) {
      alert("Upload failed: " + err.message);
    }
  };

  useEffect(() => {
    let t;
    if (!taskId) return;
    const poll = async () => {
      try {
        const res = await axios.get(`/api/products/progress/${taskId}`);
        setProgress(res.data);
        if (res.data.progress >= 100) {
          clearInterval(t);
        }
      } catch (e) {
        // ignore
      }
    };
    t = setInterval(poll, 1500);
    poll();
    return () => clearInterval(t);
  }, [taskId]);

  return (
    <div style={{ border: "1px solid #ddd", padding: 12, borderRadius: 8 }}>
      <input type="file" onChange={(e) => setFile(e.target.files[0])} />
      <button onClick={upload} style={{ marginLeft: 8 }}>Upload</button>
      {taskId && (
        <div style={{ marginTop: 12 }}>
          <div style={{ width: "100%", background: "#eee", borderRadius: 4 }}>
            <div style={{ width: `${progress.progress}%`, background: "#4caf50", height: 12, borderRadius: 4 }} />
          </div>
          <div style={{ marginTop: 6 }}>{Math.round(progress.progress)}% — {progress.status}</div>
        </div>
      )}
    </div>
  );
}
