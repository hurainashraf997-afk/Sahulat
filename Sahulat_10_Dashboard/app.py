import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(
    page_title="Sahulat 10 | Analytics Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE_DIR = Path(__file__).parent

@st.cache_data
def load_data():
    required = ["customers_cleaned.csv", "bookings_cleaned.csv", "payments_cleaned.csv"]
    missing = [name for name in required if not (BASE_DIR / name).exists()]
    if missing:
        raise FileNotFoundError(
            "Missing data file(s): " + ", ".join(missing) +
            ". Keep all three CSV files in the same folder as app.py."
        )

    customers = pd.read_csv(BASE_DIR / "customers_cleaned.csv")
    bookings = pd.read_csv(BASE_DIR / "bookings_cleaned.csv")
    payments = pd.read_csv(BASE_DIR / "payments_cleaned.csv")

    # Parse date fields safely.
    for frame, columns in [
        (customers, ["signup_date"]),
        (bookings, ["booked_at", "scheduled_for"]),
        (payments, ["paid_at"]),
    ]:
        for col in columns:
            if col in frame.columns:
                frame[col] = pd.to_datetime(frame[col], errors="coerce")

    # Standardize display categories without changing the source CSV files.
    if "status" in bookings.columns:
        bookings["status_display"] = (
            bookings["status"].astype("string").str.strip().str.lower()
            .replace({
                "completed": "Completed",
                "pending": "Pending",
                "cancelled": "Cancelled",
                "canceled": "Cancelled",
                "no-show": "No-show",
                "in progress": "In Progress",
            })
        )
        bookings["status_display"] = bookings["status_display"].fillna("Unknown")

    if "method" in payments.columns:
        payments["method_display"] = (
            payments["method"].astype("string").str.strip()
            .replace({
                "Jazzcash": "JazzCash",
                "Jazz Cash": "JazzCash",
                "jazzcash": "JazzCash",
                "jazz cash": "JazzCash",
                "easypaisa": "Easypaisa",
                "raast": "Raast",
                "card": "Card",
                "cash on service": "Cash On Service",
                "sahulat wallet": "Sahulat Wallet",
            })
        )
        payments["method_display"] = payments["method_display"].fillna("Unknown")

    if "city" in customers.columns:
        customers["city_display"] = (
            customers["city"].astype("string").str.strip()
            .replace({"KHI": "Karachi", "khi": "Karachi"})
        )
    return customers, bookings, payments


try:
    customers, bookings, payments = load_data()
except Exception as exc:
    st.error(f"Could not load the project data: {exc}")
    st.stop()

# Theme styling
st.markdown("""
<style>
    .stApp { background-color: #f7faf8; }
    section[data-testid="stSidebar"] { background-color: #eaf2ec; }
    div[data-testid="stMetric"] {
        background: white; padding: 16px 18px; border-radius: 12px;
        border: 1px solid #dce8df;
    }
    h1, h2, h3 { color: #174d35; }
    .small-note { color: #5d6d63; font-size: 0.9rem; }
</style>
""", unsafe_allow_html=True)

st.title("Sahulat 10 — Business Analytics Dashboard")
st.caption("Customer • Booking • Payment • Revenue insights")

# Sidebar filters
st.sidebar.title("Dashboard Filters")
st.sidebar.caption("Filters apply to booking and payment analysis.")

date_col = "booked_at"
valid_dates = bookings[date_col].dropna() if date_col in bookings.columns else pd.Series(dtype="datetime64[ns]")
if not valid_dates.empty:
    min_date = valid_dates.min().date()
    max_date = valid_dates.max().date()
    selected_dates = st.sidebar.date_input(
        "Booking date range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )
    if isinstance(selected_dates, tuple) and len(selected_dates) == 2:
        start_date, end_date = selected_dates
    else:
        start_date, end_date = min_date, max_date
    date_mask = bookings[date_col].dt.date.between(start_date, end_date)
    bookings_filtered = bookings[date_mask].copy()
else:
    bookings_filtered = bookings.copy()

if "area" in bookings_filtered.columns:
    area_options = sorted(bookings["area"].dropna().astype(str).unique().tolist())
    selected_areas = st.sidebar.multiselect("Area", area_options, default=area_options)
    bookings_filtered = bookings_filtered[bookings_filtered["area"].astype(str).isin(selected_areas)]

if "status_display" in bookings_filtered.columns:
    status_options = sorted(bookings_filtered["status_display"].dropna().unique().tolist())
    selected_statuses = st.sidebar.multiselect("Booking status", status_options, default=status_options)
    bookings_filtered = bookings_filtered[bookings_filtered["status_display"].isin(selected_statuses)]

# Link payments to the filtered bookings so the dashboard filters stay consistent.
booking_ids = set(bookings_filtered["booking_id"].astype(str)) if "booking_id" in bookings_filtered.columns else set()
payments_filtered = payments[payments["booking_id"].astype(str).isin(booking_ids)].copy() if "booking_id" in payments.columns else payments.copy()

if "method_display" in payments_filtered.columns:
    method_options = sorted(payments_filtered["method_display"].dropna().unique().tolist())
    selected_methods = st.sidebar.multiselect("Payment method", method_options, default=method_options)
    payments_filtered = payments_filtered[payments_filtered["method_display"].isin(selected_methods)]

# Customer subset connected to filtered bookings; overall customer count remains available in customer tab.
customer_ids = set(bookings_filtered["customer_id"].dropna().astype(str)) if "customer_id" in bookings_filtered.columns else set()
customers_filtered = customers[customers["customer_id"].astype(str).isin(customer_ids)].copy() if "customer_id" in customers.columns else customers.copy()

# KPI row
total_revenue = pd.to_numeric(payments_filtered.get("amount_pkr", pd.Series(dtype=float)), errors="coerce").sum()
fraud_count = int((pd.to_numeric(payments_filtered.get("is_flagged_fraud", pd.Series(dtype=float)), errors="coerce") == 1).sum())
k1, k2, k3, k4 = st.columns(4)
k1.metric("Customers in selection", f"{len(customers_filtered):,}")
k2.metric("Bookings in selection", f"{len(bookings_filtered):,}")
k3.metric("Payments in selection", f"{len(payments_filtered):,}")
k4.metric("Payment total (PKR)", f"₨ {total_revenue:,.0f}")

st.markdown("---")
tab_overview, tab_customers, tab_bookings, tab_payments, tab_quality = st.tabs([
    "Overview", "Customers", "Bookings", "Payments & Revenue", "Data Quality"
])

with tab_overview:
    st.subheader("Overview")
    left, right = st.columns(2)
    with left:
        if not bookings_filtered.empty and "status_display" in bookings_filtered.columns:
            status_counts = bookings_filtered["status_display"].value_counts().rename_axis("Status").reset_index(name="Bookings")
            fig = px.bar(status_counts, x="Status", y="Bookings", color="Status",
                         title="Bookings by Status", text_auto=True)
            fig.update_layout(showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No booking status data for the current filters.")
    with right:
        if not payments_filtered.empty and "method_display" in payments_filtered.columns:
            method_counts = payments_filtered["method_display"].value_counts().rename_axis("Payment Method").reset_index(name="Payments")
            fig = px.pie(method_counts, names="Payment Method", values="Payments",
                         title="Payment Method Share", hole=0.45)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No payment data for the current filters.")

    if not payments_filtered.empty and {"method_display", "amount_pkr"}.issubset(payments_filtered.columns):
        revenue_method = payments_filtered.groupby("method_display", as_index=False)["amount_pkr"].sum()
        revenue_method = revenue_method.sort_values("amount_pkr", ascending=False)
        fig = px.bar(revenue_method, x="method_display", y="amount_pkr",
                     title="Payment Total by Method", labels={
                         "method_display": "Payment Method", "amount_pkr": "Amount (PKR)"
                     }, text_auto=".2s")
        st.plotly_chart(fig, use_container_width=True)

with tab_customers:
    st.subheader("Customer Analytics")
    c1, c2 = st.columns(2)
    with c1:
        if "city_display" in customers.columns:
            city_counts = customers["city_display"].value_counts().rename_axis("City").reset_index(name="Customers")
            fig = px.bar(city_counts, x="City", y="Customers", title="Customers by City", text_auto=True)
            st.plotly_chart(fig, use_container_width=True)
    with c2:
        if "gender" in customers.columns:
            gender_counts = customers["gender"].fillna("Unknown").value_counts().rename_axis("Gender").reset_index(name="Customers")
            fig = px.pie(gender_counts, names="Gender", values="Customers", title="Customer Gender Split", hole=0.4)
            st.plotly_chart(fig, use_container_width=True)

    if "area" in customers.columns:
        area_counts = customers["area"].fillna("Unknown").value_counts().rename_axis("Area").reset_index(name="Customers")
        fig = px.bar(area_counts, x="Area", y="Customers", title="Customers by Area", text_auto=True)
        fig.update_layout(xaxis_tickangle=-35)
        st.plotly_chart(fig, use_container_width=True)
    st.caption(f"Total customer records in source file: {len(customers):,}")

with tab_bookings:
    st.subheader("Booking Analytics")
    b1, b2 = st.columns(2)
    with b1:
        if "channel" in bookings_filtered.columns:
            channel_counts = bookings_filtered["channel"].fillna("Unknown").value_counts().rename_axis("Channel").reset_index(name="Bookings")
            fig = px.bar(channel_counts, x="Channel", y="Bookings", title="Bookings by Channel", text_auto=True)
            st.plotly_chart(fig, use_container_width=True)
    with b2:
        if "area" in bookings_filtered.columns:
            area_bookings = bookings_filtered["area"].fillna("Unknown").value_counts().rename_axis("Area").reset_index(name="Bookings")
            fig = px.bar(area_bookings, x="Area", y="Bookings", title="Bookings by Area", text_auto=True)
            fig.update_layout(xaxis_tickangle=-35)
            st.plotly_chart(fig, use_container_width=True)

    if "booked_at" in bookings_filtered.columns:
        monthly = bookings_filtered.dropna(subset=["booked_at"]).copy()
        if not monthly.empty:
            monthly["Month"] = monthly["booked_at"].dt.to_period("M").astype(str)
            monthly_counts = monthly.groupby("Month").size().reset_index(name="Bookings")
            fig = px.line(monthly_counts, x="Month", y="Bookings", markers=True, title="Bookings Over Time")
            st.plotly_chart(fig, use_container_width=True)

    st.markdown("**Booking records (filtered)**")
    st.dataframe(bookings_filtered.head(500), use_container_width=True, hide_index=True)

with tab_payments:
    st.subheader("Payments & Revenue")
    p1, p2 = st.columns(2)
    with p1:
        if "method_display" in payments_filtered.columns:
            method_counts = payments_filtered["method_display"].value_counts().rename_axis("Method").reset_index(name="Payments")
            fig = px.bar(method_counts, x="Method", y="Payments", title="Payments by Method", text_auto=True)
            st.plotly_chart(fig, use_container_width=True)
    with p2:
        if "is_flagged_fraud" in payments_filtered.columns:
            fraud = payments_filtered["is_flagged_fraud"].value_counts().rename_axis("Fraud Flag").reset_index(name="Records")
            fraud["Fraud Flag"] = fraud["Fraud Flag"].map({0: "Not flagged", 1: "Flagged"}).fillna(fraud["Fraud Flag"].astype(str))
            fig = px.pie(fraud, names="Fraud Flag", values="Records", title="Fraud Flag Distribution", hole=0.4)
            st.plotly_chart(fig, use_container_width=True)

    if "paid_at" in payments_filtered.columns and "amount_pkr" in payments_filtered.columns:
        monthly_payments = payments_filtered.dropna(subset=["paid_at"]).copy()
        if not monthly_payments.empty:
            monthly_payments["Month"] = monthly_payments["paid_at"].dt.to_period("M").astype(str)
            monthly_revenue = monthly_payments.groupby("Month", as_index=False)["amount_pkr"].sum()
            fig = px.line(monthly_revenue, x="Month", y="amount_pkr", markers=True,
                          title="Payment Amount Over Time",
                          labels={"amount_pkr": "Amount (PKR)"})
            st.plotly_chart(fig, use_container_width=True)

    if not payments_filtered.empty:
        st.markdown("**Payment records (filtered)**")
        st.dataframe(payments_filtered.head(500), use_container_width=True, hide_index=True)

with tab_quality:
    st.subheader("Data Quality & Checks")
    duplicate_customers = customers["customer_id"].duplicated().sum() if "customer_id" in customers.columns else 0
    duplicate_bookings = bookings["booking_id"].duplicated().sum() if "booking_id" in bookings.columns else 0
    duplicate_payments = payments["payment_id"].duplicated().sum() if "payment_id" in payments.columns else 0
    unmatched_customers = (~bookings["customer_id"].astype(str).isin(customers["customer_id"].astype(str))).sum()
    unmatched_bookings = (~payments["booking_id"].astype(str).isin(bookings["booking_id"].astype(str))).sum()

    q1, q2, q3 = st.columns(3)
    q1.metric("Duplicate customer IDs", int(duplicate_customers))
    q2.metric("Duplicate booking IDs", int(duplicate_bookings))
    q3.metric("Duplicate payment IDs", int(duplicate_payments))
    q4, q5 = st.columns(2)
    q4.metric("Bookings without matching customer", int(unmatched_customers))
    q5.metric("Payments without matching booking", int(unmatched_bookings))

    st.info(
        "The 25 bookings without a matching customer are retained and reported, not deleted. "
        "Payments in this dataset all match an existing booking."
    )
    st.markdown("**Missing values by dataset**")
    missing_summary = pd.DataFrame({
        "Customers": customers.isna().sum(),
        "Bookings": bookings.isna().sum(),
        "Payments": payments.isna().sum(),
    }).fillna(0).astype(int)
    st.dataframe(missing_summary, use_container_width=True)

st.markdown("---")
st.markdown(
    '<p class="small-note">Sahulat 10 analytics • Values are calculated from the supplied cleaned CSV files. '
    'Payment total represents the sum of payment records, not necessarily completed-booking revenue.</p>',
    unsafe_allow_html=True
)
