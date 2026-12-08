import re

BYTE_UNITS = ["Bytes", "KBytes", "MBytes", "GBytes", "TBytes"]
BIT_UNITS = ["bits/sec", "Kbits/sec", "Mbits/sec", "Gbits/sec", "Tbits/sec"]


def parser(output):
    intervals = []
    for line in output.splitlines():
        interval = re.search(r"^\[\s*\d+\]\s+(\d+\.\d+)-(\d+\.\d+)\s+sec", line)
        transfer = re.search(r"(\d+(?:\.\d+)?)\s+([KMGT]?Bytes)\b", line)
        bitrate = re.search(r"(\d+(?:\.\d+)?)\s+([KMGT]?bits/sec)\b", line)

        if not (interval and transfer and bitrate):
            continue
        if re.search(r"\b(sender|receiver)\s*$", line):
            continue

        start, end = interval.groups()
        if not 0.95 <= round(float(end) - float(start), 2) <= 1.05:
            continue



        value = {
            "Interval": start + "-" + end,
            "Transfer": float(transfer.group(1)) * 1024 ** (BYTE_UNITS.index(transfer.group(2)) - 2),
            "Bitrate": float(bitrate.group(1)) * 1000 ** (BIT_UNITS.index(bitrate.group(2)) - 2),
            "Retr": None,
            "Cwnd": None
        }
        intervals.append(value)
    return intervals
