import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics import classification_report

COORDS = {"Delhi": (28.61, 77.21), "Mumbai": (19.07, 72.88), "Bengaluru": (12.97, 77.59),
          "London": (51.51, -0.13), "New York": (40.71, -74.0), "Moscow": (55.75, 37.62)}

def haversine(a, b):
    la1, lo1, la2, lo2 = map(np.radians, (*COORDS[a], *COORDS[b]))
    h = np.sin((la2-la1)/2)**2 + np.cos(la1)*np.cos(la2)*np.sin((lo2-lo1)/2)**2
    return 6371 * 2 * np.arcsin(np.sqrt(h))

df = pd.read_csv("data/login_events.csv", parse_dates=["timestamp"])
df = df.sort_values(["user_id", "timestamp"]).reset_index(drop=True)

# features
usual_city = df.groupby("user_id")["city"].agg(lambda s: s.mode()[0])
df["new_city"] = (df.city != df.user_id.map(usual_city)).astype(int)

dev_counts = df.groupby(["user_id", "device"]).size()
df["new_device"] = [int(dev_counts[(u, d)] < 5) for u, d in zip(df.user_id, df.device)]

df["odd_hour"] = (df.timestamp.dt.hour < 6).astype(int)
df["failed"] = 1 - df.success

g = df.set_index("timestamp").groupby("user_id")
df["logins_1h"] = g["success"].rolling("1h").count().values
df["fails_1h"] = g["failed"].rolling("1h").sum().values

# impossible travel
df["prev_city"] = df.groupby("user_id")["city"].shift()
df["prev_time"] = df.groupby("user_id")["timestamp"].shift()
df["dist_km"] = [haversine(a, b) if isinstance(a, str) else 0 for a, b in zip(df.prev_city, df.city)]
gap_h = ((df.timestamp - df.prev_time).dt.total_seconds() / 3600).clip(lower=0.01)
df["impossible_travel"] = ((df.dist_km > 500) & (df.dist_km / gap_h > 500)).astype(int)

# rule-based score
df["rule_score"] = (25*df.new_device + 30*df.new_city + 40*df.impossible_travel
                    + 20*(df.fails_1h >= 3) + 10*df.odd_hour + 10*(df.logins_1h >= 4))

# ML anomaly score
feats = ["new_device", "new_city", "impossible_travel", "fails_1h", "logins_1h", "odd_hour", "dist_km"]
iso = IsolationForest(contamination=0.06, random_state=42).fit(df[feats])
raw = -iso.score_samples(df[feats])
df["ml_score"] = MinMaxScaler().fit_transform(raw.reshape(-1, 1)).ravel() * 40

df["risk"] = (df.rule_score + df.ml_score).clip(upper=100).round(1)
df["level"] = pd.cut(df.risk, [-1, 30, 60, 101], labels=["Low", "Medium", "High"])

# alerts with reasons
def reasons(r):
    out = []
    if r.new_device: out.append("new device")
    if r.new_city: out.append("unusual location")
    if r.impossible_travel: out.append("impossible travel")
    if r.fails_1h >= 3: out.append(f"{int(r.fails_1h)} failed logins in 1h")
    if r.odd_hour: out.append("odd login hour")
    if r.logins_1h >= 4: out.append("high login frequency")
    return ", ".join(out)

alerts = df[df.level == "High"].copy()
alerts["reasons"] = alerts.apply(reasons, axis=1)
alerts[["timestamp", "user_id", "city", "device", "risk", "reasons"]].to_csv("data/alerts.csv", index=False)

# evaluation
print(classification_report(df.is_attack, (df.risk >= 60).astype(int), target_names=["normal", "attack"]))
df.to_csv("data/scored_events.csv", index=False)