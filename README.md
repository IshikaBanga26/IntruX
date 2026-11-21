# IntruX: Digital Identity Theft & Account Takeover Detection Engine

Detects suspicious account activity that may indicate a compromised account by analysing login behaviour, device and location changes, and login frequency, then calculating a risk score and generating alerts.

## How it works

```
Login events → Feature extraction → Rule score + ML score → Risk level → Alerts
```

## Project structure

```
IntruX/
├── data/                  # generated CSVs
├── generate_data.py       # creates synthetic login data
├── engine.py              # detection engine
├── app.py                 # Streamlit dashboard (in progress)
├── requirements.txt
└── README.md
```

## Files

### `generate_data.py`
Creates synthetic login data in `data/login_events.csv`.
- 50 users, each with a usual city, known devices and usual login hours
- 30 days of normal logins
- Injected attack events (foreign city, unknown device, odd hours, bursts of failed logins)
- `is_attack` label used only for evaluation

### `engine.py`
Reads the login data and scores every event.
- **Features:** new device, new city, impossible travel, failed logins per hour, logins per hour, odd login hour
- **Rule-based score:** weighted points per suspicious signal
- **ML score:** Isolation Forest anomaly score
- **Risk level:** Low (0–30), Medium (31–60), High (61+)
- **Outputs:** `data/scored_events.csv`, `data/alerts.csv` (with reasons), and a precision/recall report in the terminal

## Setup and run

```bash
pip install -r requirements.txt
python generate_data.py
python engine.py
streamlit run app.py
```

## Tech stack
Python, Pandas, scikit-learn, Streamlit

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