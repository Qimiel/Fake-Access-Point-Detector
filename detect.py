import joblib
import pandas as pd
from scapy.all import *
from packetsniffer import ap_stats, extract_features,sniff_packets

model = joblib.load("fake_ap_detector.pkl")

def classify_aps():
    rows = extract_features()
    df = pd.DataFrame(rows)
    preds = model.predict(df)

    for i, row in df.iterrows():
        label = preds[i]
        alert = "FAKE AP DETECTED" if label == 1 else "OK"
        print(f"{row['bssid']} → {alert}")

def monitor():
    print("[*] Monitoring for fake APs...")
    sniff_packets()
   # sniff(iface="wlp2s0", prn=lambda x: None, store=0)


    while True:
        time.sleep(10)
        classify_aps()

if __name__ == "__main__":
    monitor()
