import random
import pandas as pd
from datetime import datetime, timedelta

random.seed(42)
HOME = ["Delhi", "Mumbai", "Bengaluru"]
FOREIGN = ["London", "New York", "Moscow"]

users = {
    f"user_{i}": {
        "city": random.choice(HOME),
        "devices": [f"dev_{i}_{k}" for k in range(random.randint(1, 2))],
        "hour": random.randint(8, 20),
    }
    for i in range(1, 51)
}

rows = []
start = datetime(2026, 10, 1)

# normal behaviour: 30 days, 1-3 logins/day
for uid, p in users.items():
    for d in range(30):
        for _ in range(random.randint(1, 3)):
            t = start + timedelta(days=d, hours=p["hour"] + random.uniform(-2, 2))
            rows.append([uid, t, p["city"], random.choice(p["devices"]), 1, 0])

# attacks: odd hour, foreign city, unknown device, burst of failed logins
for _ in range(60):
    uid = random.choice(list(users))
    t = start + timedelta(days=random.randint(5, 29),
                          hours=random.choice([1, 2, 3, 4]),
                          minutes=random.randint(0, 59))
    city = random.choice(FOREIGN)
    dev = f"dev_attacker_{random.randint(1, 5)}"
    burst = random.randint(1, 5)
    for i in range(burst):
        success = 1 if (i == burst - 1 and random.random() < 0.5) else 0
        rows.append([uid, t + timedelta(minutes=i), city, dev, success, 1])

df = pd.DataFrame(rows, columns=["user_id", "timestamp", "city", "device", "success", "is_attack"])
df = df.sort_values("timestamp")
df.to_csv("data/login_events.csv", index=False)
print(df.shape, df.is_attack.mean())