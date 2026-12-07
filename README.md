# 🚚 LogiTrack Enterprise Logistics & Operations Dashboard

An interactive, SQL-powered enterprise logistics analytics dashboard built with **Streamlit**, **SQLite**, **Pandas**, and **Plotly**. Designed to monitor end-to-end supply chain operations, delivery bottlenecks, driver workload, fleet capacity utilization, and customer satisfaction.

---

## ✨ Key Features

- **Dynamic SQL-Driven Filtering:** Filter all metrics and charts in real time by **Shipment Date Range**, **Warehouse**, **Route Type**, **Delivery Status**, **Vehicle Type**, and **Shipment Priority** using parameterized SQL queries.
- **6 Dedicated Analytical Views:**
  1. **📊 Business Overview:** Executive KPI scorecard (Total Shipments, Total Deliveries, Avg Delay Hours, Avg Customer Rating vs. 4.0 target, and Delivery Success Rate), shipment volume by priority tier, and top states by delivery volume.
  2. **🚚 Delivery Analysis:** Delivery status breakdown, average delay hours by route type, monthly volume vs. delay trends, and origin warehouse bottleneck identification.
  3. **🧑‍✈️ Driver Performance:** Top 10 drivers by rating, driver experience tier analysis (Junior to Expert), and fleet workload distribution.
  4. **🛣️ Vehicle & Route Analysis:** Fleet capacity utilization (`weight_kg / capacity_kg`), top delayed city corridors, and route distance vs. delay scatter analysis.
  5. **⭐ Customer Feedback:** Star rating distribution (1–5), rating correlation with delivery status, and monthly customer sentiment trends against the 4.0 target.
  6. **🗄️ SQL Queries:** Interactive catalog of the 10 core SQL queries powering the dashboard with live query execution previews.
- **Actionable Insight Callouts:** Each analytical view includes structured **Observation**, **Interpretation**, and **Business Impact** summaries.

---

## 🗂️ Project Structure

```text
├── dashboard-working-tabs.py        # Main Streamlit dashboard application
├── logistics_enterprise_system1.db  # Relational SQLite database (shipments, deliveries, drivers, vehicles, warehouses, routes, feedback)
├── requirements.txt                 # Python dependencies
└── README.md                        # Project documentation
```

---

## 🛠️ Tech Stack

- **Frontend & App Framework:** [Streamlit](https://streamlit.io/)
- **Database:** SQLite (`sqlite3`)
- **Data Manipulation:** [Pandas](https://pandas.pydata.org/)
- **Interactive Visualizations:** [Plotly Express & Graph Objects](https://plotly.com/python/)

---

## 🚀 Local Setup & Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/<your-username>/<your-repo-name>.git
   cd <your-repo-name>
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the Streamlit dashboard:**
   ```bash
   streamlit run dashboard-working-tabs.py
   ```

4. Open the local URL shown in your terminal (typically `http://localhost:8501`).

---

## ☁️ Deployment on Streamlit Community Cloud

1. Push `dashboard-working-tabs.py`, `logistics_enterprise_system1.db`, `requirements.txt`, and `README.md` to a GitHub repository.
2. Sign in to [share.streamlit.io](https://share.streamlit.io) with your GitHub account.
3. Click **Create app**, select your repository and branch (`main`), set **Main file path** to `dashboard-working-tabs.py`, and click **Deploy**.

---

## 🗄️ Database Schema Overview

The dashboard joins seven relational tables inside `logistics_enterprise_system1.db`:
- `shipments` — Core shipment records, timestamps, weights, and priority tiers
- `deliveries` — Delivery status (`delivered`, `delayed`, `cancelled`, etc.), actual timestamps, and delay hours
- `drivers` — Driver profiles, years of experience, and baseline ratings
- `vehicles` — Vehicle types and maximum load capacities (`capacity_kg`)
- `warehouses` — Origin warehouse names, cities, and states
- `routes` — Origin/destination corridors, route types, and distances (`distance_km`)
- `feedback` — Customer ratings (1–5 stars) and feedback timestamps
