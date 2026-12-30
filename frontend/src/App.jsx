import { useEffect, useState } from "react";
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
} from "recharts";
import { getHealth, predictRevenue, askRag } from "./api/stockpulse";

export default function App() {
  const [health, setHealth] = useState("checking");
  const [inputs, setInputs] = useState({
    lag_1: 12000,
    lag_2: 11000,
    roll_mean_3: 11500,
  });
  const [chartData, setChartData] = useState([]);
  const [predictStatus, setPredictStatus] = useState("");

  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [askStatus, setAskStatus] = useState("");

  useEffect(() => {
    getHealth()
      .then(() => setHealth("online"))
      .catch(() => setHealth("offline"));
  }, []);

  async function handlePredict(e) {
    e.preventDefault();
    setPredictStatus("loading");
    try {
      const payload = {
        lag_1: Number(inputs.lag_1),
        lag_2: Number(inputs.lag_2),
        roll_mean_3: Number(inputs.roll_mean_3),
      };
      const data = await predictRevenue(payload);
      const predicted =
        data.predicted_revenue ?? data.prediction ?? data.revenue ?? 0;

      setChartData([
        { label: "Lag 2", revenue: payload.lag_2 },
        { label: "Lag 1", revenue: payload.lag_1 },
        { label: "Roll Mean 3", revenue: payload.roll_mean_3 },
        { label: "Forecast", revenue: Number(predicted) },
      ]);
      setPredictStatus("ready");
    } catch (err) {
      setPredictStatus(err.message || "Predict failed");
    }
  }

  async function handleAsk(e) {
    e.preventDefault();
    if (!question.trim()) {
      setAskStatus("Pehle koi sawaal likho.");
      return;
    }
    setAskStatus("loading");
    setAnswer("");
    try {
      const data = await askRag(question.trim());
      setAnswer(data.answer || JSON.stringify(data));
      setAskStatus("ready");
    } catch (err) {
      setAskStatus(err.message || "Ask failed");
    }
  }

  return (
    <main style={{ maxWidth: 900, margin: "2rem auto", fontFamily: "sans-serif" }}>
      <h1>StockPulse Lite — Revenue Forecast</h1>
      <p>Status: <strong>{health}</strong></p>
      <p style={{ fontSize: 13, opacity: 0.8 }}>
        Revenue-only estimates (Online Retail II). No profit, margin, or COGS claims.
      </p>

      <form onSubmit={handlePredict} style={{ display: "flex", gap: 8, marginBottom: 16 }}>
        <input
          type="number"
          value={inputs.lag_1}
          onChange={(e) => setInputs({ ...inputs, lag_1: e.target.value })}
          placeholder="lag_1"
        />
        <input
          type="number"
          value={inputs.lag_2}
          onChange={(e) => setInputs({ ...inputs, lag_2: e.target.value })}
          placeholder="lag_2"
        />
        <input
          type="number"
          value={inputs.roll_mean_3}
          onChange={(e) => setInputs({ ...inputs, roll_mean_3: e.target.value })}
          placeholder="roll_mean_3"
        />
        <button type="submit">Predict Revenue</button>
      </form>

      {predictStatus && predictStatus !== "ready" && <p>{predictStatus}</p>}

      <div style={{ width: "100%", height: 300, marginBottom: 28 }}>
        <ResponsiveContainer>
          <BarChart data={chartData}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="label" />
            <YAxis />
            <Tooltip />
            <Bar dataKey="revenue" />
          </BarChart>
        </ResponsiveContainer>
      </div>

      <section>
        <h2>Assistant (/ask)</h2>
        <form onSubmit={handleAsk} style={{ display: "flex", gap: 8 }}>
          <input
            style={{ flex: 1 }}
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="Ask about KPIs or ML limitations..."
          />
          <button type="submit">Ask</button>
        </form>
        {askStatus && <p>{askStatus}</p>}
        {answer && <pre style={{ whiteSpace: "pre-wrap" }}>{answer}</pre>}
      </section>
    </main>
  );
}