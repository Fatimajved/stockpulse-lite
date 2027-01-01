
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
import "./App.css";

const initialInputs = {
  lag_1: 12000,
  lag_2: 11000,
  roll_mean_3: 11500,
};

const formatNumber = (value) =>
  Number(value).toLocaleString("en-US", {
    maximumFractionDigits: 2,
  });

export default function App() {
  const [health, setHealth] = useState("checking");
  const [inputs, setInputs] = useState(initialInputs);
  const [chartData, setChartData] = useState([]);
  const [forecast, setForecast] = useState(null);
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
    setForecast(null);

    try {
      const payload = {
        lag_1: Number(inputs.lag_1),
        lag_2: Number(inputs.lag_2),
        roll_mean_3: Number(inputs.roll_mean_3),
      };

      const data = await predictRevenue(payload);
      const predicted =
        data.predicted_revenue ?? data.prediction ?? data.revenue ?? 0;

      const result = Number(predicted);

      setForecast(result);
      setChartData([
        { label: "Lag 2", revenue: payload.lag_2 },
        { label: "Lag 1", revenue: payload.lag_1 },
        { label: "Roll Mean 3", revenue: payload.roll_mean_3 },
        { label: "Forecast", revenue: result },
      ]);
      setPredictStatus("ready");
    } catch (err) {
      setPredictStatus(err.message || "Prediction failed");
    }
  }

  async function handleAsk(e) {
    e.preventDefault();

    if (!question.trim()) {
      setAskStatus("Please enter a question first.");
      return;
    }

    setAskStatus("loading");
    setAnswer("");

    try {
      const data = await askRag(question.trim());
      setAnswer(data.answer || JSON.stringify(data, null, 2));
      setAskStatus("ready");
    } catch (err) {
      setAskStatus(err.message || "Assistant request failed");
    }
  }

  return (
    <main className="dashboard">
      <header className="topbar">
        <div className="brand">
          <div className="brand-mark">SP</div>
          <div>
            <h1>StockPulse Lite</h1>
            <p>Retail intelligence dashboard</p>
          </div>
        </div>

        <div className={`status-pill ${health}`}>
          <span className="status-dot" />
          API {health}
        </div>
      </header>

      <section className="welcome-section">
        <div>
          <p className="eyebrow">OVERVIEW</p>
          <h2>Revenue Forecast</h2>
          <p className="welcome-text">
            Explore revenue estimates using historical sales features.
          </p>
        </div>
        <div className="scope-note">
          <span className="scope-icon">i</span>
          Revenue-only estimates · Online Retail II
        </div>
      </section>

      <section className="metric-grid">
        <article className="metric-card">
          <p>Previous period (Lag 1)</p>
          <h3>{formatNumber(inputs.lag_1)}</h3>
          <span>Input value</span>
        </article>

        <article className="metric-card">
          <p>Two periods ago (Lag 2)</p>
          <h3>{formatNumber(inputs.lag_2)}</h3>
          <span>Input value</span>
        </article>

        <article className="metric-card">
          <p>Rolling mean (3)</p>
          <h3>{formatNumber(inputs.roll_mean_3)}</h3>
          <span>Input value</span>
        </article>

        <article className="metric-card forecast-card">
          <p>Predicted revenue</p>
          <h3>{forecast === null ? "—" : formatNumber(forecast)}</h3>
          <span>{forecast === null ? "Run a forecast to see result" : "Model estimate"}</span>
        </article>
      </section>

      <section className="panel forecast-panel">
        <div className="panel-heading">
          <div>
            <p className="eyebrow">MACHINE LEARNING</p>
            <h3>Revenue prediction</h3>
            <p className="panel-description">
              Enter the historical features to generate a revenue estimate.
            </p>
          </div>
          <span className="panel-tag">Linear Regression</span>
        </div>

        <form className="prediction-form" onSubmit={handlePredict}>
          <label>
            Lag 1
            <input
              type="number"
              value={inputs.lag_1}
              onChange={(e) =>
                setInputs({ ...inputs, lag_1: e.target.value })
              }
              required
            />
          </label>

          <label>
            Lag 2
            <input
              type="number"
              value={inputs.lag_2}
              onChange={(e) =>
                setInputs({ ...inputs, lag_2: e.target.value })
              }
              required
            />
          </label>

          <label>
            Rolling Mean 3
            <input
              type="number"
              value={inputs.roll_mean_3}
              onChange={(e) =>
                setInputs({ ...inputs, roll_mean_3: e.target.value })
              }
              required
            />
          </label>

          <button className="primary-button" type="submit" disabled={predictStatus === "loading"}>
            {predictStatus === "loading" ? "Predicting..." : "Generate forecast"}
          </button>
        </form>

        {predictStatus && predictStatus !== "ready" && predictStatus !== "loading" && (
          <p className="error-message">{predictStatus}</p>
        )}

        <div className="chart-heading">
          <h4>Input values vs forecast</h4>
          <span>Revenue estimate</span>
        </div>

        <div className="chart-container">
          {chartData.length > 0 ? (
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData} margin={{ top: 12, right: 12, left: 0, bottom: 4 }}>
                <CartesianGrid stroke="#26364b" strokeDasharray="4 4" vertical={false} />
                <XAxis
                  dataKey="label"
                  tick={{ fill: "#a9b8cc", fontSize: 12 }}
                  axisLine={false}
                  tickLine={false}
                />
                <YAxis
                  tick={{ fill: "#a9b8cc", fontSize: 12 }}
                  axisLine={false}
                  tickLine={false}
                  tickFormatter={(value) => formatNumber(value)}
                />
                <Tooltip
                  contentStyle={{
                    background: "#111e30",
                    border: "1px solid #34445a",
                    borderRadius: "10px",
                    color: "#fff",
                  }}
                  formatter={(value) => [formatNumber(value), "Revenue"]}
                />
                <Bar dataKey="revenue" fill="#55c6b0" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div className="empty-chart">
              <div className="empty-chart-icon">↗</div>
              <h4>Your forecast will appear here</h4>
              <p>Enter the three input values and generate a prediction.</p>
            </div>
          )}
        </div>
      </section>

      <section className="panel assistant-panel">
        <div className="panel-heading">
          <div>
            <p className="eyebrow">KNOWLEDGE ASSISTANT</p>
            <h3>Ask StockPulse</h3>
            <p className="panel-description">
              Ask questions about retail KPIs and machine learning limitations.
            </p>
          </div>
          <span className="assistant-icon">✦</span>
        </div>

        <form className="assistant-form" onSubmit={handleAsk}>
          <input
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="e.g. What are the revenue KPIs in this project?"
          />
          <button className="primary-button" type="submit" disabled={askStatus === "loading"}>
            {askStatus === "loading" ? "Asking..." : "Ask assistant"}
          </button>
        </form>

        {askStatus && (
          <p className={askStatus === "ready" ? "success-message" : "assistant-status"}>
            {askStatus === "ready"
              ? "Answer generated successfully"
              : askStatus === "loading"
                ? "Finding relevant information..."
                : askStatus}
          </p>
        )}

        {answer && (
          <div className="answer-box">
            <h4>Assistant response</h4>
            <pre>{answer}</pre>
          </div>
        )}
      </section>

      <footer className="dashboard-footer">
        <span>StockPulse Lite · Data Science Project</span>
        <span>Revenue-only analysis · Online Retail II</span>
      </footer>
    </main>
  );
}
