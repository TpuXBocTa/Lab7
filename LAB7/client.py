import argparse
import subprocess
from . import parser

SERVER_IP = "192.142.0.100"


def client(server_ip=SERVER_IP, port=5201, bitrate=None, udp=False):
    command = ["iperf3", "-c", server_ip, "-p", str(port), "-i", "1", "-t", "10"]
    if bitrate:
        command += ["-b", bitrate]
    if udp:
        command.append("-u")

    try:
        process = subprocess.Popen(command, stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, text=True)
    except OSError as error:
        return "", str(error)
    try:
        output, error = process.communicate(timeout=20)
    except subprocess.TimeoutExpired:
        process.kill()
        output, error = process.communicate()
        return output, "Execution timed out"
    if process.returncode and not error.strip():
        error = f"Exit code: {process.returncode}"
    return output, error


if __name__ == "__main__":
    args = argparse.ArgumentParser()
    args.add_argument("--bandwidth")
    args.add_argument("--server-port", type=int, default=5201)
    args.add_argument("--udp-mode", action="store_true")
    options = args.parse_args()
    output, error = client(port=options.server_port, bitrate=options.bandwidth, udp=options.udp_mode)
    if error.strip():
        print("TEST FAILED:", error)
        raise SystemExit(1)
    print(output)
    if options.udp_mode:
        raise SystemExit(0)
    intervals = parser.parser(output)
    passed = len(intervals) >= 10
    for value in intervals:
        ok = value["Transfer"] > 2 and value["Bitrate"] > 20
        print(value, "PASS" if ok else "FAIL")
        if not ok:
            passed = False
    print("TEST PASSED" if passed else "TEST FAILED")
    raise SystemExit(0 if passed else 1)
