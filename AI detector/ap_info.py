import subprocess
import re

def get_connected_ap():
    out = subprocess.check_output(["iw", "dev"], text=True)

    iface = None
    for line in out.splitlines():
        if line.strip().startswith("Interface"):
            iface = line.split()[1]

    if iface is None:
        raise RuntimeError("No Wi-Fi interface found")

    link = subprocess.check_output(
        ["iw", "dev", iface, "link"],
        text=True
    )

    if "Not connected" in link:
        raise RuntimeError("Not connected to any AP")

    ap = {}
    for line in link.splitlines():
        if "Connected to" in line:
            ap["bssid"] = line.split()[2]
        elif "SSID:" in line:
            ap["ssid"] = line.split("SSID:")[1].strip()
        elif "signal:" in line:
            ap["rssi"] = int(line.split()[1])
        elif "tx bitrate:" in line:
            ap["max_bitrate"] = int(float(line.split()[2]))

    return ap
