import { useEffect, useState } from "react";

const API = "http://127.0.0.1:8000";

async function api(path, body, token) {
  const res = await fetch(API + path, {
    method: body ? "POST" : "GET",
    headers: {
      "Content-Type": "application/json",
      ...(token && { Authorization: `Bearer ${token}` }),
    },
    body: body && JSON.stringify(body),
  });
  const data = await res.json();
  if (!res.ok) {
    const text = typeof data.detail === "string" ? data.detail : "Input check karo";
    throw Object.assign(new Error(text), { status: res.status });
  }
  return data;
}

export default function App() {
  const [token, setToken] = useState(localStorage.getItem("token"));
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [url, setUrl] = useState("");
  const [report, setReport] = useState(null);
  const [history, setHistory] = useState([]);
  const [message, setMessage] = useState("");

  function logout() {
    localStorage.removeItem("token");
    setToken(null);
    setReport(null);
    setHistory([]);
  }

  function showError(err) {
    if (err.status === 401 && token) logout();
    setMessage(err.message);
  }

  const loadHistory = () =>
    api("/scans", null, token).then(setHistory).catch(showError);

  useEffect(() => { if (token) loadHistory(); }, [token]);

  async function auth(type) {
    try {
      const data = await api(`/auth/${type}`, { email, password });
      if (type === "signup") return setMessage("Account ban gaya, ab login karo");
      localStorage.setItem("token", data.access_token);
      setToken(data.access_token);
      setPassword("");
      setMessage("");
    } catch (err) {
      showError(err);
    }
  }

  async function startScan() {
    setMessage("Scanning...");
    setReport(null);
    try {
      setReport(await api("/scans", { url }, token));
      setMessage("");
      loadHistory();
    } catch (err) {
      showError(err);
    }
  }

  if (!token) {
    return (
      <main>
        <h1>TestPilot AI</h1>
        <input type="email" placeholder="Email" value={email} onChange={e => setEmail(e.target.value)} />
        <input type="password" placeholder="Password (8+ characters)" value={password} onChange={e => setPassword(e.target.value)} />
        <button onClick={() => auth("login")}>Login</button>
        <button onClick={() => auth("signup")}>Signup</button>
        <p>{message}</p>
      </main>
    );
  }

  return (
    <main>
      <h1>TestPilot AI</h1>
      <button onClick={logout}>Logout</button>
      <input value={url} onChange={e => setUrl(e.target.value)} placeholder="https://..." />
      <button onClick={startScan} disabled={message === "Scanning..."}>Scan</button>
      <p>{message}</p>
      {report && <h2>Total: {report.total} | Passed: {report.passed} | Failed: {report.failed}</h2>}
      <h3>History</h3>
      <ul>
        {history.map(h => (
          <li key={h.id}>{h.website}: {h.total} checks, {h.failed} failed</li>
        ))}
      </ul>
    </main>
  );
}