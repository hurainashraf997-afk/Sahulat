import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# ---------------------------- PAGE SETUP ----------------------------
st.set_page_config(
    page_title="Sahulat 10 | Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE_DIR = Path(__file__).parent

# ---------------------------- DATA ----------------------------
@st.cache_data
def load_data():
    files = {
        "customers": "customers_cleaned.csv",
        "bookings": "bookings_cleaned.csv",
        "payments": "payments_cleaned.csv",
    }
    missing = [f for f in files.values() if not (BASE_DIR / f).exists()]
    if missing:
        raise FileNotFoundError(
            "Missing file(s): " + ", ".join(missing) +
            ". Keep all CSV files in the same folder as app.py."
        )

    customers = pd.read_csv(BASE_DIR / files["customers"])
    bookings = pd.read_csv(BASE_DIR / files["bookings"])
    payments = pd.read_csv(BASE_DIR / files["payments"])

    for frame, cols in [
        (customers, ["signup_date"]),
        (bookings, ["booked_at", "scheduled_for"]),
        (payments, ["paid_at"]),
    ]:
        for col in cols:
            if col in frame.columns:
                frame[col] = pd.to_datetime(frame[col], errors="coerce")

    for col in ["quoted_price_pkr"]:
        if col in bookings.columns:
            bookings[col] = pd.to_numeric(bookings[col], errors="coerce")
    if "amount_pkr" in payments.columns:
        payments["amount_pkr"] = pd.to_numeric(payments["amount_pkr"], errors="coerce")
    if "is_flagged_fraud" in payments.columns:
        payments["is_flagged_fraud"] = pd.to_numeric(payments["is_flagged_fraud"], errors="coerce")

    if "status" in bookings.columns:
        bookings["status_display"] = (
            bookings["status"].astype("string").str.strip().str.lower()
            .replace({
                "completed": "Completed", "pending": "Pending",
                "cancelled": "Cancelled", "canceled": "Cancelled",
                "no-show": "No-show", "in progress": "In Progress"
            }).fillna("Unknown")
        )
    if "method" in payments.columns:
        payments["method_display"] = (
            payments["method"].astype("string").str.strip()
            .replace({
                "Jazzcash": "JazzCash", "Jazz Cash": "JazzCash",
                "jazzcash": "JazzCash", "jazz cash": "JazzCash",
                "easypaisa": "Easypaisa", "raast": "Raast",
                "card": "Card", "cash on service": "Cash On Service",
                "sahulat wallet": "Sahulat Wallet"
            }).fillna("Unknown")
        )
    if "city" in customers.columns:
        customers["city_display"] = (
            customers["city"].astype("string").str.strip()
            .replace({"KHI": "Karachi", "khi": "Karachi"}).fillna("Unknown")
        )
    return customers, bookings, payments


try:
    customers, bookings, payments = load_data()
except Exception as e:
    st.error(f"Unable to load dashboard data: {e}")
    st.stop()

# ---------------------------- DESIGN ----------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');
:root { --green:#123d2c; --green2:#1d6246; --mint:#e8f1eb; --ink:#17231d; --muted:#718078; }
html, body, [class*="css"] { font-family:'DM Sans', sans-serif; }
.stApp { background:#f5f7f5; color:var(--ink); }
[data-testid="stSidebar"] { background:#102f24; border-right:1px solid #234a39; }
[data-testid="stSidebar"] * { color:#f4f8f5 !important; }
[data-testid="stSidebar"] [data-baseweb="select"] > div { background:#1c4333; border:1px solid #426653; }
[data-testid="stSidebar"] label { color:#d9e8de !important; font-weight:600; }
.block-container { padding-top:2rem; padding-bottom:2.5rem; max-width:1500px; }
h1,h2,h3 { color:#153d2d; letter-spacing:-.5px; }
.hero {
  background:linear-gradient(115deg,#123d2c 0%,#1d6246 100%);
  padding:28px 32px; border-radius:20px; color:white; margin-bottom:22px;
  box-shadow:0 10px 28px rgba(18,61,44,.12);
}
.hero h1 { color:white !important; font-size:30px; margin:0 0 6px 0; font-weight:800; }
.hero p { color:#d9e9df; margin:0; font-size:14px; }
.eyebrow { color:#b8d4c2; text-transform:uppercase; font-size:10px; font-weight:800; letter-spacing:2px; margin-bottom:9px; }
.kpi {
  background:white; border:1px solid #e4ebe6; border-radius:16px;
  padding:17px 18px; min-height:112px; box-shadow:0 3px 12px rgba(22,48,34,.035);
}
.kpi-label { color:#718078; font-size:12px; font-weight:600; margin-bottom:9px; }
.kpi-value { color:#153d2d; font-size:25px; font-weight:800; line-height:1.15; }
.kpi-foot { color:#829087; font-size:11px; margin-top:7px; }
.section-head { font-size:19px; font-weight:800; color:#173e2e; margin:22px 0 4px 0; }
.section-sub { color:#829087; font-size:12px; margin-bottom:14px; }
.panel { background:white; border:1px solid #e5ece7; border-radius:16px; padding:16px 18px; }
div[data-testid="stPlotlyChart"] { background:white; border:1px solid #e5ece7; border-radius:16px; padding:8px; }
div[data-testid="stDataFrame"] { border:1px solid #e5ece7; border-radius:12px; }
.stButton button { background:#1d6246; color:white; border-radius:9px; border:0; }
hr { border-color:#e4ebe6; }
footer { visibility:hidden; }
</style>
""", unsafe_allow_html=True)

# ---------------------------- SIDEBAR NAVIGATION ----------------------------
with st.sidebar:
    logo_candidates = ["saylani_logo.png", "saylani_logo.jpg", "logo.png", "logo.jpg"]
    logo_path = next((BASE_DIR / f for f in logo_candidates if (BASE_DIR / f).exists()), None)
    if logo_path:
        st.image(str(logo_path), width=175)
    else:
        st.markdown("<div style='font-size:25px;font-weight:800;letter-spacing:-1px'>SAHULAT <span style='color:#9bc9aa'>10</span></div>", unsafe_allow_html=True)
    st.caption("BUSINESS INTELLIGENCE")
    st.markdown("---")
    st.markdown("**WORKSPACE**")
    page = st.selectbox(
        "Select dashboard section",
        ["Overview", "Customer Analytics", "Booking Analytics", "Payments & Revenue", "Data Quality"],
        label_visibility="visible"
    )
    st.markdown("---")
    st.markdown("**FILTERS**")
    st.caption("These filters update the connected booking and payment insights.")

# ---------------------------- FILTERS ----------------------------
bookings_filtered = bookings.copy()
if "booked_at" in bookings.columns and bookings["booked_at"].notna().any():
    valid_dates = bookings["booked_at"].dropna()
    dmin, dmax = valid_dates.min().date(), valid_dates.max().date()
    date_range = st.sidebar.date_input(
        "Booking date range", value=(dmin, dmax), min_value=dmin, max_value=dmax
    )
    if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
        start, end = date_range
        bookings_filtered = bookings_filtered[
            bookings_filtered["booked_at"].dt.date.between(start, end)
        ]

if "area" in bookings_filtered.columns:
    areas = sorted(bookings["area"].dropna().astype(str).unique().tolist())
    chosen_areas = st.sidebar.multiselect("Area", areas, default=areas)
    bookings_filtered = bookings_filtered[bookings_filtered["area"].astype(str).isin(chosen_areas)]

if "status_display" in bookings_filtered.columns:
    statuses = sorted(bookings["status_display"].dropna().unique().tolist())
    chosen_status = st.sidebar.multiselect("Booking status", statuses, default=statuses)
    bookings_filtered = bookings_filtered[bookings_filtered["status_display"].isin(chosen_status)]

booking_ids = set(bookings_filtered["booking_id"].astype(str)) if "booking_id" in bookings_filtered else set()
payments_filtered = payments[payments["booking_id"].astype(str).isin(booking_ids)].copy() if "booking_id" in payments else payments.copy()

if "method_display" in payments_filtered.columns:
    methods = sorted(payments["method_display"].dropna().unique().tolist())
    chosen_methods = st.sidebar.multiselect("Payment method", methods, default=methods)
    payments_filtered = payments_filtered[payments_filtered["method_display"].isin(chosen_methods)]

customer_ids = set(bookings_filtered["customer_id"].dropna().astype(str)) if "customer_id" in bookings_filtered else set()
customers_filtered = customers[customers["customer_id"].astype(str).isin(customer_ids)].copy() if "customer_id" in customers else customers.copy()

revenue = payments_filtered["amount_pkr"].sum() if "amount_pkr" in payments_filtered else 0
fraud_count = int((payments_filtered["is_flagged_fraud"] == 1).sum()) if "is_flagged_fraud" in payments_filtered else 0

def money(value):
    return f"₨ {value:,.0f}"

def kpi(label, value, foot="Based on current filters"):
    st.markdown(
        f"<div class='kpi'><div class='kpi-label'>{label}</div>"
        f"<div class='kpi-value'>{value}</div><div class='kpi-foot'>{foot}</div></div>",
        unsafe_allow_html=True
    )

def chart_layout(fig):
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="white",
        font=dict(family="DM Sans", color="#52645a", size=12),
        title=dict(font=dict(size=15, color="#173e2e"), x=0.02),
        margin=dict(l=18, r=18, t=55, b=25),
        legend=dict(orientation="h", y=-0.2),
    )
    fig.update_xaxes(showgrid=False, linecolor="#e8eee9")
    fig.update_yaxes(gridcolor="#edf1ee", zeroline=False)
    return fig

def show_chart(fig):
    st.plotly_chart(chart_layout(fig), use_container_width=True, config={"displayModeBar": False})

# ---------------------------- HEADER ----------------------------
titles = {
    "Overview": ("Business overview", "A clear snapshot of customers, bookings and payment activity."),
    "Customer Analytics": ("Customer intelligence", "Understand who your customers are and where they are located."),
    "Booking Analytics": ("Booking performance", "Explore booking activity, status, channels and service areas."),
    "Payments & Revenue": ("Payments & revenue", "Review payment methods, recorded amounts and flagged transactions."),
    "Data Quality": ("Data quality centre", "Validation checks and data consistency across the three datasets."),
}
title, subtitle = titles[page]
st.markdown(
    f"<div class='hero'><div class='eyebrow'>SAHULAT 10 • ANALYTICS PORTAL</div>"
    f"<h1>{title}</h1><p>{subtitle}</p></div>",
    unsafe_allow_html=True
)

# ---------------------------- KPI STRIP ----------------------------
if page != "Data Quality":
    cols = st.columns(4)
    with cols[0]: kpi("CUSTOMERS", f"{len(customers_filtered):,}", "Linked to selected bookings")
    with cols[1]: kpi("BOOKINGS", f"{len(bookings_filtered):,}", "Selected booking records")
    with cols[2]: kpi("PAYMENTS", f"{len(payments_filtered):,}", "Payments linked to selection")
    with cols[3]: kpi("PAYMENT TOTAL", money(revenue), "Sum of recorded payment amounts")
    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

# ---------------------------- PAGES ----------------------------
if page == "Overview":
    st.markdown("<div class='section-head'>Performance at a glance</div><div class='section-sub'>Key patterns from the selected records</div>", unsafe_allow_html=True)
    a, b = st.columns(2)
    with a:
        if not bookings_filtered.empty and "status_display" in bookings_filtered:
            data = bookings_filtered["status_display"].value_counts().rename_axis("Status").reset_index(name="Bookings")
            fig = px.bar(data, x="Status", y="Bookings", color="Status", text_auto=True,
                         title="Bookings by status", color_discrete_sequence=["#1d6246","#78a88a","#c2d7c9","#e0a65a","#9aada1"])
            fig.update_layout(showlegend=False)
            show_chart(fig)
        else: st.info("No booking status data for this selection.")
    with b:
        if not payments_filtered.empty and "method_display" in payments_filtered:
            data = payments_filtered["method_display"].value_counts().rename_axis("Payment method").reset_index(name="Payments")
            fig = px.pie(data, names="Payment method", values="Payments", hole=.62,
                         title="Payment method mix", color_discrete_sequence=["#174d37","#4d8a68","#8eb99d","#c5d9ca","#d9a65b"])
            fig.update_traces(textposition="inside", textinfo="percent")
            show_chart(fig)
        else: st.info("No payment method data for this selection.")
    if not payments_filtered.empty and {"method_display","amount_pkr"}.issubset(payments_filtered.columns):
        data = payments_filtered.groupby("method_display", as_index=False)["amount_pkr"].sum().sort_values("amount_pkr", ascending=True)
        fig = px.bar(data, x="amount_pkr", y="method_display", orientation="h", text_auto=".2s",
                     title="Recorded payment amount by method", labels={"amount_pkr":"Amount (PKR)","method_display":"Payment method"},
                     color_discrete_sequence=["#1d6246"])
        show_chart(fig)
    st.caption("Payment total is the sum of payment records; it is not necessarily completed-booking revenue.")

elif page == "Customer Analytics":
    st.markdown("<div class='section-head'>Customer profile</div><div class='section-sub'>Customer counts are based on the customer dataset unless stated otherwise.</div>", unsafe_allow_html=True)
    a, b = st.columns(2)
    with a:
        if "city_display" in customers.columns:
            data = customers["city_display"].value_counts().rename_axis("City").reset_index(name="Customers")
            fig = px.bar(data, x="City", y="Customers", text_auto=True, title="Customers by city", color_discrete_sequence=["#1d6246"])
            show_chart(fig)
    with b:
        if "gender" in customers.columns:
            data = customers["gender"].fillna("Unknown").value_counts().rename_axis("Gender").reset_index(name="Customers")
            fig = px.pie(data, names="Gender", values="Customers", hole=.58, title="Customer gender distribution",
                         color_discrete_sequence=["#174d37","#83ad91","#d5e3d9"])
            show_chart(fig)
    if "area" in customers.columns:
        data = customers["area"].fillna("Unknown").value_counts().rename_axis("Area").reset_index(name="Customers").sort_values("Customers")
        fig = px.bar(data, x="Customers", y="Area", orientation="h", text_auto=True, title="Customers by area",
                     color_discrete_sequence=["#4d8a68"])
        show_chart(fig)
    st.markdown("**Customer records**")
    st.dataframe(customers_filtered, use_container_width=True, hide_index=True)

elif page == "Booking Analytics":
    st.markdown("<div class='section-head'>Booking activity</div><div class='section-sub'>Filtered booking records and booking patterns.</div>", unsafe_allow_html=True)
    a, b = st.columns(2)
    with a:
        if "channel" in bookings_filtered.columns:
            data = bookings_filtered["channel"].fillna("Unknown").value_counts().rename_axis("Channel").reset_index(name="Bookings")
            fig = px.bar(data, x="Channel", y="Bookings", text_auto=True, title="Bookings by channel", color_discrete_sequence=["#1d6246"])
            show_chart(fig)
    with b:
        if "area" in bookings_filtered.columns:
            data = bookings_filtered["area"].fillna("Unknown").value_counts().rename_axis("Area").reset_index(name="Bookings").sort_values("Bookings")
            fig = px.bar(data, x="Bookings", y="Area", orientation="h", text_auto=True, title="Bookings by area", color_discrete_sequence=["#4d8a68"])
            show_chart(fig)
    if "booked_at" in bookings_filtered.columns:
        monthly = bookings_filtered.dropna(subset=["booked_at"]).copy()
        if not monthly.empty:
            monthly["Month"] = monthly["booked_at"].dt.to_period("M").astype(str)
            data = monthly.groupby("Month").size().reset_index(name="Bookings")
            fig = px.line(data, x="Month", y="Bookings", markers=True, title="Booking trend over time")
            fig.update_traces(line=dict(color="#1d6246", width=3), marker=dict(size=8))
            show_chart(fig)
    st.markdown("**Booking records**")
    st.dataframe(bookings_filtered, use_container_width=True, hide_index=True)

elif page == "Payments & Revenue":
    st.markdown("<div class='section-head'>Payment overview</div><div class='section-sub'>Amounts and payment flags from the supplied payment records.</div>", unsafe_allow_html=True)
    a, b = st.columns(2)
    with a:
        if "method_display" in payments_filtered.columns:
            data = payments_filtered["method_display"].value_counts().rename_axis("Method").reset_index(name="Payments")
            fig = px.bar(data, x="Method", y="Payments", text_auto=True, title="Payments by method", color_discrete_sequence=["#1d6246"])
            show_chart(fig)
    with b:
        if "is_flagged_fraud" in payments_filtered.columns:
            data = payments_filtered["is_flagged_fraud"].value_counts().rename_axis("Flag").reset_index(name="Records")
            data["Flag"] = data["Flag"].map({0:"Not flagged",1:"Flagged"}).fillna(data["Flag"].astype(str))
            fig = px.pie(data, names="Flag", values="Records", hole=.58, title="Payment flag distribution",
                         color_discrete_sequence=["#1d6246","#d9a65b","#a9bdb0"])
            show_chart(fig)
    if "paid_at" in payments_filtered.columns and "amount_pkr" in payments_filtered.columns:
        monthly = payments_filtered.dropna(subset=["paid_at"]).copy()
        if not monthly.empty:
            monthly["Month"] = monthly["paid_at"].dt.to_period("M").astype(str)
            data = monthly.groupby("Month", as_index=False)["amount_pkr"].sum()
            fig = px.area(data, x="Month", y="amount_pkr", title="Recorded payment amount over time")
            fig.update_traces(line=dict(color="#1d6246", width=3), fillcolor="rgba(29,98,70,.12)")
            show_chart(fig)
    st.markdown("**Payment records**")
    st.dataframe(payments_filtered, use_container_width=True, hide_index=True)

elif page == "Data Quality":
    st.markdown("<div class='section-head'>Validation summary</div><div class='section-sub'>Checks are calculated from the original cleaned CSV files.</div>", unsafe_allow_html=True)
    dup_c = int(customers["customer_id"].duplicated().sum()) if "customer_id" in customers else 0
    dup_b = int(bookings["booking_id"].duplicated().sum()) if "booking_id" in bookings else 0
    dup_p = int(payments["payment_id"].duplicated().sum()) if "payment_id" in payments else 0
    unmatched_c = int((~bookings["customer_id"].astype(str).isin(customers["customer_id"].astype(str))).sum()) if {"customer_id"}.issubset(bookings.columns) and "customer_id" in customers else 0
    unmatched_b = int((~payments["booking_id"].astype(str).isin(bookings["booking_id"].astype(str))).sum()) if "booking_id" in payments and "booking_id" in bookings else 0
    q = st.columns(5)
    metrics = [
        ("Duplicate customer IDs", dup_c), ("Duplicate booking IDs", dup_b),
        ("Duplicate payment IDs", dup_p), ("Unmatched customers", unmatched_c),
        ("Unmatched bookings", unmatched_b)
    ]
    for col, (label, value) in zip(q, metrics):
        with col: kpi(label, f"{value:,}", "Validation check")
    st.markdown("<div class='section-head'>Missing values by dataset</div>", unsafe_allow_html=True)
    missing = pd.DataFrame({
        "Customers": customers.isna().sum(),
        "Bookings": bookings.isna().sum(),
        "Payments": payments.isna().sum()
    }).fillna(0).astype(int)
    st.dataframe(missing, use_container_width=True)
    st.info("Unmatched booking-to-customer records are retained and reported rather than automatically deleted.")
    with st.expander("View data samples"):
        st.markdown("**Customers**")
        st.dataframe(customers.head(10), use_container_width=True, hide_index=True)
        st.markdown("**Bookings**")
        st.dataframe(bookings.head(10), use_container_width=True, hide_index=True)
        st.markdown("**Payments**")
        st.dataframe(payments.head(10), use_container_width=True, hide_index=True)

st.markdown("---")
st.markdown(
    "<div style='text-align:center;color:#87948c;font-size:11px;padding:8px'>"
    "SAHULAT 10 • Analytics Dashboard • Built with Streamlit and Plotly</div>",
    unsafe_allow_html=True
)
