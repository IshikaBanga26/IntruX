import pandas as pd

def score_login(history: pd.DataFrame, city, device, hour, fails):
    """history = past events of ONE user. Returns (score, level, reasons)."""
    score, reasons = 0, []
    usual_city = history.city.mode()[0]
    known_devices = set(history.device)

    if device not in known_devices:
        score += 25; reasons.append("new device")
    if city != usual_city:
        score += 30; reasons.append(f"unusual location (usual: {usual_city})")
    if city != usual_city and hour < 6:
        score += 15; reasons.append("foreign login at odd hour")
    if hour < 6:
        score += 10; reasons.append("odd login hour")
    if fails >= 3:
        score += 20; reasons.append(f"{fails} failed attempts")

    score = min(score, 100)
    level = "Low" if score <= 30 else "Medium" if score <= 60 else "High"
    return score, level, reasons

if __name__ == "__main__":      # quick tests: python scoring.py
    h = pd.DataFrame({"city": ["Delhi"] * 10, "device": ["dev_1_0"] * 10})
    print(score_login(h, "Delhi", "dev_1_0", 14, 0))      # expect Low
    print(score_login(h, "Delhi", "new_phone", 14, 0))    # expect Low/Medium
    print(score_login(h, "Moscow", "evil_pc", 3, 5))      # expect High