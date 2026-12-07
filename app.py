import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="RFM Customer Segmentation", layout="wide")

@st.cache_data
def load_data():
    return pd.read_csv("rfm_data.csv")

rfm = load_data()

strategies = {
    "Champions": "Reward them, early access to new products, ask for reviews",
    "Loyal Customers": "Upsell higher-value items, loyalty program",
    "Potential Loyalists": "Offer membership, recommend related products",
    "New Customers": "Welcome series, onboarding offers",
    "Promising": "Build brand awareness, small discounts on second purchase",
    "Need Attention": "Limited-time offers, personalised recommendations",
    "About to Sleep": "Share useful content, reactivation discounts",
    "At Risk": "Win-back campaign with personalised emails and offers",
    "Can't Lose Them": "Top priority: personal outreach, special deals",
    "Hibernating": "Low-cost reactivation, or stop spending marketing money",
}

st.title("RFM Customer Segmentation Dashboard")
st.caption("Online Retail II dataset: segments built with RFM scoring and K-Means clustering")

# ---------- Sidebar filters ----------
st.sidebar.header("Filters")
all_segments = sorted(rfm["Segment"].unique())
chosen = st.sidebar.multiselect("Segments", all_segments, default=all_segments)
data = rfm[rfm["Segment"].isin(chosen)]

if data.empty:
    st.warning("Select at least one segment in the sidebar.")
    st.stop()

# ---------- KPI row ----------
c1, c2, c3, c4 = st.columns(4)
c1.metric("Customers", f"{len(data):,}")
c2.metric("Total Revenue", f"£{data['Monetary'].sum():,.0f}")
c3.metric("Avg Spend / Customer", f"£{data['Monetary'].mean():,.0f}")
c4.metric("Avg Recency (days)", f"{data['Recency'].mean():.0f}")

st.divider()

# ---------- Charts ----------
summary = data.groupby("Segment").agg(
    Customers=("Customer ID", "count"),
    Revenue=("Monetary", "sum"),
).reset_index()

left, right = st.columns(2)
with left:
    fig = px.bar(summary.sort_values("Customers"), x="Customers", y="Segment",
                 orientation="h", title="Customers per Segment", color="Segment")
    fig.update_layout(showlegend=False)
    st.plotly_chart(fig, use_container_width=True)
with right:
    fig = px.pie(summary, names="Segment", values="Revenue", title="Revenue Share by Segment")
    st.plotly_chart(fig, use_container_width=True)

fig = px.scatter(data, x="Frequency", y="Monetary", color="Segment",
                 log_x=True, log_y=True, hover_data=["Customer ID", "Recency"],
                 title="Frequency vs Monetary (log scale)")
st.plotly_chart(fig, use_container_width=True)

if "Cluster" in data.columns:
    st.subheader("K-Means Cluster Profiles")
    profile = data.groupby("Cluster")[["Recency", "Frequency", "Monetary"]].mean().round(1)
    profile["Customers"] = data.groupby("Cluster").size()
    st.dataframe(profile, use_container_width=True)

# ---------- Strategy table ----------
st.subheader("Recommended Strategy per Segment")
strat = pd.DataFrame({"Segment": list(strategies.keys()), "Strategy": list(strategies.values())})
st.dataframe(strat, use_container_width=True, hide_index=True)

# ---------- Customer lookup ----------
st.subheader("Customer Lookup")
cid = st.number_input("Enter a Customer ID", min_value=0, value=int(rfm["Customer ID"].iloc[0]), step=1)
match = rfm[rfm["Customer ID"] == cid]
if match.empty:
    st.info("Customer ID not found.")
else:
    row = match.iloc[0]
    st.write(f"**Segment:** {row['Segment']}")
    st.write(f"**Recency:** {row['Recency']} days | **Frequency:** {row['Frequency']} orders | **Monetary:** £{row['Monetary']:,.0f}")
    st.success(f"Recommended action: {strategies.get(row['Segment'], 'N/A')}")

# ---------- Download ----------
st.download_button("Download filtered data (CSV)", data.to_csv(index=False), "filtered_rfm.csv")