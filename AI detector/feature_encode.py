def encode_features(ap):
    band = 2 if ap["channel"] <= 14 else 5

    return {
        "channel": ap["channel"],
        "rssi": ap["rssi"],
        "band": band,
        "security_type": ap["security_type"],
        "cipher_count": ap["cipher_count"],
        "max_bitrate": ap["max_bitrate"],
        "vendor_known": ap["vendor_known"],
    }
