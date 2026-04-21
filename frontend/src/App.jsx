import { useMemo, useState } from "react";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";
const EXECUTORS = ["monthly_summary", "anomaly_detection", "reconciliation"];

async function parseResponse(response) {
  const rawText = await response.text();
  if (!rawText) {
    return {};
  }

  try {
    return JSON.parse(rawText);
  } catch {
    throw new Error("Backend returned non-JSON response. Check server logs/data.");
  }
}

async function sleep(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

function App() {
  const [file, setFile] = useState(null);
  const [transactions, setTransactions] = useState([]);
  const [insights, setInsights] = useState([]);
  const [selectedExecutor, setSelectedExecutor] = useState(EXECUTORS[0]);
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(false);

  const hasTransactions = useMemo(() => transactions.length > 0, [transactions]);

  async function uploadFile() {
    if (!file) {
      setMessage("Select a CSV file first.");
      return;
    }
    setLoading(true);
    setMessage("");

    const formData = new FormData();
    formData.append("file", file);

    try {
      const response = await fetch(`${API_BASE_URL}/upload`, {
        method: "POST",
        body: formData
      });
      const data = await parseResponse(response);
      if (!response.ok) {
        throw new Error(data.error || "Upload failed");
      }
      const jobId = data.job_id;
      setMessage(`Upload accepted. Job: ${jobId}`);
      if (jobId) {
        await waitForJob(jobId);
      }
      await loadTransactions();
    } catch (error) {
      setMessage(error.message || "Upload error");
    } finally {
      setLoading(false);
    }
  }

  async function loadTransactions() {
    setLoading(true);
    setMessage("");
    try {
      const response = await fetch(`${API_BASE_URL}/transactions`);
      const data = await parseResponse(response);
      if (!response.ok) {
        throw new Error("Failed to load transactions");
      }
      setTransactions(Array.isArray(data) ? data : []);
    } catch (error) {
      setMessage(error.message || "Load transactions error");
    } finally {
      setLoading(false);
    }
  }

  async function runExecutor() {
    setLoading(true);
    setMessage("");
    try {
      const response = await fetch(`${API_BASE_URL}/run-executor`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ executor: selectedExecutor })
      });
      const data = await parseResponse(response);
      if (!response.ok) {
        throw new Error(data.error || data.message || "Executor run failed");
      }
      const jobId = data.job_id;
      setMessage(`Executor accepted: ${selectedExecutor}. Job: ${jobId}`);
      if (jobId) {
        await waitForJob(jobId);
      }
      await loadInsights();
    } catch (error) {
      setMessage(error.message || "Executor error");
    } finally {
      setLoading(false);
    }
  }

  async function waitForJob(jobId) {
    const maxAttempts = 20;
    for (let i = 0; i < maxAttempts; i += 1) {
      const response = await fetch(`${API_BASE_URL}/jobs/${jobId}`);
      const data = await parseResponse(response);
      if (!response.ok) {
        throw new Error(data.error || "Failed to fetch job status");
      }
      if (data.status === "SUCCESS") {
        return;
      }
      if (data.status === "FAILURE") {
        throw new Error(data.error || "Executor job failed");
      }
      await sleep(1000);
    }
    throw new Error("Executor job timeout");
  }

  async function loadInsights() {
    setLoading(true);
    setMessage("");
    try {
      const response = await fetch(`${API_BASE_URL}/insights`);
      const data = await parseResponse(response);
      if (!response.ok) {
        throw new Error("Failed to load insights");
      }
      setInsights(Array.isArray(data) ? data : []);
    } catch (error) {
      setMessage(error.message || "Load insights error");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="container">
      <h1>Smart Transaction UI</h1>
      <p className="subtitle">Minimal frontend for upload, transactions, executors and insights.</p>

      <section className="card">
        <h2>Upload CSV</h2>
        <input
          type="file"
          accept=".csv,text/csv"
          onChange={(event) => setFile(event.target.files?.[0] || null)}
        />
        <button onClick={uploadFile} disabled={loading}>
          Upload
        </button>
      </section>

      <section className="card">
        <h2>Transactions</h2>
        <button onClick={loadTransactions} disabled={loading}>
          Refresh transactions
        </button>
        {hasTransactions ? (
          <ul>
            {transactions.map((item, idx) => (
              <li key={`${item.date}-${item.description}-${idx}`}>
                {item.date} | {item.description} | {item.amount} {item.currency} | {item.category}
              </li>
            ))}
          </ul>
        ) : (
          <p>No transactions loaded yet.</p>
        )}
      </section>

      <section className="card">
        <h2>Executors</h2>
        <div className="row">
          <select value={selectedExecutor} onChange={(event) => setSelectedExecutor(event.target.value)}>
            {EXECUTORS.map((executor) => (
              <option key={executor} value={executor}>
                {executor}
              </option>
            ))}
          </select>
          <button onClick={runExecutor} disabled={loading}>
            Run executor
          </button>
          <button onClick={loadInsights} disabled={loading}>
            Refresh insights
          </button>
        </div>
        {insights.length > 0 ? (
          <pre>{JSON.stringify(insights, null, 2)}</pre>
        ) : (
          <p>No insights generated yet.</p>
        )}
      </section>

      {message ? <p className="message">{message}</p> : null}
    </main>
  );
}

export default App;
