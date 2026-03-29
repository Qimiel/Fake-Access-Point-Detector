import joblib
import pandas as pd
from ap_info import get_connected_ap
from vendor_oui import vendor_known

model = joblib.load("ap_client_detector.pkl")

def detect():
    ap = get_connected_ap()

    # iw scan
    ap["channel"] = 6
    ap["security_type"] = 2
    ap["cipher_count"] = 4
    ap["vendor_known"] = vendor_known(ap["bssid"])

    df = pd.DataFrame([{
        "channel": ap["channel"],
        "rssi": ap["rssi"],
        "band": 2,
        "security_type": ap["security_type"],
        "cipher_count": ap["cipher_count"],
        "max_bitrate": ap["max_bitrate"],
        "vendor_known": ap["vendor_known"],
    }])

    pred = model.predict(df)[0]
    prob = model.predict_proba(df)[0][1]

    if pred == 1:
        print(f" FAKE AP DETECTED (confidence {prob:.2f})")
    else:
        print(f"Legit AP (confidence {1 - prob:.2f})")

if __name__ == "__main__":
    detect()
