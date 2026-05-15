# 📈 Fund Portfolio Dashboard

A fully interactive **Dash web application** for monitoring fictional investment funds and their clients.
This project simulates the kind of internal tool a small fund-management firm might use to track fund performance, individual client portfolios, and firm-wide summary metrics.

> **Live demo:** https://ky-dashboard-81095b11a301.herokuapp.com  
> All data shown is **demo / mockup data** — no real client information appears in the application.

---

## 📊 Overview

The dashboard ties together three layers of an asset-management workflow into one navigable site:
- Present each **fund** with its own marketing-style performance page.
- Track each **client's portfolio**, top-ups, and per-fund returns.
- Surface **firm-wide insights** — total invested capital, earnings, and fund-level comparisons.
- Provide a built-in **live currency converter** for cross-currency context.

Built with **Plotly Dash**, **Pandas**, and **Plotly**, with **Google Sheets** as the editable data source.

---

## 🧩 Key Features

### 🔹 Home Page
- Three clickable fund banners linking to individual fund pages.
- **Live currency converter** powered by the Frankfurter API — pick any two currencies, swap directions, and view a historical exchange-rate chart.
- Global market commentary and an investment-philosophy panel.

### 🔹 Fund Pages (Titancore, Bridgevision, Pendulumstone)
- KPI cards for **total client investments**, **cumulative fund growth**, and **average monthly return**.
- **Monthly net-return bar chart** with positive / negative colour coding.
- **Cumulative-returns line chart** over the full track record.
- **Monthly returns table** (years × months + yearly totals column).
- Marketing cards highlighting the fund's strategy and team.

### 🔹 Customer Page
- Client selector with full **client profile card** (ID, name, member since, # of funds).
- Per-fund stats: inception date, inception amount, current value, return %, holding duration.
- **Top-up history** and a per-fund portfolio-growth chart.

### 🔹 Summary Page
- Firm-level KPIs: total invested capital, total client earnings, average portfolio return.
- **Investment-by-fund pie chart** and a **2017–2021 cumulative-growth line chart**.
- Per-fund **cumulative and average yearly returns** breakdowns.
- Clientele insights: **top-10 investment amounts** and **fund-level average client investment**.

---

## ⚙️ Data & Methodology

- **Source:** Google Sheets via the `gspread` API — three worksheets (`initial inception`, `top up`, `fund`).
- **Scope:** Three demo funds (Titancore, Bridgevision, Pendulumstone) with monthly net returns from 2017–2021.
- **Calculations:** Cumulative returns via compounded monthly net returns; per-client portfolio value derived from inception amount, top-ups, and the fund's return series.
- **Live FX:** Currency list and historical rates pulled from the [Frankfurter API](https://www.frankfurter.app/).
- **Refresh:** Customer and Summary pages re-fetch the sheet on each visit, so edits appear without redeploying.

---

## 🚀 Tech Stack

| Layer | Tools |
|-------|-------|
| **Frontend** | Plotly Dash, Dash Bootstrap Components (LUX theme) |
| **Backend** | Flask (via Dash) |
| **Data** | Pandas, NumPy |
| **Visualization** | Plotly Express, Plotly Graph Objects |
| **Data Source** | Google Sheets (`gspread` + `oauth2client`) |
| **External API** | Frankfurter (live FX rates) |
| **Deployment** | Gunicorn + Heroku |
| **Version Control** | Git & GitHub |

---

## 💻 Local Setup & Running the App

1. **Clone the repository**
   ```bash
   git clone https://github.com/<your-username>/fund-portfolio-dashboard.git
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv .venv
   source .venv/bin/activate   # on macOS/Linux
   .venv\Scripts\activate      # on Windows
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Add credentials**
   - `creds.json` — Google service-account key with read access to the `portfolio data` Google Sheet.
   - `.env` — set `DATABASE_URI` if wiring up an optional SQL backend.

5. **Run the app**
   ```bash
   python application.py
   ```

Then open http://127.0.0.1:8050 in your browser.