# 📊 StockPulse Lite

**An AI-Powered Retail Revenue Analytics and Forecasting Dashboard**

StockPulse Lite is a data science project designed to analyze retail transaction data, visualize revenue trends, predict future revenue, and provide AI-powered answers to questions about retail business data.

The project combines data analysis, machine learning, a FastAPI backend, and a React-based interactive dashboard into one application.

## 🚀 Features

- **Data Analysis:** Data cleaning, preprocessing, and Exploratory Data Analysis (EDA) using Pandas and NumPy.
- **Revenue Visualization:** Interactive charts and visual representations of retail revenue data.
- **Revenue Prediction:** Machine learning-based revenue forecasting using Scikit-learn.
- **AI Knowledge Assistant:** Ask questions about project KPIs and ML limitations using a document-based RAG assistant.
- **KPI API:** Backend endpoint for retrieving retail KPI information.
- **Transactions API:** Retrieve transaction records with search, category, and pagination parameters.
- **Interactive Dashboard:** Responsive React frontend with Recharts visualizations.
- **API Integration:** Frontend communicates with the FastAPI backend.

## 🛠️ Tech Stack

| Area | Technologies |
|---|---|
| Programming | Python |
| Data Analysis | Pandas, NumPy |
| Visualization | Matplotlib, Seaborn, Recharts |
| Machine Learning | Scikit-learn |
| Backend | FastAPI |
| Frontend | React, Vite, CSS |
| AI Assistant | Retrieval-Augmented Generation (RAG) |
| Deployment | Vercel |
| Version Control | Git, GitHub |

## 📁 Project Structure

```text
stockpulse-lite/
│
├── backend/
│   ├── data/
│   │   └── transactions.csv
│   ├── docs/
│   ├── models/
│   ├── main.py
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   │   └── stockpulse.js
│   │   ├── App.jsx
│   │   └── App.css
│   ├── package.json
│   └── .env.local
│
├── DEPLOY_LINKS.md
└── README.md
```

## 📈 Machine Learning

StockPulse Lite uses a Scikit-learn regression model to estimate revenue based on historical revenue features.

**Model Features:**
- `lag_1`
- `lag_2`
- `roll_mean_3`

The model uses a chronological train-test split to evaluate forecasting performance.

**Important:** The project provides revenue-only estimates based on the Online Retail II dataset. It does not calculate profit, margins, or Cost of Goods Sold (COGS).

## 🤖 AI Knowledge Assistant

The AI Knowledge Assistant helps users understand project-specific retail KPIs and machine learning limitations.

It uses project documentation as its knowledge source and provides references to supporting documents where available.

## 🔗 API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Check backend health |
| POST | `/predict` | Generate revenue predictions |
| POST | `/ask` | Ask the AI Knowledge Assistant |
| GET | `/api/kpis` | Retrieve KPI information |
| GET | `/api/transactions` | Retrieve transaction records |

The transactions endpoint supports search, category, and pagination parameters.

## 💻 Run Locally

### 1. Clone the Repository

```bash
git clone https://github.com/Fatimajved/stockpulse-lite.git
cd stockpulse-lite
```

### 2. Start the Backend

```bash
cd backend
pip install -r requirements.txt
python -m uvicorn main:app --reload
```

Backend runs at:

`http://127.0.0.1:8000`

API documentation:

`http://127.0.0.1:8000/docs`

### 3. Start the Frontend

Open another terminal:

```bash
cd frontend
npm install
```

Create a `.env.local` file inside the frontend folder:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

Start the development server:

```bash
npm run dev
```

Frontend runs at:

`http://localhost:5173`

## 🌐 Live Deployment

- **Frontend:** https://stockpulse-lite-k4ii.vercel.app
- **Backend:** https://stockpulse-lite-backend.vercel.app
- **API Documentation:** https://stockpulse-lite-backend.vercel.app/docs

## 👩‍💻 Team Contributions

This project was developed collaboratively.

- **Fatima Javed:** Frontend dashboard development, React UI, styling, visualization integration, and deployment.
- **Ayesha Javed:** Backend API development, transaction data integration, KPI endpoints, and RAG-related backend components.

Both team members contributed to the development and integration of StockPulse Lite.

## 🎯 Project Objective

The main objective of StockPulse Lite is to demonstrate how data science, machine learning, and AI-powered tools can be combined to build an interactive retail analytics application.

---

**StockPulse Lite — Turning Retail Data into Insights.**
