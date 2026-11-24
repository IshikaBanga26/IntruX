import os
import re

import altair as alt
import pandas as pd
import streamlit as st

from scoring import score_login

st.set_page_config(
    page_title="IntruX | Account takeover detection",
    page_icon="🛡️",
    layout="wide",
)

# ---------------------------------------------------------------------------
# Design tokens
# ---------------------------------------------------------------------------
INK, MUTED, LINE, BRAND = "#1B2733", "#5E6B78", "#DCE2E8", "#234E70"
LEVEL_COLOR = {"Low": "#2F7D5B", "Medium": "#B7791F", "High": "#B83A32"}
LEVEL_SOFT = {"Low": "#E6F2EC", "Medium": "#F7EBD3", "High": "#F6DEDC"}
LEVEL_ACTION = {
    "Low": "Allow the sign-in.",
    "Medium": "Ask the user for a one-time passcode before letting them in.",
    "High": "Block the sign-in and require multi-factor authentication.",
}
LEVEL_SHORT_ACTION = {"Low": "Allow", "Medium": "Ask for OTP", "High": "Block"}

st.markdown(
    f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&family=Source+Serif+4:wght@500;600&display=swap');

.stApp, .stApp button, .stApp input, .stApp textarea, .stApp label {{
    font-family: 'IBM Plex Sans', -apple-system, 'Segoe UI', Roboto, sans-serif;
}}
.stApp h1, .stApp h2, .stApp h3 {{
    font-family: 'Source Serif 4', Georgia, serif;
    color: {INK};
    letter-spacing: -0.01em;
}}
.stApp h3 {{ font-size: 1.2rem; margin-top: 0.4rem; }}
.block-container {{ padding-top: 2.2rem; padding-bottom: 3rem; max-width: 1180px; }}
#MainMenu, footer {{ visibility: hidden; }}
header[data-testid="stHeader"] {{ background: transparent; }}
[data-testid="stSidebar"] {{ border-right: 1px solid {LINE}; }}

.page-head h1 {{ font-size: 2rem; margin: 0 0 0.25rem 0; padding: 0; }}
.page-head p {{ color: {MUTED}; font-size: 1.02rem; margin: 0 0 1.4rem 0; max-width: 46rem; line-height: 1.55; }}

.brand {{ display: flex; align-items: center; gap: 0.7rem; margin-bottom: 0.2rem; }}
.brand-mark {{
    width: 38px; height: 38px; border-radius: 9px; background: {BRAND}; color: #fff;
    display: flex; align-items: center; justify-content: center;
    font-family: 'Source Serif 4', Georgia, serif; font-weight: 600; font-size: 1.15rem;
}}
.brand-name {{ font-family: 'Source Serif 4', Georgia, serif; font-size: 1.35rem; font-weight: 600; color: {INK}; line-height: 1.1; }}
.brand-sub {{ color: {MUTED}; font-size: 0.82rem; line-height: 1.2; }}
.side-foot {{ color: {MUTED}; font-size: 0.82rem; line-height: 1.5; border-top: 1px solid {LINE}; padding-top: 0.9rem; margin-top: 1.5rem; }}
.side-foot b {{ color: {INK}; font-weight: 600; }}

.kpi-row {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 1rem; margin-bottom: 1.6rem; }}
.kpi {{ background: #fff; border: 1px solid {LINE}; border-radius: 10px; padding: 1rem 1.1rem; }}
.kpi-label {{ color: {MUTED}; font-size: 0.88rem; }}
.kpi-value {{ color: {INK}; font-size: 1.9rem; font-weight: 600; line-height: 1.25; margin: 0.15rem 0; }}
.kpi-note {{ color: {MUTED}; font-size: 0.82rem; }}
@media (max-width: 900px) {{ .kpi-row {{ grid-template-columns: repeat(2, 1fr); }} }}

.badge {{ display: inline-block; padding: 0.15rem 0.65rem; border-radius: 999px; font-size: 0.85rem; font-weight: 600; }}

.mix-bar {{ display: flex; height: 14px; border-radius: 7px; overflow: hidden; background: {LINE}; }}
.mix-legend {{ display: flex; gap: 1.6rem; flex-wrap: wrap; margin-top: 0.6rem; color: {MUTED}; font-size: 0.9rem; }}
.dot {{ display: inline-block; width: 9px; height: 9px; border-radius: 50%; margin-right: 0.4rem; }}

.profile {{ display: flex; align-items: center; gap: 1rem; margin-bottom: 1rem; }}
.avatar {{
    width: 52px; height: 52px; border-radius: 50%; background: #E3EBF2; color: {BRAND};
    display: flex; align-items: center; justify-content: center; font-weight: 600; font-size: 1.05rem;
}}
.profile-name {{ font-size: 1.25rem; font-weight: 600; color: {INK}; line-height: 1.2; }}
.profile-sub {{ color: {MUTED}; font-size: 0.9rem; }}

.verdict {{ background: #fff; border: 1px solid {LINE}; border-left: 6px solid {BRAND}; border-radius: 10px; padding: 1.1rem 1.3rem; margin-bottom: 1rem; }}
.verdict-top {{ display: flex; align-items: center; gap: 1.1rem; }}
.verdict-score {{ font-size: 2.6rem; font-weight: 600; line-height: 1; color: {INK}; }}
.verdict-score small {{ font-size: 1rem; color: {MUTED}; font-weight: 400; }}
.verdict-action {{ margin: 0.35rem 0 0 0; color: {INK}; }}
.meter {{ height: 8px; background: {LINE}; border-radius: 4px; margin: 0.9rem 0 0.2rem 0; overflow: hidden; }}
.meter > div {{ height: 100%; border-radius: 4px; }}
.reasons-title {{ margin: 0.9rem 0 0.2rem 0; font-weight: 600; color: {INK}; font-size: 0.95rem; }}
.reasons {{ margin: 0; padding-left: 1.2rem; color: {INK}; line-height: 1.6; }}

.hint {{ color: {MUTED}; font-size: 0.92rem; line-height: 1.55; padding: 1.2rem 0.2rem; }}

[data-testid="stSidebar"] {{ background: #FFFFFF; }}
[data-testid="stVerticalBlockBorderWrapper"] {{ background: #FFFFFF; border-radius: 12px; }}
.kpi, .verdict {{ box-shadow: 0 1px 3px rgba(27, 39, 51, 0.06); }}
.kpi {{ border-top: 3px solid {BRAND}; }}
.stButton > button[kind="primary"] {{ border-radius: 8px; padding: 0.5rem 1.4rem; font-weight: 600; }}
[data-testid="stSidebar"] [role="radiogroup"] label {{ padding: 0.35rem 0.2rem; }}

.nav-line {{ border: none; border-top: 1px solid {LINE}; margin: 0.4rem 0 1.6rem 0; }}

.st-key-nav [role="radiogroup"] {{ gap: 0.5rem; justify-content: flex-end; flex-wrap: wrap; }}
.st-key-nav [role="radiogroup"] label {{
    background: #FFFFFF; border: 1px solid {LINE}; border-radius: 999px;
    padding: 0.4rem 1.1rem; margin: 0; cursor: pointer;
}}
.st-key-nav [role="radiogroup"] label > div:first-child {{ display: none; }}
.st-key-nav [role="radiogroup"] label:has(input:checked) {{
    background: {BRAND}; border-color: {BRAND};
}}
.st-key-nav [role="radiogroup"] label:has(input:checked) * {{ color: #FFFFFF !important; }}

.page-foot {{ color: {MUTED}; font-size: 0.85rem; text-align: center; border-top: 1px solid {LINE}; padding-top: 1rem; margin-top: 2.5rem; }}
.page-foot b {{ color: {INK}; font-weight: 600; }}
</style>
""",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
try:
    _major, _minor = (int(p) for p in st.__version__.split(".")[:2])
    WIDE = {"width": "stretch"} if (_major, _minor) >= (1, 50) else {"use_container_width": True}
except ValueError:
    WIDE = {"use_container_width": True}


def html(s: str):
    st.markdown(s, unsafe_allow_html=True)


def show_table(data, **kwargs):
    st.dataframe(data, hide_index=True, **WIDE, **kwargs)


def show_chart(chart):
    chart = chart.configure_view(stroke=None).configure_axis(
        labelColor=MUTED, titleColor=MUTED, gridColor="#E8ECF0", domain=False, tickColor="#E8ECF0"
    )
    st.altair_chart(chart, theme=None, **WIDE)


def page_header(title: str, subtitle: str):
    html(f'<div class="page-head"><h1>{title}</h1><p>{subtitle}</p></div>')


def when(ts) -> str:
    ts = pd.Timestamp(ts)
    return f"{ts.day} {ts:%b}, {ts.hour % 12 or 12}:{ts:%M} {'AM' if ts.hour < 12 else 'PM'}"


def hour12(h: int) -> str:
    return f"{h % 12 or 12} {'AM' if h < 12 else 'PM'}"


def device_label(d) -> str:
    d = str(d)
    m = re.fullmatch(r"dev_(\d+)_(\d+)", d)
    if m:
        return f"Registered device {int(m.group(2)) + 1}"
    m = re.fullmatch(r"dev_attacker_(\d+)", d)
    if m:
        return f"Unrecognised device {m.group(1)}"
    if d == "unknown_attacker_pc":
        return "Unrecognised PC"
    if d == "new_unknown_device":
        return "New unrecognised device"
    return d


def badge(level: str) -> str:
    return (
        f'<span class="badge" style="background:{LEVEL_SOFT[level]};color:{LEVEL_COLOR[level]}">'
        f"{level} risk</span>"
    )


def humanize(reason: str) -> str:
    """Turn a short rule label into a plain-English sentence."""
    r = reason.strip()
    low = r.lower()
    if low.startswith("new device"):
        return "Signed in from a device this user has not used before"
    if low.startswith("unusual location"):
        m = re.search(r"usual:\s*([^)]+)\)", r)
        where = f" ({m.group(1)})" if m else ""
        return f"Signed in from outside the user's usual city{where}"
    if "foreign login at odd hour" in low:
        return "A sign-in from abroad in the early hours, a common takeover pattern"
    if "odd login hour" in low:
        return "Signed in at an unusual time (between midnight and 6 AM)"
    m = re.match(r"(\d+)\s+failed", low)
    if m:
        return f"{m.group(1)} failed attempts in the last hour, which looks like password guessing"
    if "impossible travel" in low:
        return "Two sign-ins from places too far apart to travel between in that time"
    if "high login frequency" in low:
        return "Unusually many sign-in attempts within an hour"
    return r[:1].upper() + r[1:]


def categorize(reason: str):
    low = reason.strip().lower()
    if low.startswith("new device"):
        return "New device"
    if low.startswith("unusual location"):
        return "Unusual location"
    if "odd" in low and "hour" in low:
        return "Odd login hour"
    if "failed" in low:
        return "Repeated failed logins"
    if "impossible" in low:
        return "Impossible travel"
    if "frequency" in low:
        return "Burst of logins"
    return None


def short_signals(reasons) -> str:
    if not isinstance(reasons, str) or not reasons.strip():
        return "None"
    seen = []
    for part in reasons.split(", "):
        label = categorize(part)
        if label and label not in seen:
            seen.append(label)
    return ", ".join(seen) if seen else "None"


def row_reasons(r, usual_city=None):
    """Plain-English reasons for one scored event (mirrors the engine's rules)."""
    out = []
    if r.new_device:
        out.append("Signed in from a device this user has not used before")
    if r.new_city:
        where = f" ({usual_city})" if usual_city else ""
        out.append(f"Signed in from outside the user's usual city{where}")
    if r.impossible_travel:
        out.append("Two sign-ins from places too far apart to travel between in that time")
    if r.fails_1h >= 3:
        out.append(f"{int(r.fails_1h)} failed attempts in the last hour, which looks like password guessing")
    if r.odd_hour:
        out.append("Signed in at an unusual time (between midnight and 6 AM)")
    if r.logins_1h >= 4:
        out.append("Unusually many sign-in attempts within an hour")
    return out


def verdict_card(score, level, reasons):
    colour = LEVEL_COLOR[level]
    items = "".join(f"<li>{humanize(r)}</li>" for r in reasons) or (
        "<li>Nothing unusual compared with this user's normal behaviour.</li>"
    )
    html(
        "".join(
            [
                f'<div class="verdict" style="border-left-color:{colour}">',
                '<div class="verdict-top">',
                f'<div class="verdict-score">{score:g}<small> / 100</small></div>',
                f'<div>{badge(level)}<p class="verdict-action">{LEVEL_ACTION[level]}</p></div>',
                "</div>",
                f'<div class="meter"><div style="width:{min(score, 100)}%;background:{colour}"></div></div>',
                '<div class="reasons-title">Why this score</div>',
                f'<ul class="reasons">{items}</ul>',
                "</div>",
            ]
        )
    )


# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------
os.makedirs("data", exist_ok=True)
LIVE_LOG = "data/live_log.csv"

if not (os.path.exists("data/scored_events.csv") and os.path.exists("data/alerts.csv")):
    page_header("Data not found", "IntruX needs the scored login data before the dashboard can open.")
    st.info(
        "Run these two commands from the project folder, then refresh this page:\n\n"
        "`python generate_data.py`\n\n`python engine.py`"
    )
    st.stop()


@st.cache_data
def load_data():
    events = pd.read_csv("data/scored_events.csv", parse_dates=["timestamp"])
    flagged = pd.read_csv("data/alerts.csv", parse_dates=["timestamp"])
    return events, flagged


df, alerts = load_data()
normal = df[df.is_attack == 0]  # normal history = the user's "known behaviour"
all_users = sorted(df.user_id.unique(), key=lambda x: int(x.split("_")[1]))
cities = sorted(df.city.unique())

# ---------------------------------------------------------------------------
# Top navigation
# ---------------------------------------------------------------------------
PAGES = ["Overview", "Investigate a user", "Check a login", "Live sign-in demo"]
ICONS = {
    "Overview": "Overview",
    "Investigate a user": "Investigate",
    "Check a login": "Check a login",
    "Live sign-in demo": "Live demo",
}

brand_col, nav_col = st.columns([1, 2.4], vertical_alignment="center")
with brand_col:
    html(
        '<div class="brand"><div class="brand-mark">I</div><div>'
        '<div class="brand-name">IntruX</div>'
        '<div class="brand-sub">Account takeover detection</div></div></div>'
    )
with nav_col:
    page = st.radio(
        "Go to",
        PAGES,
        format_func=lambda p: ICONS[p],
        horizontal=True,
        label_visibility="collapsed",
        key="nav",
    )
html('<hr class="nav-line">')

# ---------------------------------------------------------------------------
# Page: Overview
# ---------------------------------------------------------------------------
if page == "Overview":
    days = (df.timestamp.max() - df.timestamp.min()).days + 1
    page_header(
        "Overview",
        f"IntruX reviewed {len(df):,} sign-ins from {df.user_id.nunique()} accounts over {days} days "
        f"and raised {len(alerts):,} high-risk alerts. Each alert explains what looked wrong.",
    )

    attacks = df[df.is_attack == 1]
    flagged_all = df[df.level == "High"]
    recall = (attacks.level == "High").mean() if len(attacks) else 0
    precision = (flagged_all.is_attack == 1).mean() if len(flagged_all) else 0

    html(
        "".join(
            [
                '<div class="kpi-row">',
                f'<div class="kpi"><div class="kpi-label">Sign-ins reviewed</div><div class="kpi-value">{len(df):,}</div>'
                f'<div class="kpi-note">across {days} days</div></div>',
                f'<div class="kpi"><div class="kpi-label">High-risk alerts</div><div class="kpi-value">{len(alerts):,}</div>'
                f'<div class="kpi-note">{precision:.0%} were real attacks in the test data</div></div>',
                f'<div class="kpi"><div class="kpi-label">Accounts affected</div><div class="kpi-value">{alerts.user_id.nunique()}</div>'
                f'<div class="kpi-note">out of {df.user_id.nunique()} accounts</div></div>',
                f'<div class="kpi"><div class="kpi-label">Attacks caught</div><div class="kpi-value">{recall:.0%}</div>'
                '<div class="kpi-note">of the simulated attack sign-ins</div></div>',
                "</div>",
            ]
        )
    )

    # Risk mix
    st.subheader("How risky were the sign-ins?")
    counts = df.level.value_counts().reindex(["Low", "Medium", "High"], fill_value=0)
    total = max(int(counts.sum()), 1)
    segments = "".join(
        f'<div style="width:{counts[l] / total * 100:.2f}%;background:{LEVEL_COLOR[l]}"></div>'
        for l in ["Low", "Medium", "High"]
    )
    legend = "".join(
        f'<span><span class="dot" style="background:{LEVEL_COLOR[l]}"></span>'
        f"{l}: {counts[l]:,} ({counts[l] / total:.1%})</span>"
        for l in ["Low", "Medium", "High"]
    )
    html(f'<div class="mix-bar">{segments}</div><div class="mix-legend">{legend}</div>')
    st.write("")

    left, right = st.columns(2, gap="large")
    with left:
        st.subheader("Alerts per day")
        daily = (
            alerts.assign(day=alerts.timestamp.dt.floor("D"))
            .groupby("day")
            .size()
            .reset_index(name="alerts")
        )
        show_chart(
            alt.Chart(daily)
            .mark_bar(color=BRAND, cornerRadiusTopLeft=2, cornerRadiusTopRight=2)
            .encode(
                x=alt.X("day:T", title=None, axis=alt.Axis(format="%d %b", labelAngle=0, tickCount=6)),
                y=alt.Y("alerts:Q", title=None),
                tooltip=[
                    alt.Tooltip("day:T", title="Day", format="%d %b"),
                    alt.Tooltip("alerts:Q", title="Alerts"),
                ],
            )
            .properties(height=250)
        )
    with right:
        st.subheader("What triggers alerts")
        signals = (
            alerts.reasons.fillna("").str.split(", ").explode().map(lambda r: categorize(r) if r else None).dropna()
        )
        sig = signals.value_counts().rename_axis("signal").reset_index(name="alerts")
        show_chart(
            alt.Chart(sig)
            .mark_bar(color=BRAND, cornerRadiusTopRight=2, cornerRadiusBottomRight=2)
            .encode(
                y=alt.Y("signal:N", sort="-x", title=None, axis=alt.Axis(labelLimit=200)),
                x=alt.X("alerts:Q", title=None),
                tooltip=[alt.Tooltip("signal:N", title="Signal"), alt.Tooltip("alerts:Q", title="Alerts")],
            )
            .properties(height=250)
        )

    # Alerts table
    st.subheader("Alerts")
    f1, f2, f3 = st.columns([2, 2, 2])
    search = f1.text_input("Find an account", placeholder="for example user_12")
    where = f2.selectbox("Sign-in location", ["All locations"] + sorted(alerts.city.unique()))
    order = f3.radio("Sort by", ["Highest risk", "Most recent"], horizontal=True)

    view = alerts.copy()
    if search.strip():
        view = view[view.user_id.str.contains(search.strip(), case=False)]
    if where != "All locations":
        view = view[view.city == where]
    view = view.sort_values("risk", ascending=False) if order == "Highest risk" else view.sort_values(
        "timestamp", ascending=False
    )

    st.caption(f"Showing {len(view):,} of {len(alerts):,} alerts")
    if view.empty:
        st.info("No alerts match these filters. Try clearing the search box.")
    else:
        table = pd.DataFrame(
            {
                "When": [when(t) for t in view.timestamp],
                "Account": view.user_id.values,
                "Signed in from": view.city.values,
                "Device": [device_label(d) for d in view.device],
                "Risk": view.risk.values,
                "Signals": [short_signals(r) for r in view.reasons],
            }
        )
        show_table(
            table,
            column_config={
                "Risk": st.column_config.ProgressColumn("Risk", min_value=0, max_value=100, format="%d"),
            },
        )
        st.download_button(
            "Download these alerts as CSV",
            view.to_csv(index=False).encode("utf-8"),
            file_name="intrux_alerts.csv",
            mime="text/csv",
        )

    with st.expander("How a sign-in gets its risk score"):
        st.markdown(
            "Each sign-in is compared with that account's normal behaviour. Every unusual signal adds points, "
            "and a machine-learning model (Isolation Forest) adds up to 40 more when the overall pattern is rare.\n\n"
            "| Signal | Points |\n|---|---|\n"
            "| Signed in from a new device | 25 |\n"
            "| Signed in from an unusual city | 30 |\n"
            "| Impossible travel between two sign-ins | 40 |\n"
            "| 3 or more failed attempts in an hour | 20 |\n"
            "| Sign-in between midnight and 6 AM | 10 |\n"
            "| 4 or more sign-ins in an hour | 10 |\n"
            "| Unusual overall pattern (ML model) | up to 40 |\n\n"
            "**0 to 30** is low risk (allow), **31 to 60** is medium (ask for a one-time passcode), "
            "and **61 and above** is high (block and require multi-factor authentication)."
        )

# ---------------------------------------------------------------------------
# Page: Investigate a user
# ---------------------------------------------------------------------------
elif page == "Investigate a user":
    page_header(
        "Investigate a user",
        "Pick an account to see its normal behaviour, how its risk changed over time, "
        "and which sign-ins looked suspicious.",
    )
    user = st.selectbox("Account", all_users)
    u = df[df.user_id == user].sort_values("timestamp")
    nu = normal[normal.user_id == user]
    usual_city = nu.city.mode()[0]
    hrs = nu.timestamp.dt.hour
    lo, hi = int(hrs.quantile(0.05)), int(hrs.quantile(0.95))
    n_flagged = int((u.level == "High").sum())

    html(
        f'<div class="profile"><div class="avatar">{user.split("_")[1]}</div><div>'
        f'<div class="profile-name">{user}</div>'
        f'<div class="profile-sub">Usually signs in from {usual_city}</div></div></div>'
    )
    html(
        "".join(
            [
                '<div class="kpi-row">',
                f'<div class="kpi"><div class="kpi-label">Usual city</div><div class="kpi-value" style="font-size:1.5rem">{usual_city}</div></div>',
                f'<div class="kpi"><div class="kpi-label">Registered devices</div><div class="kpi-value" style="font-size:1.5rem">{nu.device.nunique()}</div></div>',
                f'<div class="kpi"><div class="kpi-label">Usual sign-in time</div><div class="kpi-value" style="font-size:1.5rem">{hour12(lo)} to {hour12(hi)}</div></div>',
                f'<div class="kpi"><div class="kpi-label">High-risk sign-ins</div><div class="kpi-value" style="font-size:1.5rem">{n_flagged} of {len(u)}</div></div>',
                "</div>",
            ]
        )
    )

    st.subheader("Risk over time")
    chart_data = u[["timestamp", "risk", "level", "city", "device"]].copy()
    chart_data["device"] = chart_data.device.map(device_label)
    points = (
        alt.Chart(chart_data)
        .mark_circle(size=55, opacity=0.85)
        .encode(
            x=alt.X("timestamp:T", title=None, axis=alt.Axis(format="%d %b", labelAngle=0)),
            y=alt.Y("risk:Q", title="Risk score", scale=alt.Scale(domain=[0, 105])),
            color=alt.Color(
                "level:N",
                title=None,
                scale=alt.Scale(domain=list(LEVEL_COLOR), range=list(LEVEL_COLOR.values())),
                legend=alt.Legend(orient="top"),
            ),
            tooltip=[
                alt.Tooltip("timestamp:T", title="When", format="%d %b, %H:%M"),
                alt.Tooltip("city:N", title="City"),
                alt.Tooltip("device:N", title="Device"),
                alt.Tooltip("risk:Q", title="Risk"),
            ],
        )
    )
    guides = (
        alt.Chart(pd.DataFrame({"y": [30, 60]}))
        .mark_rule(strokeDash=[4, 4], color="#9AA5B1")
        .encode(y="y:Q")
    )
    show_chart((guides + points).properties(height=280))
    st.caption("Dashed lines mark the medium (30) and high (60) risk thresholds.")

    st.subheader("Sign-ins that needed attention")
    attention = u[u.level != "Low"].sort_values("risk", ascending=False).head(8)
    if attention.empty:
        st.success("None of this account's sign-ins looked suspicious.")
    else:
        show_table(
            pd.DataFrame(
                {
                    "When": [when(t) for t in attention.timestamp],
                    "Signed in from": attention.city.values,
                    "Device": [device_label(d) for d in attention.device],
                    "Risk": attention.risk.values,
                    "What looked wrong": ["; ".join(row_reasons(r, usual_city)) for r in attention.itertuples()],
                }
            ),
            column_config={
                "Risk": st.column_config.ProgressColumn("Risk", min_value=0, max_value=100, format="%d"),
            },
        )

    st.subheader("Recent sign-ins")
    recent = u.sort_values("timestamp", ascending=False).head(15)
    show_table(
        pd.DataFrame(
            {
                "When": [when(t) for t in recent.timestamp],
                "City": recent.city.values,
                "Device": [device_label(d) for d in recent.device],
                "Outcome": ["Signed in" if s else "Failed" for s in recent.success],
                "Risk": recent.risk.values,
                "Level": recent.level.values,
            }
        ),
        column_config={
            "Risk": st.column_config.ProgressColumn("Risk", min_value=0, max_value=100, format="%d"),
        },
    )

# ---------------------------------------------------------------------------
# Page: Check a login (what-if)
# ---------------------------------------------------------------------------
elif page == "Check a login":
    page_header(
        "Check a login",
        "Describe a sign-in and see how IntruX would score it. Nothing is saved, so feel free to experiment.",
    )
    sim_user = st.selectbox("Account", all_users)
    hist = normal[normal.user_id == sim_user]
    usual_city = hist.city.mode()[0]
    st.caption(f"{sim_user} usually signs in from {usual_city}.")

    col1, col2 = st.columns(2, gap="large")
    city = col1.selectbox("Signing in from", cities, index=cities.index(usual_city), key=f"sim_city_{sim_user}")
    device_type = col1.radio(
        "Device", ["A device this user has used before", "A new, unrecognised device"], key="sim_device"
    )
    hour = col2.select_slider("Time of day", options=list(range(24)), value=14, format_func=hour12, key="sim_hour")
    fails = col2.slider("Failed attempts in the last hour", 0, 10, 0, key="sim_fails")

    if st.button("Check this login", type="primary"):
        device = hist.device.iloc[0] if device_type.startswith("A device") else "new_unknown_device"
        score, level, reasons = score_login(hist, city, device, hour, fails)
        st.write("")
        verdict_card(score, level, reasons)

# ---------------------------------------------------------------------------
# Page: Live sign-in demo
# ---------------------------------------------------------------------------
else:
    page_header(
        "Live sign-in demo",
        "Try signing in to a demo account. Even with the correct password, a sign-in that does not "
        "match the owner's behaviour gets blocked.",
    )

    if "fails" not in st.session_state:
        st.session_state.fails = {}

    left, right = st.columns([5, 6], gap="large")

    with left:
        with st.container(border=True):
            st.markdown("#### Sign in")
            username = st.text_input("Username", "user_1", key="demo_user")
            password = st.text_input("Password", type="password", key="demo_pass")

            hist = normal[normal.user_id == username]
            devices = (sorted(hist.device.unique()) if len(hist) else []) + ["unknown_attacker_pc"]

            city = st.selectbox("Signing in from", cities, key="demo_city")
            device = st.selectbox("Device", devices, format_func=device_label, key="demo_dev")
            hour = st.select_slider(
                "Time of day (simulated)", options=list(range(24)), value=14, format_func=hour12, key="demo_hour"
            )
            clicked = st.button("Sign in", type="primary", key="demo_btn")

        with st.expander("Demo accounts and suggested scenarios"):
            st.markdown(
                "Usernames run from `user_1` to `user_50`. The password is the username followed by `@123`, "
                "for example `user_1@123`.\n\n"
                "| Scenario | What to enter | What you should see |\n|---|---|---|\n"
                "| Normal sign-in | Correct password, the user's usual city, a registered device, 2 PM | Low risk, signed in |\n"
                "| Stolen password | Correct password, a foreign city, Unrecognised PC, 3 AM | High risk, blocked |\n"
                "| Password guessing | Wrong password 3 or more times | Risk rises with each failure |"
            )

    with right:
        if not clicked:
            html(
                '<div class="hint">The result of each sign-in attempt appears here, along with the '
                "reasons behind the risk score.</div>"
            )
        elif len(hist) == 0:
            st.error(f"There is no account called {username}. Use a username from user_1 to user_50.")
        else:
            correct = password == f"{username}@123"
            if not correct:
                st.session_state.fails[username] = st.session_state.fails.get(username, 0) + 1
            fails = st.session_state.fails.get(username, 0)

            score, level, reasons = score_login(hist, city, device, hour, fails)

            if level == "High":
                st.error(
                    f"Sign-in blocked for {username}. This looks like a possible account takeover, "
                    "so multi-factor authentication is required."
                )
            elif level == "Medium":
                st.warning("Extra verification needed. A one-time passcode has been requested.")
            elif correct:
                st.success(f"Signed in. This sign-in matches {username}'s normal behaviour.")
                st.session_state.fails[username] = 0
            else:
                st.error("Wrong password. Check it and try again.")

            verdict_card(score, level, reasons)

            row = pd.DataFrame(
                [[pd.Timestamp.now(), username, city, device, score, ", ".join(reasons), level]],
                columns=["timestamp", "user_id", "city", "device", "risk", "reasons", "level"],
            )
            row.to_csv(LIVE_LOG, mode="a", header=not os.path.exists(LIVE_LOG), index=False)

    # Activity log
    if os.path.exists(LIVE_LOG):
        st.subheader("Sign-in activity")
        try:
            log = pd.read_csv(LIVE_LOG).tail(10).iloc[::-1]
            show_table(
                pd.DataFrame(
                    {
                        "When": [when(t) for t in pd.to_datetime(log.timestamp)],
                        "Account": log.user_id.values,
                        "Signed in from": log.city.values,
                        "Device": [device_label(d) for d in log.device],
                        "Risk": log.risk.values,
                        "Action": [LEVEL_SHORT_ACTION.get(l, l) for l in log.level],
                        "Signals": [short_signals(r) for r in log.reasons],
                    }
                ),
                column_config={
                    "Risk": st.column_config.ProgressColumn("Risk", min_value=0, max_value=100, format="%d"),
                },
            )
        except Exception:
            st.warning("The activity log could not be read. Clearing it will fix this.")
        if st.button("Clear activity log"):
            os.remove(LIVE_LOG)
            st.rerun()