from scapy.all import *
import pandas as pd
import hashlib
import time
from collections import defaultdict

dataset = []
ap_stats = defaultdict(lambda: {
    "rssi": [],
    "last_beacon": 0,
    "beacon_intervals": [],
    "fingerprints": set(),
    "deauths": 0,
    "probe_responses": 0,
    "beacons": 0,
    "start_time": time.time()
})

def fingerprint(pkt):
    """fingerprint"""
    ssid = pkt.info.decode(errors="ignore")
    bssid = pkt.addr3
     # channel = int(ord(pkt[Dot11Elt:3].info)) if pkt.haslayer(Dot11Elt:3) else 0
    elt = pkt.getlayer(Dot11Elt,ID = 3)
    channel = int(elt.info[0]) if elt else 0

    crypto = pkt.sprintf("{Dot11Beacon:%Dot11Beacon.cap%}")
   # rates = pkt[Dot11Elt:1].info if pkt.haslayer(Dot11Elt:1) else b""
    eltt = pkt.getlayer(Dot11Elt, ID = 1)
    rates = eltt.info if eltt else b""
    raw = f"{ssid}{bssid}{channel}{crypto}{rates}".encode()
    return hashlib.sha256(raw).hexdigest()

def process_beacon(pkt):
    bssid = pkt.addr3
    stats = ap_stats[bssid]
    
    
    if pkt.haslayer(RadioTap) and hasattr(pkt[RadioTap], "dBm_AntSignal"):
        stats["rssi"].append(pkt[RadioTap].dBm_AntSignal)

    
    now = time.time()
    if stats["last_beacon"] != 0:
        interval = now - stats["last_beacon"]
        stats["beacon_intervals"].append(interval)
    stats["last_beacon"] = now

    
    fp = fingerprint(pkt)
    stats["fingerprints"].add(fp)

    stats["beacons"] += 1

def process_deauth(pkt):
    bssid = pkt.addr3
    ap_stats[bssid]["deauths"] += 1

def process_probe_response(pkt):
    bssid = pkt.addr3
    ap_stats[bssid]["probe_responses"] += 1

def extract_features():
    rows = []
    for bssid, s in ap_stats.items():
        if len(s["rssi"]) == 0:
            continue
        
        row = {
            "bssid": bssid,
            "rssi_mean": sum(s["rssi"]) / len(s["rssi"]),
            "rssi_std": pd.Series(s["rssi"]).std(),
            "beacon_interval": pd.Series(s["beacon_intervals"]).mean() if s["beacon_intervals"] else 0,
            "supported_rates_count": 0,  
            "security_type": 0,          
            "country_info_present": 0,
            "num_deauths": s["deauths"],
            "probe_resp_rate": s["probe_responses"] / (time.time() - s["start_time"]),
            "beacon_rate": s["beacons"] / (time.time() - s["start_time"]),
            "fingerprint_change_count": len(s["fingerprints"])
        }
        rows.append(row)
    return rows

def sniff_packets():
    print("[*] Sniffing...")
    sniff(iface="wlp0s20u3", 
          prn=handle_packet, store=0)

def handle_packet(pkt):
    if pkt.haslayer(Dot11Beacon):
        process_beacon(pkt)
    elif pkt.haslayer(Dot11Deauth):
        process_deauth(pkt)
    elif pkt.haslayer(Dot11ProbeResp):
        process_probe_response(pkt)

    print(pkt.summary())

if __name__ == "__main__":
    sniff_packets()
