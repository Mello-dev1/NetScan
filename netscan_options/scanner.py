"""Scanner: finds devices on the local network and their open ports."""

import csv
import ipaddress
import re
import socket
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

COMMON_PORTS = [
    20, 21, 22, 23, 25, 53,
    80, 110, 111, 135, 139, 143,
    161, 389, 443, 445, 465, 587,
    993, 995, 1433, 1521, 2049,
    3306, 3389, 5432, 5900, 5985,
    6379, 8000, 8080, 8443, 8888,
    9000, 9090, 9200, 27017, 62078,
]

DISCOVERY_PORTS = [21, 22, 23, 25, 53, 80, 443, 445, 3389, 8080, 8443]

TIMEOUT = 0.3
WORKERS = 100
OUI_FILE = Path(__file__).parent / "oui.csv"
_oui_cache = None


def get_local_ip():
    """Returns this PC's IP address."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try:
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
        except OSError:
            return "127.0.0.1"


def get_gateway():
    """Returns the router's IPv4 address from ipconfig."""
    output = subprocess.run(
        ["ipconfig"], capture_output=True, text=True, encoding="cp850", errors="ignore"
    ).stdout
    lines = output.splitlines()
    for i, line in enumerate(lines):
        if "Gateway" in line:
            for candidate in lines[i:i + 3]:
                match = re.search(r"(\d{1,3}(?:\.\d{1,3}){3})", candidate)
                if match:
                    return match.group(1)
    return None


def is_port_open(ip, port):
    """Returns True if the port accepts a TCP connection."""
    try:
        with socket.create_connection((ip, port), timeout=TIMEOUT):
            return True
    except OSError:
        return False


def scan_ports(ip, ports):
    """Returns a sorted list of the open ports."""
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        results = pool.map(lambda p: (p, is_port_open(ip, p)), ports)
        return sorted(port for port, is_open in results if is_open)


def discover_hosts(network):
    """Returns the IPs in the network that answer on a discovery port."""
    ips = [str(ip) for ip in network.hosts()]
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        alive = pool.map(
            lambda ip: any(is_port_open(ip, p) for p in DISCOVERY_PORTS), ips
        )
        return [ip for ip, is_alive in zip(ips, alive) if is_alive]


def read_arp_table():
    """Returns a dict of {ip: mac} from the arp -a command."""
    output = subprocess.run(
        ["arp", "-a"], capture_output=True, text=True, encoding="cp850", errors="ignore"
    ).stdout
    table = {}
    for line in output.splitlines():
        match = re.search(
            r"(\d{1,3}(?:\.\d{1,3}){3})\s+([0-9a-fA-F]{2}(?:-[0-9a-fA-F]{2}){5})", line
        )
        if match:
            table[match.group(1)] = match.group(2).upper()
    return table


def is_unicast_host(ip, network):
    """True for a real device IP inside the network (not broadcast or multicast)."""
    address = ipaddress.ip_address(ip)
    return (
        address in network
        and address != network.broadcast_address
        and not address.is_multicast
    )


def get_netbios_name(ip):
    """Returns the NetBIOS name announced by the device, or None."""
    try:
        output = subprocess.run(
            ["nbtstat", "-A", ip],
            capture_output=True, text=True, encoding="cp850", errors="ignore",
            timeout=3,
        ).stdout
    except (subprocess.TimeoutExpired, OSError):
        return None
    match = re.search(r"^\s*(\S+)\s+<00>\s+UNIQUE", output, re.MULTILINE)
    return match.group(1) if match else None


def get_name(ip):
    """Returns the device name, or 'unknown' if it has none."""
    if ip == get_local_ip():
        return socket.gethostname()
    try:
        name = socket.gethostbyaddr(ip)[0]
        if name != "-":
            return name
    except OSError:
        pass
    return get_netbios_name(ip) or "unknown"


def ping_ms(ip):
    """Returns the response time in ms, or None if there is no reply."""
    output = subprocess.run(
        ["ping", "-n", "1", "-w", "500", ip],
        capture_output=True, text=True, encoding="cp850", errors="ignore",
    ).stdout
    match = re.search(r"(?:tempo|time)[=<]\s*(\d+)ms", output, re.IGNORECASE)
    return int(match.group(1)) if match else None


def is_random_mac(mac):
    """True if the MAC is randomized (common on phones)."""
    return len(mac) > 1 and mac[1] in "2367abefABEF"


def load_oui():
    """Loads the IEEE vendor table once: {'AABBCC': 'Vendor name'}."""
    global _oui_cache
    if _oui_cache is None:
        _oui_cache = {}
        if OUI_FILE.exists():
            with open(OUI_FILE, encoding="utf-8", errors="ignore") as f:
                for row in csv.DictReader(f):
                    _oui_cache[row["Assignment"].upper()] = row["Organization Name"]
    return _oui_cache


def get_vendor(mac):
    """Returns the manufacturer from the first 3 bytes of the MAC."""
    if not mac or mac == "unknown":
        return "unknown"
    if is_random_mac(mac):
        return "random MAC"
    prefix = mac.replace("-", "")[:6].upper()
    return load_oui().get(prefix, "unknown")


def classify(name, open_ports, mac):
    """Guesses the device type. Returns 'electronic' if unsure."""
    lowered = name.lower()
    if "iphone" in lowered or "android" in lowered or "galaxy" in lowered:
        return "phone"
    if 62078 in open_ports or is_random_mac(mac):
        return "phone"
    if "desktop" in lowered or "laptop" in lowered or 3389 in open_ports or 445 in open_ports:
        return "computer"
    return "electronic"


def scan_device(ip, macs):
    """Collects all the data for one device."""
    open_ports = scan_ports(ip, COMMON_PORTS)
    name = get_name(ip)
    mac = macs.get(ip, "unknown")
    return {
        "ip": ip,
        "name": name,
        "mac": mac,
        "vendor": get_vendor(mac),
        "type": classify(name, open_ports, mac),
        "ping_ms": ping_ms(ip),
        "status": "active",
        "open_ports": open_ports,
        "closed_ports": [p for p in COMMON_PORTS if p not in open_ports],
    }


def scan_network(local_ip=None):
    """Main function: returns a list with the data of each device."""
    local_ip = local_ip or get_local_ip()
    network = ipaddress.ip_network(f"{local_ip}/24", strict=False)

    alive = set(discover_hosts(network))
    macs = read_arp_table()
    alive |= {ip for ip in macs if is_unicast_host(ip, network)}
    alive = sorted(alive, key=ipaddress.ip_address)

    with ThreadPoolExecutor(max_workers=10) as pool:
        return list(pool.map(lambda ip: scan_device(ip, macs), alive))