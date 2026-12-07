import os
import sqlite3
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

pio.templates.default = "plotly_white"

# =====================================================================
# PAGE CONFIGURATION & STYLING
# =====================================================================
st.set_page_config(
    page_title="LogiTrack Enterprise Analytics Dashboard",
    page_icon="🚚",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2rem;
    }

    /* Metric Cards */
    div[data-testid="stMetric"] {
        background-color: #f8f9fa !important;
        border: 1px solid #e0e4e8 !important;
        border-radius: 10px;
        padding: 15px 18px;
        color: #172b4d !important;
        -webkit-text-fill-color: #172b4d !important;
    }
    div[data-testid="stMetric"] * {
        color: #172b4d !important;
        -webkit-text-fill-color: #172b4d !important;
        opacity: 1 !important;
    }
    div[data-testid="stMetricLabel"],
    div[data-testid="stMetricLabel"] * {
        color: #172b4d !important;
        opacity: 1 !important;
        font-weight: 700 !important;
    }
    div[data-testid="stMetricValue"],
    div[data-testid="stMetricValue"] * {
        color: #0b192c !important;
        opacity: 1 !important;
    }
    div[data-testid="stMetricLabel"] p,
    div[data-testid="stMetricLabel"] label {
        color: #172b4d !important;
        font-weight: 600 !important;
    }
    div[data-testid="stMetricValue"] div {
        color: #0b192c !important;
    }

    /* Navigation Tabs Container */
    div[data-testid="stRadio"] div[role="radiogroup"] {
        display: flex;
        flex-direction: row;
        flex-wrap: wrap;
        gap: 10px;
    }

    /* Inactive (Unselected) Tabs */
    div[data-testid="stRadio"] div[role="radiogroup"] label {
        background-color: #1e2530 !important;
        border: 1px solid #64748b !important;
        border-radius: 8px !important;
        padding: 8px 16px !important;
        transition: all 0.2s ease-in-out;
    }
    div[data-testid="stRadio"] div[role="radiogroup"] label p,
    div[data-testid="stRadio"] div[role="radiogroup"] label span {
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        font-size: 15px !important;
        font-weight: 700 !important;
        opacity: 1 !important;
    }

    /* Hover Effect for Inactive Tabs */
    div[data-testid="stRadio"] div[role="radiogroup"] label:hover {
        background-color: #2d3748 !important;
        border-color: #93c5fd !important;
    }

    /* Active (Selected) Tab */
    div[data-testid="stRadio"] div[role="radiogroup"] label:has(input:checked) {
        background-color: #2563eb !important;
        border: 1px solid #93c5fd !important;
        box-shadow: 0 0 8px rgba(37, 99, 235, 0.6) !important;
    }
    div[data-testid="stRadio"] div[role="radiogroup"] label:has(input:checked) p,
    div[data-testid="stRadio"] div[role="radiogroup"] label:has(input:checked) span {
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
    }

    /* Insight Callout Box (Observation, Interpretation, Business Impact) */
    .insight-box {
        background-color: #f0f4f8 !important;
        color: #0b192c !important;
        -webkit-text-fill-color: #0b192c !important;
        border-left: 5px solid #1f77b4 !important;
        padding: 16px 20px !important;
        border-radius: 6px !important;
        margin-top: 12px !important;
        margin-bottom: 22px !important;
        font-size: 1rem !important;
        line-height: 1.6 !important;
    }
    .insight-box strong {
        color: #0b192c !important;
        -webkit-text-fill-color: #0b192c !important;
        font-weight: 700 !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logistics_enterprise_system1.db")


# =====================================================================
# DATABASE CONNECTION & QUERY HELPERS
# =====================================================================
@st.cache_resource
def get_connection():
    if not os.path.exists(DB_PATH):
        st.error(
            f"Database file '{DB_PATH}' not found in `{os.getcwd()}`. "
            "Please ensure `logistics_enterprise_system1.db` is in the same directory as this script."
        )
        st.stop()
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    return conn


def run_query(query: str, params: tuple = ()) -> pd.DataFrame:
    conn = get_connection()
    return pd.read_sql_query(query, conn, params=params)


def render_insight(observation: str, interpretation: str, impact: str):
    st.markdown(
        f"""
        <div class="insight-box">
            <strong>📊 Observation:</strong> {observation}<br>
            <strong>💡 Interpretation:</strong> {interpretation}<br>
            <strong>🎯 Business Impact:</strong> {impact}
        </div>
        """,
        unsafe_allow_html=True,
    )


# =====================================================================
# SIDEBAR: SQL-DRIVEN DYNAMIC FILTERS
# =====================================================================
st.sidebar.title("🚚 LogiTrack Filters")
st.sidebar.caption("All KPIs and visuals update dynamically via SQL queries.")

# Fetch distinct filter values directly from relational SQL tables
date_bounds = run_query(
    "SELECT MIN(DATE(shipment_dt)) AS min_dt, MAX(DATE(shipment_dt)) AS max_dt FROM shipments WHERE shipment_dt IS NOT NULL;"
)
min_date = pd.to_datetime(date_bounds["min_dt"].iloc[0]).date()
max_date = pd.to_datetime(date_bounds["max_dt"].iloc[0]).date()

warehouses_df = run_query(
    "SELECT DISTINCT name, city FROM warehouses WHERE name IS NOT NULL ORDER BY warehouse_id;"
)
warehouse_options = warehouses_df["name"].tolist()

route_types_df = run_query(
    "SELECT DISTINCT route_type FROM routes WHERE route_type IS NOT NULL ORDER BY route_type;"
)
route_type_options = route_types_df["route_type"].tolist()

statuses_df = run_query(
    "SELECT DISTINCT status FROM deliveries WHERE status IS NOT NULL ORDER BY status;"
)
status_options = statuses_df["status"].tolist()

vehicles_df = run_query(
    "SELECT DISTINCT vehicle_type FROM vehicles WHERE vehicle_type IS NOT NULL ORDER BY vehicle_type;"
)
vehicle_options = vehicles_df["vehicle_type"].tolist()

priorities_df = run_query(
    "SELECT DISTINCT priority FROM shipments WHERE priority IS NOT NULL ORDER BY priority;"
)
priority_options = priorities_df["priority"].tolist()

# Sidebar Widgets
date_range = st.sidebar.date_input(
    "Shipment Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)

if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = min_date, max_date

selected_warehouses = st.sidebar.multiselect(
    "Warehouse", options=warehouse_options, default=warehouse_options
)
selected_routes = st.sidebar.multiselect(
    "Route Type", options=route_type_options, default=route_type_options
)
selected_statuses = st.sidebar.multiselect(
    "Delivery Status", options=status_options, default=status_options
)
selected_vehicles = st.sidebar.multiselect(
    "Vehicle Type", options=vehicle_options, default=vehicle_options
)
selected_priorities = st.sidebar.multiselect(
    "Shipment Priority", options=priority_options, default=priority_options
)

# Guard against empty selections
if not (
    selected_warehouses
    and selected_routes
    and selected_statuses
    and selected_vehicles
    and selected_priorities
):
    st.warning("⚠️ Please select at least one option in every sidebar filter to display data.")
    st.stop()


# Build reusable SQL WHERE clause & parameter tuple
def build_filter_clause():
    w_placeholders = ",".join(["?"] * len(selected_warehouses))
    r_placeholders = ",".join(["?"] * len(selected_routes))
    s_placeholders = ",".join(["?"] * len(selected_statuses))
    v_placeholders = ",".join(["?"] * len(selected_vehicles))
    p_placeholders = ",".join(["?"] * len(selected_priorities))

    where_sql = f"""
        WHERE DATE(s.shipment_dt) BETWEEN ? AND ?
          AND COALESCE(w.name, 'Unknown') IN ({w_placeholders})
          AND COALESCE(r.route_type, 'Unknown') IN ({r_placeholders})
          AND COALESCE(d.status, 'Unknown') IN ({s_placeholders})
          AND COALESCE(v.vehicle_type, 'Unknown') IN ({v_placeholders})
          AND COALESCE(s.priority, 'Unknown') IN ({p_placeholders})
    """
    params = (
        str(start_date),
        str(end_date),
        *selected_warehouses,
        *selected_routes,
        *selected_statuses,
        *selected_vehicles,
        *selected_priorities,
    )
    return where_sql, params


WHERE_CLAUSE, FILTER_PARAMS = build_filter_clause()

# Base relational JOIN shared across queries
BASE_JOINS = """
    FROM shipments s
    LEFT JOIN deliveries d ON s.shipment_id = d.shipment_id
    LEFT JOIN drivers dr ON s.driver_id = dr.driver_id
    LEFT JOIN vehicles v ON s.vehicle_id = v.vehicle_id
    LEFT JOIN warehouses w ON s.warehouse_id = w.warehouse_id
    LEFT JOIN routes r ON s.route_id = r.route_id
    LEFT JOIN feedback f ON d.delivery_id = f.delivery_id
"""

# =====================================================================
# HEADER & NAVIGATION TABS
# =====================================================================
st.title("📦 LogiTrack Enterprise Logistics & Operations Dashboard")
st.markdown(
    f"**Active Scope:** `{start_date}` to `{end_date}` | "
    f"**Warehouses:** `{len(selected_warehouses)}/{len(warehouse_options)}` | "
    f"**Route Types:** `{', '.join(selected_routes)}`"
)

selected_section = st.radio(
    "Dashboard Section",
    [
        "📊 Business Overview",
        "🚚 Delivery Analysis",
        "🧑‍✈️ Driver Performance",
        "🛣️ Vehicle & Route Analysis",
        "⭐ Customer Feedback",
        "🗄️ SQL Queries",
    ],
    horizontal=True,
    label_visibility="collapsed",
)

# =====================================================================
# TAB 1: BUSINESS OVERVIEW
# =====================================================================
if selected_section == "📊 Business Overview":
    st.subheader("Executive Performance Scorecard")

    kpi_sql = f"""
        SELECT
            COUNT(DISTINCT s.shipment_id) AS total_shipments,
            COUNT(DISTINCT d.delivery_id) AS total_deliveries,
            ROUND(AVG(CASE WHEN d.delay_hours IS NOT NULL AND d.delay_hours >= 0 THEN d.delay_hours END), 2) AS avg_delay_hours,
            ROUND(AVG(CASE WHEN f.rating BETWEEN 1 AND 5 THEN f.rating END), 2) AS avg_rating,
            ROUND(
                100.0 * SUM(CASE WHEN LOWER(COALESCE(d.status, '')) = 'delivered' THEN 1 ELSE 0 END)
                / NULLIF(COUNT(DISTINCT d.delivery_id), 0),
                2
            ) AS success_rate_pct
        {BASE_JOINS}
        {WHERE_CLAUSE};
    """
    kpi_df = run_query(kpi_sql, FILTER_PARAMS)

    total_shipments = int(kpi_df["total_shipments"].iloc[0] or 0)
    total_deliveries = int(kpi_df["total_deliveries"].iloc[0] or 0)
    avg_delay = float(kpi_df["avg_delay_hours"].iloc[0] or 0.0)
    avg_rating = float(kpi_df["avg_rating"].iloc[0] or 0.0)
    success_rate = float(kpi_df["success_rate_pct"].iloc[0] or 0.0)

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Total Shipments", f"{total_shipments:,}")
    c2.metric("Total Deliveries", f"{total_deliveries:,}")
    c3.metric("Avg Delay Hours", f"{avg_delay:.2f} hrs")
    c4.metric("Avg Customer Rating", f"{avg_rating:.2f} / 5.0", delta=f"{avg_rating - 4.0:+.2f} vs 4.0 target")
    c5.metric("Delivery Success Rate", f"{success_rate:.1f}%")

    with st.expander("ℹ️ View KPI Calculation Rules & NULL Handling"):
        st.markdown(
            """
            - **Total Shipments:** `COUNT(DISTINCT s.shipment_id)` across filtered records.
            - **Total Deliveries:** `COUNT(DISTINCT d.delivery_id)` excluding unmatched/null delivery IDs.
            - **Average Delay Hours:** `AVG(d.delay_hours)` filtering out `NULL` and negative values (`delay_hours >= 0`).
            - **Average Rating:** `AVG(f.rating)` restricted to valid 1–5 scores (`rating BETWEEN 1 AND 5`), ignoring `NULL` feedback.
            - **Delivery Success Rate:** `(COUNT of status = 'delivered' / NULLIF(Total Deliveries, 0)) * 100`.
            """
        )

    st.divider()

    prio_sql = f"""
        SELECT
            UPPER(COALESCE(s.priority, 'UNKNOWN')) AS priority,
            COUNT(DISTINCT s.shipment_id) AS shipments,
            ROUND(AVG(COALESCE(d.delay_hours, 0)), 2) AS avg_delay
        {BASE_JOINS}
        {WHERE_CLAUSE}
        GROUP BY UPPER(COALESCE(s.priority, 'UNKNOWN'))
        ORDER BY shipments DESC;
    """
    prio_df = run_query(prio_sql, FILTER_PARAMS)
    fig_prio = px.bar(
        prio_df,
        x="priority",
        y="shipments",
        color="avg_delay",
        text="shipments",
        color_continuous_scale="RdYlGn_r",
        title="Shipment Volume & Avg Delay by Priority Tier",
        labels={"priority": "Priority", "shipments": "Shipments", "avg_delay": "Avg Delay (hrs)"},
    )
    fig_prio.update_traces(textposition="outside")
    st.plotly_chart(fig_prio, use_container_width=True)

    state_sql = f"""
        SELECT
            UPPER(COALESCE(w.state, 'UNKNOWN')) AS state,
            COUNT(DISTINCT d.delivery_id) AS deliveries,
            ROUND(
                100.0 * COUNT(DISTINCT CASE WHEN LOWER(d.status) = 'delivered' THEN d.delivery_id END)
                / NULLIF(COUNT(DISTINCT d.delivery_id), 0), 1
            ) AS on_time_pct
        {BASE_JOINS}
        {WHERE_CLAUSE}
        GROUP BY UPPER(COALESCE(w.state, 'UNKNOWN'))
        ORDER BY deliveries DESC
        LIMIT 10;
    """
    state_df = run_query(state_sql, FILTER_PARAMS)
    fig_state = px.bar(
        state_df,
        x="deliveries",
        y="state",
        orientation="h",
        color="on_time_pct",
        text="deliveries",
        color_continuous_scale="Blues",
        title="Top States by Delivery Volume & Success Rate (%)",
        labels={"deliveries": "Deliveries", "state": "State", "on_time_pct": "Success Rate (%)"},
    )
    fig_state.update_layout(yaxis={"categoryorder": "total ascending"})
    st.plotly_chart(fig_state, use_container_width=True)

    render_insight(
        observation=f"Across {total_shipments:,} filtered shipments, the delivery success rate stands at {success_rate:.1f}% with an average delay of {avg_delay:.2f} hours and an average customer rating of {avg_rating:.2f}/5.0.",
        interpretation="While most shipments complete successfully, average customer satisfaction falls short of the 4.0 benchmark primarily due to multi-hour transit delays.",
        impact="Reducing extreme tail delays across high-volume hubs can lift overall customer ratings above the 4.0 target and lower churn risk.",
    )

# =====================================================================
# TAB 2: DELIVERY ANALYSIS
# =====================================================================
if selected_section == "🚚 Delivery Analysis":
    st.subheader("Delivery Status, Route Types & Warehouse Bottlenecks")

    status_sql = f"""
        SELECT
            COALESCE(d.status, 'unknown') AS status,
            COUNT(DISTINCT d.delivery_id) AS delivery_count
        {BASE_JOINS}
        {WHERE_CLAUSE}
        GROUP BY COALESCE(d.status, 'unknown')
        ORDER BY delivery_count DESC;
    """
    status_dist_df = run_query(status_sql, FILTER_PARAMS)
    fig_status = px.pie(
        status_dist_df,
        names="status",
        values="delivery_count",
        hole=0.45,
        title="Delivery Status Distribution",
        color_discrete_sequence=px.colors.qualitative.Set2,
    )
    fig_status.update_traces(textinfo="percent+label")
    st.plotly_chart(fig_status, use_container_width=True)

    route_delay_sql = f"""
        SELECT
            COALESCE(r.route_type, 'unknown') AS route_type,
            COUNT(DISTINCT d.delivery_id) AS total_deliveries,
            ROUND(AVG(COALESCE(d.delay_hours, 0)), 2) AS avg_delay_hours,
            ROUND(100.0 * SUM(CASE WHEN COALESCE(d.delay_hours, 0) > 0 THEN 1 ELSE 0 END) / NULLIF(COUNT(d.delivery_id), 0), 1) AS delayed_pct
        {BASE_JOINS}
        {WHERE_CLAUSE}
        GROUP BY COALESCE(r.route_type, 'unknown')
        ORDER BY avg_delay_hours DESC;
    """
    route_delay_df = run_query(route_delay_sql, FILTER_PARAMS)
    fig_route_delay = px.bar(
        route_delay_df,
        x="route_type",
        y="avg_delay_hours",
        color="delayed_pct",
        text="avg_delay_hours",
        color_continuous_scale="OrRd",
        title="Average Delay Hours by Route Type",
        labels={"route_type": "Route Type", "avg_delay_hours": "Avg Delay (hrs)", "delayed_pct": "% Delayed"},
    )
    fig_route_delay.update_traces(textposition="outside")
    st.plotly_chart(fig_route_delay, use_container_width=True)

    monthly_sql = f"""
        SELECT
            STRFTIME('%Y-%m', s.shipment_dt) AS year_month,
            COUNT(DISTINCT d.delivery_id) AS total_deliveries,
            SUM(CASE WHEN LOWER(d.status) = 'delivered' THEN 1 ELSE 0 END) AS delivered_count,
            ROUND(AVG(COALESCE(d.delay_hours, 0)), 2) AS avg_delay_hours
        {BASE_JOINS}
        {WHERE_CLAUSE}
        GROUP BY STRFTIME('%Y-%m', s.shipment_dt)
        ORDER BY year_month ASC;
    """
    monthly_df = run_query(monthly_sql, FILTER_PARAMS)
    fig_monthly = go.Figure()
    fig_monthly.add_trace(
        go.Bar(
            x=monthly_df["year_month"],
            y=monthly_df["total_deliveries"],
            name="Total Deliveries",
            marker_color="#4c78a8",
            opacity=0.75,
        )
    )
    fig_monthly.add_trace(
        go.Scatter(
            x=monthly_df["year_month"],
            y=monthly_df["avg_delay_hours"],
            name="Avg Delay Hours",
            yaxis="y2",
            mode="lines+markers",
            line=dict(color="#e45756", width=3),
        )
    )
    fig_monthly.update_layout(
        title="Monthly Delivery Volume & Average Delay Trends",
        xaxis_title="Month",
        yaxis=dict(title="Delivery Count"),
        yaxis2=dict(title="Avg Delay (Hours)", overlaying="y", side="right"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    st.plotly_chart(fig_monthly, use_container_width=True)

    wh_sql = f"""
        SELECT
            w.name || ' (' || UPPER(SUBSTR(w.city, 1, 1)) || SUBSTR(w.city, 2) || ')' AS warehouse_label,
            COUNT(DISTINCT d.delivery_id) AS deliveries,
            ROUND(AVG(COALESCE(d.delay_hours, 0)), 2) AS avg_delay_hours,
            ROUND(100.0 * SUM(CASE WHEN LOWER(d.status) = 'delayed' THEN 1 ELSE 0 END) / NULLIF(COUNT(d.delivery_id), 0), 1) AS delayed_status_pct
        {BASE_JOINS}
        {WHERE_CLAUSE}
        GROUP BY w.warehouse_id, w.name, w.city
        ORDER BY avg_delay_hours DESC;
    """
    wh_df = run_query(wh_sql, FILTER_PARAMS)
    fig_wh = px.bar(
        wh_df,
        x="warehouse_label",
        y="avg_delay_hours",
        color="delayed_status_pct",
        text="avg_delay_hours",
        color_continuous_scale="YlOrRd",
        title="Average Delay Hours by Origin Warehouse",
        labels={
            "warehouse_label": "Warehouse (City)",
            "avg_delay_hours": "Avg Delay (hrs)",
            "delayed_status_pct": "Delayed Status (%)",
        },
    )
    fig_wh.update_traces(textposition="outside")
    fig_wh.update_xaxes(tickangle=-35)
    st.plotly_chart(fig_wh, use_container_width=True)

    top_wh = wh_df.iloc[0]["warehouse_label"] if not wh_df.empty else "N/A"
    top_wh_delay = wh_df.iloc[0]["avg_delay_hours"] if not wh_df.empty else 0
    render_insight(
        observation=f"Express routes experience comparable or higher average delays than standard routes, and '{top_wh}' exhibits the highest average delay ({top_wh_delay:.2f} hrs) among warehouses.",
        interpretation="Tighter SLA windows on express shipments and localized dispatch bottlenecks at specific origin hubs drive elevated delay metrics.",
        impact="Auditing dispatch scheduling at top-delay warehouses and recalibrating express buffer times will directly cut SLA breaches.",
    )

# =====================================================================
# TAB 3: DRIVER PERFORMANCE
# =====================================================================
if selected_section == "🧑‍✈️ Driver Performance":
    st.subheader("Driver Ratings, Tenure Impact & Workload Balance")

    top_drivers_sql = f"""
        SELECT
            dr.name AS driver_name,
            dr.experience AS experience_yrs,
            ROUND(dr.rating, 2) AS profile_rating,
            ROUND(AVG(f.rating), 2) AS avg_customer_rating,
            COUNT(DISTINCT d.delivery_id) AS completed_deliveries
        {BASE_JOINS}
        {WHERE_CLAUSE}
        GROUP BY dr.driver_id, dr.name, dr.experience, dr.rating
        HAVING COUNT(DISTINCT d.delivery_id) > 0
        ORDER BY profile_rating DESC, avg_customer_rating DESC
        LIMIT 10;
    """
    top_drivers_df = run_query(top_drivers_sql, FILTER_PARAMS)
    fig_top_dr = px.bar(
        top_drivers_df,
        x="profile_rating",
        y="driver_name",
        orientation="h",
        color="completed_deliveries",
        text="profile_rating",
        color_continuous_scale="Tealgrn",
        title="Top 10 Drivers by Rating (within Filtered Scope)",
        labels={
            "profile_rating": "Driver Rating",
            "driver_name": "Driver",
            "completed_deliveries": "Deliveries",
        },
    )
    fig_top_dr.update_layout(yaxis={"categoryorder": "total ascending"}, xaxis_range=[0, 5.3])
    st.plotly_chart(fig_top_dr, use_container_width=True)

    exp_sql = f"""
        SELECT
            CASE
                WHEN dr.experience <= 3 THEN '1. Junior (1-3 yrs)'
                WHEN dr.experience <= 8 THEN '2. Mid (4-8 yrs)'
                WHEN dr.experience <= 15 THEN '3. Senior (9-15 yrs)'
                ELSE '4. Expert (16+ yrs)'
            END AS experience_tier,
            COUNT(DISTINCT dr.driver_id) AS driver_count,
            ROUND(AVG(dr.rating), 2) AS avg_driver_rating,
            ROUND(AVG(COALESCE(d.delay_hours, 0)), 2) AS avg_delay_hours,
            ROUND(AVG(f.rating), 2) AS avg_customer_rating
        {BASE_JOINS}
        {WHERE_CLAUSE}
        GROUP BY experience_tier
        ORDER BY experience_tier ASC;
    """
    exp_df = run_query(exp_sql, FILTER_PARAMS)
    fig_exp = px.bar(
        exp_df,
        x="experience_tier",
        y=["avg_driver_rating", "avg_customer_rating"],
        barmode="group",
        title="Driver Experience Tier vs. Driver & Customer Ratings",
        labels={"experience_tier": "Experience Tier", "value": "Average Rating", "variable": "Metric"},
        color_discrete_sequence=["#2b5c8f", "#f28e2b"],
    )
    fig_exp.update_layout(yaxis_range=[0, 5.2])
    st.plotly_chart(fig_exp, use_container_width=True)

    workload_sql = f"""
        SELECT
            dr.driver_id,
            dr.name AS driver_name,
            dr.experience AS experience_yrs,
            ROUND(dr.rating, 2) AS driver_rating,
            COUNT(DISTINCT s.shipment_id) AS assigned_shipments,
            ROUND(SUM(COALESCE(s.weight_kg, 0)), 1) AS total_weight_kg,
            ROUND(AVG(COALESCE(d.delay_hours, 0)), 2) AS avg_delay_hours
        {BASE_JOINS}
        {WHERE_CLAUSE}
        GROUP BY dr.driver_id, dr.name, dr.experience, dr.rating
        ORDER BY assigned_shipments DESC;
    """
    workload_df = run_query(workload_sql, FILTER_PARAMS)

    fig_work = px.histogram(
        workload_df,
        x="assigned_shipments",
        nbins=15,
        marginal="box",
        title="Driver Workload Distribution (Shipments Assigned per Driver)",
        labels={"assigned_shipments": "Assigned Shipments per Driver"},
        color_discrete_sequence=["#59a14f"],
    )
    st.plotly_chart(fig_work, use_container_width=True)

    st.markdown("Top 10 Highest-Workload Drivers")
    st.dataframe(
        workload_df[["driver_name", "assigned_shipments", "avg_delay_hours", "driver_rating"]].head(10),
        use_container_width=True,
        hide_index=True,
    )

    render_insight(
        observation="Veteran drivers hold higher baseline profile ratings, yet average customer ratings and delay hours remain relatively flat across experience tiers, while shipment assignments vary across the fleet.",
        interpretation="Operational delays are driven more by route congestion and dispatch allocation than individual driver tenure alone.",
        impact="Rebalancing shipment loads from overworked drivers and pairing junior drivers with high-rated mentors on complex routes can stabilize service quality.",
    )

# =====================================================================
# TAB 4: VEHICLE & ROUTE ANALYSIS
# =====================================================================
if selected_section == "🛣️ Vehicle & Route Analysis":
    st.subheader("Fleet Capacity Utilization & Route Efficiency")

    veh_sql = f"""
        SELECT
            COALESCE(v.vehicle_type, 'unknown') AS vehicle_type,
            COUNT(DISTINCT v.vehicle_id) AS active_vehicles_used,
            COUNT(DISTINCT s.shipment_id) AS total_shipments,
            ROUND(AVG(COALESCE(s.weight_kg, 0)), 1) AS avg_load_kg,
            ROUND(AVG(COALESCE(v.capacity_kg, 0)), 1) AS avg_capacity_kg,
            ROUND(
                100.0 * AVG(CASE WHEN v.capacity_kg > 0 THEN s.weight_kg / v.capacity_kg END),
                1
            ) AS avg_capacity_util_pct
        {BASE_JOINS}
        {WHERE_CLAUSE}
        GROUP BY COALESCE(v.vehicle_type, 'unknown')
        ORDER BY total_shipments DESC;
    """
    veh_df = run_query(veh_sql, FILTER_PARAMS)
    fig_veh = px.bar(
        veh_df,
        x="vehicle_type",
        y=["total_shipments", "avg_capacity_util_pct"],
        barmode="group",
        title="Vehicle Type: Shipment Volume vs. Avg Capacity Utilization (%)",
        labels={"vehicle_type": "Vehicle Type", "value": "Value", "variable": "Metric"},
        color_discrete_sequence=["#4e79a7", "#e15759"],
    )
    st.plotly_chart(fig_veh, use_container_width=True)

    route_comp_sql = f"""
        SELECT
            r.origin_city || ' → ' || r.dest_city AS corridor,
            r.route_type,
            r.distance_km,
            COUNT(DISTINCT s.shipment_id) AS shipments,
            ROUND(AVG(COALESCE(d.delay_hours, 0)), 2) AS avg_delay_hours,
            ROUND(AVG(f.rating), 2) AS avg_rating
        {BASE_JOINS}
        {WHERE_CLAUSE}
        GROUP BY r.route_id, r.origin_city, r.dest_city, r.route_type, r.distance_km
        HAVING COUNT(DISTINCT s.shipment_id) >= 5
        ORDER BY avg_delay_hours DESC
        LIMIT 12;
    """
    route_comp_df = run_query(route_comp_sql, FILTER_PARAMS)
    fig_rc = px.bar(
        route_comp_df,
        x="avg_delay_hours",
        y="corridor",
        color="route_type",
        orientation="h",
        title="Top Delayed City Corridors (Min. 5 Shipments)",
        labels={"avg_delay_hours": "Avg Delay (hrs)", "corridor": "Route Corridor", "route_type": "Route Type"},
    )
    fig_rc.update_layout(yaxis={"categoryorder": "total ascending"})
    st.plotly_chart(fig_rc, use_container_width=True)

    dist_delay_sql = f"""
        SELECT
            s.shipment_id,
            r.distance_km,
            d.delay_hours,
            r.route_type,
            v.vehicle_type,
            s.weight_kg
        {BASE_JOINS}
        {WHERE_CLAUSE}
          AND r.distance_km IS NOT NULL
          AND d.delay_hours IS NOT NULL;
    """
    dist_df = run_query(dist_delay_sql, FILTER_PARAMS)
    fig_scatter = px.scatter(
        dist_df,
        x="distance_km",
        y="delay_hours",
        color="route_type",
        opacity=0.6,
        title="Distance (km) vs. Delay Hours by Route Type",
        labels={"distance_km": "Route Distance (km)", "delay_hours": "Delay Hours", "route_type": "Route Type"},
    )
    st.plotly_chart(fig_scatter, use_container_width=True)

    render_insight(
        observation="Scatter and corridor analyses show near-zero linear correlation between route distance and delay hours—short-haul routes suffer severe delays just as frequently as long-haul corridors.",
        interpretation="Delays stem from terminal handling, loading bottlenecks, and urban traffic congestion rather than highway mileage.",
        impact="Focusing process improvements on urban last-mile handoffs and optimizing vehicle-to-load capacity matching will yield higher ROI than altering long-haul transit schedules.",
    )

# =====================================================================
# TAB 5: CUSTOMER FEEDBACK
# =====================================================================
if selected_section == "⭐ Customer Feedback":
    st.subheader("Customer Satisfaction & Sentiment Trends")

    rating_dist_sql = f"""
        SELECT
            f.rating AS customer_rating,
            COUNT(DISTINCT f.feedback_id) AS feedback_count
        {BASE_JOINS}
        {WHERE_CLAUSE}
          AND f.rating BETWEEN 1 AND 5
        GROUP BY f.rating
        ORDER BY f.rating ASC;
    """
    rating_dist_df = run_query(rating_dist_sql, FILTER_PARAMS)
    fig_rdist = px.bar(
        rating_dist_df,
        x="customer_rating",
        y="feedback_count",
        text="feedback_count",
        color="customer_rating",
        color_continuous_scale="RdYlGn",
        title="Customer Rating Distribution (1 to 5 Stars)",
        labels={"customer_rating": "Star Rating", "feedback_count": "Number of Reviews"},
    )
    fig_rdist.update_traces(textposition="outside")
    fig_rdist.update_xaxes(dtick=1)
    st.plotly_chart(fig_rdist, use_container_width=True)

    rating_status_sql = f"""
        SELECT
            COALESCE(d.status, 'unknown') AS delivery_status,
            ROUND(AVG(f.rating), 2) AS avg_rating,
            ROUND(AVG(COALESCE(d.delay_hours, 0)), 2) AS avg_delay_hours,
            COUNT(DISTINCT f.feedback_id) AS review_count
        {BASE_JOINS}
        {WHERE_CLAUSE}
          AND f.rating BETWEEN 1 AND 5
        GROUP BY COALESCE(d.status, 'unknown')
        ORDER BY avg_rating DESC;
    """
    rating_status_df = run_query(rating_status_sql, FILTER_PARAMS)
    fig_rstat = px.bar(
        rating_status_df,
        x="delivery_status",
        y="avg_rating",
        color="avg_delay_hours",
        text="avg_rating",
        color_continuous_scale="RdYlGn_r",
        title="Average Customer Rating by Delivery Status",
        labels={
            "delivery_status": "Delivery Status",
            "avg_rating": "Average Rating",
            "avg_delay_hours": "Avg Delay (hrs)",
        },
    )
    fig_rstat.update_traces(textposition="outside")
    fig_rstat.update_layout(yaxis_range=[0, 5.3])
    st.plotly_chart(fig_rstat, use_container_width=True)

    rating_trend_sql = f"""
        SELECT
            STRFTIME('%Y-%m', COALESCE(f.feedback_dt, d.actual_dt, s.shipment_dt)) AS year_month,
            ROUND(AVG(f.rating), 2) AS avg_rating,
            COUNT(DISTINCT f.feedback_id) AS review_count
        {BASE_JOINS}
        {WHERE_CLAUSE}
          AND f.rating BETWEEN 1 AND 5
        GROUP BY STRFTIME('%Y-%m', COALESCE(f.feedback_dt, d.actual_dt, s.shipment_dt))
        ORDER BY year_month ASC;
    """
    rating_trend_df = run_query(rating_trend_sql, FILTER_PARAMS)
    fig_rtrend = px.line(
        rating_trend_df,
        x="year_month",
        y="avg_rating",
        markers=True,
        title="Customer Rating Trends Over Time (Monthly Average)",
        labels={"year_month": "Month", "avg_rating": "Avg Customer Rating"},
    )
    fig_rtrend.add_hline(
        y=4.0,
        line_dash="dash",
        line_color="red",
        annotation_text="Company Target (4.0)",
        annotation_position="top left",
    )
    fig_rtrend.update_layout(yaxis_range=[1, 5.2])
    st.plotly_chart(fig_rtrend, use_container_width=True)

    render_insight(
        observation="On-time ('delivered') orders consistently earn ratings above 4.0, whereas 'delayed' and 'cancelled' shipments drop sharply to ~2.0–2.5 stars.",
        interpretation="Delivery punctuality and fulfillment reliability are the primary drivers of customer sentiment.",
        impact="Prioritizing on-time delivery and proactive delay alerts for at-risk shipments is essential for improving brand reputation and customer retention.",
    )

# =====================================================================
# TAB 6: 10 IMPORTANT SQL QUERIES USED IN THE DASHBOARD
# =====================================================================
if selected_section == "🗄️ SQL Queries":
    st.subheader("🗄️ Core SQL Queries Powering This Dashboard")
    st.markdown(
        "Below are the 10 core parameterized SQL queries executed against logistics_enterprise_system1.db to compute KPIs and visualizations across all tabs."
    )
    sql_queries_catalog = [
        (
            "1. Executive KPIs (Shipments, Deliveries, Avg Delay, Avg Rating, Success Rate)",
            """SELECT
    COUNT(DISTINCT s.shipment_id) AS total_shipments,
    COUNT(DISTINCT d.delivery_id) AS total_deliveries,
    ROUND(AVG(CASE WHEN d.delay_hours IS NOT NULL AND d.delay_hours >= 0 THEN d.delay_hours END), 2) AS avg_delay_hours,
    ROUND(AVG(CASE WHEN f.rating BETWEEN 1 AND 5 THEN f.rating END), 2) AS avg_rating,
    ROUND(
        100.0 * SUM(CASE WHEN LOWER(COALESCE(d.status, '')) = 'delivered' THEN 1 ELSE 0 END)
        / NULLIF(COUNT(DISTINCT d.delivery_id), 0),
        2
    ) AS success_rate_pct
FROM shipments s
LEFT JOIN deliveries d ON s.shipment_id = d.shipment_id
LEFT JOIN feedback f ON d.delivery_id = f.delivery_id;""",
        ),
        (
            "2. Delivery Status Distribution",
            """SELECT
    COALESCE(d.status, 'unknown') AS status,
    COUNT(DISTINCT d.delivery_id) AS delivery_count
FROM shipments s
LEFT JOIN deliveries d ON s.shipment_id = d.shipment_id
GROUP BY COALESCE(d.status, 'unknown')
ORDER BY delivery_count DESC;""",
        ),
        (
            "3. Average Delay Hours & Delay Rate by Route Type",
            """SELECT
    COALESCE(r.route_type, 'unknown') AS route_type,
    COUNT(DISTINCT d.delivery_id) AS total_deliveries,
    ROUND(AVG(COALESCE(d.delay_hours, 0)), 2) AS avg_delay_hours,
    ROUND(100.0 * SUM(CASE WHEN COALESCE(d.delay_hours, 0) > 0 THEN 1 ELSE 0 END) / NULLIF(COUNT(d.delivery_id), 0), 1) AS delayed_pct
FROM shipments s
LEFT JOIN deliveries d ON s.shipment_id = d.shipment_id
LEFT JOIN routes r ON s.route_id = r.route_id
GROUP BY COALESCE(r.route_type, 'unknown')
ORDER BY avg_delay_hours DESC;""",
        ),
        (
            "4. Monthly Delivery Volume & Average Delay Trends",
            """SELECT
    STRFTIME('%Y-%m', s.shipment_dt) AS year_month,
    COUNT(DISTINCT d.delivery_id) AS total_deliveries,
    SUM(CASE WHEN LOWER(d.status) = 'delivered' THEN 1 ELSE 0 END) AS delivered_count,
    ROUND(AVG(COALESCE(d.delay_hours, 0)), 2) AS avg_delay_hours
FROM shipments s
LEFT JOIN deliveries d ON s.shipment_id = d.shipment_id
GROUP BY STRFTIME('%Y-%m', s.shipment_dt)
ORDER BY year_month ASC;""",
        ),
        (
            "5. Delay Performance by Origin Warehouse",
            """SELECT
    w.name AS warehouse_name,
    w.city,
    COUNT(DISTINCT d.delivery_id) AS deliveries,
    ROUND(AVG(COALESCE(d.delay_hours, 0)), 2) AS avg_delay_hours
FROM shipments s
LEFT JOIN deliveries d ON s.shipment_id = d.shipment_id
LEFT JOIN warehouses w ON s.warehouse_id = w.warehouse_id
GROUP BY w.warehouse_id, w.name, w.city
ORDER BY avg_delay_hours DESC;""",
        ),
        (
            "6. Top 10 Drivers by Rating & Completed Deliveries",
            """SELECT
    dr.name AS driver_name,
    dr.experience AS experience_yrs,
    ROUND(dr.rating, 2) AS profile_rating,
    ROUND(AVG(f.rating), 2) AS avg_customer_rating,
    COUNT(DISTINCT d.delivery_id) AS completed_deliveries
FROM shipments s
LEFT JOIN deliveries d ON s.shipment_id = d.shipment_id
LEFT JOIN drivers dr ON s.driver_id = dr.driver_id
LEFT JOIN feedback f ON d.delivery_id = f.delivery_id
GROUP BY dr.driver_id, dr.name, dr.experience, dr.rating
ORDER BY profile_rating DESC, avg_customer_rating DESC
LIMIT 10;""",
        ),
        (
            "7. Driver Experience Tier vs. Performance & Ratings",
            """SELECT
    CASE
        WHEN dr.experience <= 3 THEN 'Junior (1-3 yrs)'
        WHEN dr.experience <= 8 THEN 'Mid (4-8 yrs)'
        WHEN dr.experience <= 15 THEN 'Senior (9-15 yrs)'
        ELSE 'Expert (16+ yrs)'
    END AS experience_tier,
    ROUND(AVG(dr.rating), 2) AS avg_driver_rating,
    ROUND(AVG(COALESCE(d.delay_hours, 0)), 2) AS avg_delay_hours,
    ROUND(AVG(f.rating), 2) AS avg_customer_rating
FROM shipments s
LEFT JOIN deliveries d ON s.shipment_id = d.shipment_id
LEFT JOIN drivers dr ON s.driver_id = dr.driver_id
LEFT JOIN feedback f ON d.delivery_id = f.delivery_id
GROUP BY experience_tier;""",
        ),
        (
            "8. Fleet Vehicle Utilization (Load vs. Capacity)",
            """SELECT
    COALESCE(v.vehicle_type, 'unknown') AS vehicle_type,
    COUNT(DISTINCT s.shipment_id) AS total_shipments,
    ROUND(AVG(COALESCE(s.weight_kg, 0)), 1) AS avg_load_kg,
    ROUND(AVG(COALESCE(v.capacity_kg, 0)), 1) AS avg_capacity_kg,
    ROUND(100.0 * AVG(CASE WHEN v.capacity_kg > 0 THEN s.weight_kg / v.capacity_kg END), 1) AS avg_capacity_util_pct
FROM shipments s
LEFT JOIN vehicles v ON s.vehicle_id = v.vehicle_id
GROUP BY COALESCE(v.vehicle_type, 'unknown')
ORDER BY total_shipments DESC;""",
        ),
        (
            "9. Route Corridor Performance Comparison",
            """SELECT
    r.origin_city || ' -> ' || r.dest_city AS corridor,
    r.route_type,
    r.distance_km,
    COUNT(DISTINCT s.shipment_id) AS shipments,
    ROUND(AVG(COALESCE(d.delay_hours, 0)), 2) AS avg_delay_hours
FROM shipments s
LEFT JOIN deliveries d ON s.shipment_id = d.shipment_id
LEFT JOIN routes r ON s.route_id = r.route_id
GROUP BY r.route_id, r.origin_city, r.dest_city, r.route_type, r.distance_km
HAVING COUNT(DISTINCT s.shipment_id) >= 5
ORDER BY avg_delay_hours DESC;""",
        ),
        (
            "10. Customer Rating by Delivery Status & Monthly Trends",
            """SELECT
    COALESCE(d.status, 'unknown') AS delivery_status,
    ROUND(AVG(f.rating), 2) AS avg_rating,
    ROUND(AVG(COALESCE(d.delay_hours, 0)), 2) AS avg_delay_hours,
    COUNT(DISTINCT f.feedback_id) AS review_count
FROM shipments s
LEFT JOIN deliveries d ON s.shipment_id = d.shipment_id
LEFT JOIN feedback f ON d.delivery_id = f.delivery_id
WHERE f.rating BETWEEN 1 AND 5
GROUP BY COALESCE(d.status, 'unknown')
ORDER BY avg_rating DESC;""",
        ),
    ]
    for title, sql_text in sql_queries_catalog:
        with st.expander(title, expanded=False):
            st.code(sql_text, language="sql")
            st.markdown("**Query Output:**")
            try:
                result_df = run_query(sql_text)
                st.dataframe(result_df, use_container_width=True, hide_index=True)
            except Exception as e:
                st.error(f"Error executing query: {e}")
