import pandas as pd
import streamlit as st

st.set_page_config(page_title="ATO Detection Engine", page_icon="🛡️", layout="wide")
st.title("🛡️ Account Takeover Detection Engine")

df = pd.read_csv("data/scored_events.csv", parse_dates=["timestamp"])
alerts = pd.read_csv("data/alerts.csv", parse_dates=["timestamp"])

tab1, tab2, tab3 = st.tabs(["📊 Overview", "🔍 User Investigation", "🧪 Simulate Login"])

# ---------- TAB 1: Overview ----------
with tab1:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total logins", len(df))
    c2.metric("High-risk alerts", len(alerts))
    c3.metric("Users affected", alerts.user_id.nunique())
    c4.metric("Avg risk score", round(df.risk.mean(), 1))

    st.subheader("Risk level distribution")
    levels = df.level.value_counts().reindex(["Low", "Medium", "High"], fill_value=0)
    st.bar_chart(levels)

    st.subheader("Suspicious-access alerts")
    st.dataframe(alerts.sort_values("risk", ascending=False), use_container_width=True)

# ---------- TAB 2: User Investigation ----------
with tab2:
    user = st.selectbox("Select a user", sorted(df.user_id.unique()))
    u = df[df.user_id == user]
    st.write(f"**Usual city:** {u.city.mode()[0]}  |  "
             f"**Known devices:** {u.device.nunique()}  |  "
             f"**Logins:** {len(u)}")
    st.line_chart(u.set_index("timestamp")["risk"])
    st.subheader("Recent logins")
    st.dataframe(
        u.sort_values("timestamp", ascending=False)
         [["timestamp", "city", "device", "success", "risk", "level"]].head(20),
        use_container_width=True,
    )

# ---------- TAB 3: Simulate Login ----------
with tab3:
    st.write("Try a login and see how the engine scores it.")
    sim_user = st.selectbox("User", sorted(df.user_id.unique()), key="sim_user")
    u = df[df.user_id == sim_user]
    usual_city = u.city.mode()[0]
    known_devices = set(u.device)

    col1, col2 = st.columns(2)
    city = col1.selectbox("Login city", sorted(df.city.unique()))
    device_type = col1.radio("Device", ["Known device", "New device"])
    hour = col2.slider("Hour of day", 0, 23, 14)
    fails = col2.slider("Failed attempts in last hour", 0, 10, 0)

    if st.button("Calculate risk"):
        score, reasons = 0, []
        if device_type == "New device":
            score += 25; reasons.append("new device")
        if city != usual_city:
            score += 30; reasons.append(f"unusual location (usual: {usual_city})")
        if fails >= 3:
            score += 20; reasons.append(f"{fails} failed logins")
        if hour < 6:
            score += 10; reasons.append("odd login hour")

        level = "Low" if score <= 30 else "Medium" if score <= 60 else "High"
        st.metric("Risk score", min(score, 100))
        st.progress(min(score, 100) / 100)
        if level == "High":
            st.error(f"🚨 HIGH RISK: {', '.join(reasons)}. Block login and require MFA.")
        elif level == "Medium":
            st.warning(f"⚠️ MEDIUM RISK: {', '.join(reasons)}. Ask for OTP.")
        else:
            st.success("✅ Low risk. Allow login.")