import os
import pandas as pd
import streamlit as st
from scoring import score_login

st.set_page_config(page_title="ATO Detection Engine", page_icon="🛡️", layout="wide")
st.title("🛡️ Account Takeover Detection Engine")

os.makedirs("data", exist_ok=True)
LIVE_LOG = "data/live_log.csv"

df = pd.read_csv("data/scored_events.csv", parse_dates=["timestamp"])
alerts = pd.read_csv("data/alerts.csv", parse_dates=["timestamp"])

# Normal (non-attack) history is treated as the user's "known behaviour"
normal = df[df.is_attack == 0]
all_users = sorted(df.user_id.unique(), key=lambda x: int(x.split("_")[1]))

tab1, tab2, tab3, tab4 = st.tabs(
    ["📊 Overview", "🔍 User Investigation", "🧪 Simulate Login", "🔐 Live Login Demo"]
)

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
    user = st.selectbox("Select a user", all_users, key="inv_user")
    u = df[df.user_id == user]
    st.write(
        f"**Usual city:** {u.city.mode()[0]}  |  "
        f"**Known devices:** {normal[normal.user_id == user].device.nunique()}  |  "
        f"**Logins:** {len(u)}"
    )
    st.line_chart(u.set_index("timestamp")["risk"])
    st.subheader("Recent logins")
    st.dataframe(
        u.sort_values("timestamp", ascending=False)
        [["timestamp", "city", "device", "success", "risk", "level"]].head(20),
        use_container_width=True,
    )

# ---------- TAB 3: Simulate Login (what-if scoring) ----------
with tab3:
    st.write("Try a login and see how the engine scores it.")
    sim_user = st.selectbox("User", all_users, key="sim_user")
    hist = normal[normal.user_id == sim_user]
    usual_city = hist.city.mode()[0]

    col1, col2 = st.columns(2)
    city = col1.selectbox("Login city", sorted(df.city.unique()), key="sim_city")
    device_type = col1.radio("Device", ["Known device", "New device"], key="sim_device")
    hour = col2.slider("Hour of day", 0, 23, 14, key="sim_hour")
    fails = col2.slider("Failed attempts in last hour", 0, 10, 0, key="sim_fails")

    if st.button("Calculate risk", key="sim_btn"):
        device = hist.device.iloc[0] if device_type == "Known device" else "new_unknown_device"
        score, level, reasons = score_login(hist, city, device, hour, fails)
        st.metric("Risk score", score)
        st.progress(score / 100)
        if level == "High":
            st.error(f"🚨 HIGH RISK: {', '.join(reasons)}. Block login and require MFA.")
        elif level == "Medium":
            st.warning(f"⚠️ MEDIUM RISK: {', '.join(reasons)}. Ask for OTP.")
        else:
            st.success("✅ Low risk. Allow login.")

# ---------- TAB 4: Live Login Demo ----------
with tab4:
    st.write("Demo accounts: username `user_1` to `user_50`, password = `<username>@123` "
             "(example: `user_1@123`)")

    if "fails" not in st.session_state:
        st.session_state.fails = {}

    username = st.text_input("Username", "user_1", key="demo_user")
    password = st.text_input("Password", type="password", key="demo_pass")

    hist = normal[normal.user_id == username]
    devices = (sorted(hist.device.unique()) if len(hist) else []) + ["unknown_attacker_pc"]

    c1, c2 = st.columns(2)
    city = c1.selectbox("Login from", sorted(df.city.unique()), key="demo_city")
    device = c1.selectbox("Device", devices, key="demo_dev")
    hour = c2.slider("Hour of day (simulated)", 0, 23, 14, key="demo_hour")

    if st.button("Log in", key="demo_btn"):
        if len(hist) == 0:
            st.error("No such user.")
        else:
            correct = password == f"{username}@123"
            if not correct:
                st.session_state.fails[username] = st.session_state.fails.get(username, 0) + 1
            fails = st.session_state.fails.get(username, 0)

            score, level, reasons = score_login(hist, city, device, hour, fails)
            st.metric("Risk score", score)
            st.progress(score / 100)

            if level == "High":
                st.error(
                    f"🚨 ALERT: possible account takeover on {username}. "
                    f"Reasons: {', '.join(reasons)}. Login BLOCKED, MFA required."
                )
            elif level == "Medium":
                st.warning(f"⚠️ Suspicious: {', '.join(reasons)}. OTP required.")
            elif correct:
                st.success("✅ Login successful. Low risk.")
                st.session_state.fails[username] = 0
            else:
                st.error("Wrong password.")

            # log the attempt so it shows up below
            row = pd.DataFrame(
                [[pd.Timestamp.now(), username, city, device, score, ", ".join(reasons), level]],
                columns=["timestamp", "user_id", "city", "device", "risk", "reasons", "level"],
            )
            row.to_csv(LIVE_LOG, mode="a", header=not os.path.exists(LIVE_LOG), index=False)

    if os.path.exists(LIVE_LOG):
        st.subheader("Live login log")
        st.dataframe(pd.read_csv(LIVE_LOG).tail(10).iloc[::-1], use_container_width=True)