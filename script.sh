#!/bin/bash


IFACE="wlp0s20u3"
MON_IFACE="${IFACE}mon"
CAPTURE_TIME=60     
PYTHON=python3        

echo "[*] Starting automated Fake AP ML detection pipeline..."
echo "[*] Enabling monitor mode..."
sudo airmon-ng stop $MON_IFACE &>/dev/null
sudo airmon-ng start $IFACE

sleep 2
echo "[+] Monitor mode enabled on $MON_IFACE"


echo "[*] Starting packet capture for dataset..."
$PYTHON capture_features.py &
CAPTURE_PID=$!

echo "[*] Capturing Wi-Fi frames for $CAPTURE_TIME seconds..."
sleep $CAPTURE_TIME

echo "[*] Stopping capture..."
sudo kill $CAPTURE_PID
sleep 1


echo "[*] Extracting feature rows to dataset.csv..."
$PYTHON - <<EOF
from capture_features import extract_features
import pandas as pd

rows = extract_features()
df = pd.DataFrame(rows)
df.to_csv("dataset.csv", index=False)
print("[+] dataset.csv written with", len(df), "rows")
EOF


echo "[*] Training ML model..."
$PYTHON train_model.py

if [ ! -f "fake_ap_detector.pkl" ]; then
    echo "[!] Model training failed. Exiting."
    exit 1
fi
echo "[+] Model trained successfully."


echo "[*] Starting real-time fake AP detector..."
echo "========================================="
echo "[!] Press CTRL + C to stop detection."
echo "========================================="

$PYTHON detect_realtime.py

trap "echo '[*] Cleaning up...'; sudo airmon-ng stop $MON_IFACE; exit 0" SIGINT
