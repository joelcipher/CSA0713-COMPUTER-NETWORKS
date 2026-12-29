"""Run the B1/B3 commands on YOUR computer and save the raw outputs.
Usage: python collect_measurements.py LABEL [--server IPERF3_SERVER_IP]
LABEL examples: wired_morning, wifi_near_evening, wifi_far_evening
"""
import argparse, datetime, pathlib, platform, shutil, subprocess

ap = argparse.ArgumentParser()
ap.add_argument("label")
ap.add_argument("--server", help="computer running: iperf3 -s")
ap.add_argument("--gateway", default="192.168.1.1", help="your default gateway")
args = ap.parse_args()
win = platform.system() == "Windows"
out = pathlib.Path("outputs") / args.label
out.mkdir(parents=True, exist_ok=True)

def run(name, cmd):
    if not shutil.which(cmd[0]):
        text = f"{cmd[0]} is not installed on this system\n"
    else:
        try:
            r = subprocess.run(cmd, capture_output=True, text=True,
                               errors="replace", timeout=300)
            text = r.stdout + r.stderr
        except subprocess.TimeoutExpired:
            text = "command timed out\n"
    stamp = datetime.datetime.now().isoformat(timespec="seconds")
    (out / f"{name}.txt").write_text(f"# {stamp}\n# {' '.join(cmd)}\n{text}",
                                     encoding="utf-8")
    print("saved", name)

if win:
    run("ipconfig", ["ipconfig", "/all"])
    run("interfaces", ["powershell", "-Command",
        "Get-NetAdapter | Format-Table Name,Status,LinkSpeed,FullDuplex"])
    run("wifi", ["netsh", "wlan", "show", "interfaces"])
else:
    run("ip_addr", ["ip", "addr"])
    run("ip_route", ["ip", "route"])
    run("dns", ["cat", "/etc/resolv.conf"])

# Local, another Indian city, outside India (change if unreachable)
targets = {"local": args.gateway, "india": "www.iitd.ac.in",
           "abroad": "www.mit.edu"}
for name, host in targets.items():
    run(f"ping_{name}", ["ping", "-n" if win else "-c", "30", host])
    run(f"trace_{name}", ["tracert" if win else "traceroute", host])

if args.server:
    base = ["iperf3", "-c", args.server, "-t", "20"]
    run("iperf_tcp_1", base)
    run("iperf_tcp_4", base + ["-P", "4"])
    run("iperf_udp_50M", base + ["-u", "-b", "50M"])
