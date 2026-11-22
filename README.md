# IntruX: Digital Identity Theft & Account Takeover Detection Engine

Detects suspicious account activity that may indicate a compromised account. IntruX analyses login behaviour, device and location changes, and login frequency, then calculates a risk score and generates alerts with the reasons behind them.

Even when an attacker has the **correct password**, the system can still flag the login because the *behaviour* does not match the real user.

## How it works

```
Login events -> Feature extraction -> Rule score + ML score -> Risk level -> Alerts
```

1. Each login is compared with that user's normal behaviour (usual city, known devices, usual hours).
2. Every suspicious signal adds points to a rule-based risk score.
3. An Isolation Forest adds an anomaly score on top, to catch unusual combinations the rules do not cover.
4. The final score maps to a risk level, and High-risk logins generate an alert with reasons.

## Detection signals

| Signal | What it checks |
|---|---|
| New device | Device not seen before for this user |
| New city | Login from a city other than the user's usual one |
| Impossible travel | Distance between two logins is too large for the time gap |
| Failed logins | Number of failed attempts in the last hour (brute-force indicator) |
| Login frequency | Number of login attempts in the last hour |
| Odd login hour | Login at an unusual time of day (for example, 1 to 5 AM) |

## Risk levels

| Score | Level | Suggested action |
|---|---|---|
| 0 to 30 | Low | Allow login |
| 31 to 60 | Medium | Ask for OTP |
| 61 and above | High | Block login, require MFA, raise alert |

## Project structure

```
IntruX/
├── data/                  # generated CSVs (login_events, scored_events, alerts, live_log)
├── generate_data.py       # creates synthetic login data
├── engine.py              # batch detection engine (features, rules, ML, alerts, evaluation)
├── scoring.py             # shared single-login scoring function used by the dashboard
├── app.py                 # Streamlit dashboard (4 tabs)
├── requirements.txt
└── README.md
```

## Files

### `generate_data.py`
Creates synthetic login data in `data/login_events.csv`.
- 50 users, each with a usual city, known devices and usual login hours
- 30 days of normal logins
- Injected attack events (foreign city, unknown device, odd hours, bursts of failed logins)
- `is_attack` label, used only for evaluation

### `engine.py`
Reads the login data and scores every event.
- **Features:** new device, new city, impossible travel, failed logins per hour, logins per hour, odd login hour
- **Rule-based score:** weighted points per suspicious signal
- **ML score:** Isolation Forest anomaly score
- **Outputs:** `data/scored_events.csv`, `data/alerts.csv` (with reasons), and a precision/recall report in the terminal

### `scoring.py`
One reusable function, `score_login(history, city, device, hour, fails)`, that scores a single login against a user's history and returns `(score, level, reasons)`. The dashboard's demo tabs use it, so they always agree with each other. Run `python scoring.py` for three quick self-tests (expected: Low, Low/Medium, High).

### `app.py`
Streamlit dashboard with four tabs:

| Tab | What it shows |
|---|---|
| Overview | Total logins, high-risk alerts, users affected, average risk, risk distribution, alerts table |
| User Investigation | Pick a user to see their usual city, known devices, risk timeline and recent logins |
| Simulate Login | What-if tool: choose user, city, device type, hour and failed attempts to get a live score |
| Live Login Demo | Fake login page with real demo accounts, a failed-attempt counter and a live event log |

## Setup and run

```bash
pip install -r requirements.txt
mkdir data                    # skip if the folder already exists
python generate_data.py
python engine.py
python scoring.py             # optional quick self-test
streamlit run app.py
```

Run all commands from inside the `IntruX` folder. The dashboard opens at http://localhost:8501.

## Demo guide (Live Login Demo tab)

Demo accounts: usernames `user_1` to `user_50`, password = `<username>@123` (for example `user_1@123`).

| Scenario | Inputs | Expected result |
|---|---|---|
| Normal login | Correct password, usual city, known device, 2 PM | Low risk, login allowed |
| Stolen password | Correct password, foreign city, `unknown_attacker_pc`, 3 AM | High risk, blocked, reasons listed |
| Brute force | Wrong password 3 or more times | Score rises with each failure, alert mentions failed attempts |

Every attempt is saved to `data/live_log.csv` and shown in the live log table.

## Evaluation

`engine.py` compares its High-risk predictions with the `is_attack` labels and prints precision, recall and F1.
- **Precision:** of the alerts raised, how many were real attacks
- **Recall:** of the real attacks, how many were caught

Add your own results here after running the engine:

| Metric | Value |
|---|---|
| Precision | _fill in_ |
| Recall | _fill in_ |
| F1 | _fill in_ |

## Limitations

- Data is synthetic, and location and device metadata are simulated
- The attack patterns are very distinctive, and the ML model is trained and evaluated on the same data, so real-world performance would be lower
- Rule weights are fixed, not learned
- VPNs and proxies are not detected
- The dashboard scores a single login with `scoring.py` (rules only), while the batch engine also adds the Isolation Forest score, so the numbers can differ slightly
- The demo login uses simple hard-coded passwords and is not a real authentication system

## Tech stack

Python, Pandas, scikit-learn (Isolation Forest), Streamlit

## Contributing

1. `git pull origin main`
2. Create a branch: `git checkout -b feature-name`
3. Commit and push your branch
4. Open a Pull Request

## Future scope

- Real IP geolocation
- Device fingerprinting
- MFA step-up for high-risk logins
- Email/SMS alerts
- Admin feedback loop for false alerts
- Supervised model to learn rule weights
- Live API integration with a real login system