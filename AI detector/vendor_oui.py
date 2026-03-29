KNOWN_OUIS = {
    "00:11:22",
    "3C:84:6A",
    "F4:F5:E8",
}

def vendor_known(bssid):
    return 1 if bssid[:8].upper() in KNOWN_OUIS else 0
