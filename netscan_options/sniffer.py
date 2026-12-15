"""Sniffer: captures local network traffic and builds a traffic report."""

import msvcrt
import socket
import time
import ipaddress
from collections import Counter, defaultdict
from urllib.parse import parse_qsl

from scapy.all import DNS, DNSQR, ICMP, IP, TCP, UDP, Raw, conf, sniff

CAPTURE_STEP = 1
BAR_WIDTH = 30
MAX_HTTP_EVENTS = 50
HTTP_PORTS = (80, 8000, 8080)

packet_count = 0
capture_seconds = 0
http_events = []


def new_entry():
    """Empty counters for one IP address."""
    return {
        "sent": 0,
        "received": 0,
        "protocols": Counter(),
        "ports": Counter(),
        "dns": Counter(),
    }


stats = defaultdict(new_entry)


def read_http(payload):
    """Returns (request line, host, body) from a plain HTTP request, or None."""
    text = payload.decode("latin-1", errors="ignore")
    first_line = text.split("\r\n", 1)[0]
    if not first_line.startswith(("GET ", "POST ", "PUT ", "DELETE ", "HEAD ")):
        return None

    host = ""
    for line in text.split("\r\n")[1:]:
        if line.lower().startswith("host:"):
            host = line.split(":", 1)[1].strip()
            break

    body = ""
    if "\r\n\r\n" in text:
        body = text.split("\r\n\r\n", 1)[1].strip()[:200]

    return first_line, host, body


def handle_packet(packet):
    """Called by Scapy for each captured packet. Counts traffic and reads HTTP and DNS."""
    global packet_count
    packet_count += 1

    if IP not in packet:
        return

    size = len(packet)
    src = packet[IP].src
    dst = packet[IP].dst
    stats[src]["sent"] += size
    stats[dst]["received"] += size

    if TCP in packet:
        protocol, layer = "TCP", packet[TCP]
    elif UDP in packet:
        protocol, layer = "UDP", packet[UDP]
    elif ICMP in packet:
        protocol, layer = "ICMP", None
    else:
        protocol, layer = "OTHER", None

    stats[src]["protocols"][protocol] += size
    if layer is not None:
        service_port = layer.dport if layer.dport < 49152 else layer.sport
        stats[src]["ports"][service_port] += size

    if DNS in packet and DNSQR in packet and packet[DNS].qr == 0:
        name = packet[DNSQR].qname.decode(errors="ignore").rstrip(".")
        stats[src]["dns"][name] += 1

    if TCP in packet and packet[TCP].dport in HTTP_PORTS and Raw in packet and len(http_events) < MAX_HTTP_EVENTS:
        request = read_http(bytes(packet[Raw].load))
        if request:
            http_events.append((src, dst, *request))


def key_pressed():
    """Returns True if the user pressed a key."""
    return msvcrt.kbhit()


def get_capture_interface():
    """Returns the network interface that leads to the internet."""
    return conf.route.route("8.8.8.8")[0]


def run_capture():
    """Captures traffic until a key is pressed. Returns the counters per IP."""
    global packet_count, capture_seconds
    stats.clear()
    http_events.clear()
    packet_count = 0
    start = time.time()
    iface = get_capture_interface()

    print(f"Capturing on: {iface}")
    print("Capturing traffic. Press any key to stop.\n")

    while True:
        sniff(iface=iface, prn=handle_packet, timeout=CAPTURE_STEP, store=False)

        elapsed = int(time.time() - start)
        print(f"\rTime: {elapsed}s   Packets: {packet_count}", end="", flush=True)

        if key_pressed():
            capture_seconds = int(time.time() - start)
            msvcrt.getch()
            break

    print("\n")
    return dict(stats)


def human_size(num_bytes):
    """Formats a byte count as B, KB or MB."""
    if num_bytes >= 1_000_000:
        return f"{num_bytes / 1_000_000:.1f} MB"
    if num_bytes >= 1_000:
        return f"{num_bytes / 1_000:.1f} KB"
    return f"{num_bytes} B"


EXTRA_PORT_NAMES = {8009: "Google Cast", 1900: "SSDP", 5353: "mDNS", 8000: "http-alt"}


def format_port(port):
    """Returns a readable name for a port, such as 'https (443)'."""
    if port in EXTRA_PORT_NAMES:
        return f"{EXTRA_PORT_NAMES[port]} ({port})"
    try:
        return f"{socket.getservbyport(port, 'tcp')} ({port})"
    except OSError:
        pass
    if port >= 49152:
        return f"dynamic ({port})"
    return str(port)


def device_type(ip):
    """Returns 'local', 'internet', 'multicast' or 'broadcast' for an IP."""
    address = ipaddress.ip_address(ip)
    if address.is_multicast:
        return "multicast"
    if ip == "255.255.255.255" or ip.endswith(".255"):
        return "broadcast"
    if address.is_private:
        return "local"
    return "internet"


def format_request(event):
    """Returns the lines that describe one HTTP request."""
    src, dst, request, host, body = event
    lines = [f"{src} -> {dst}", f"{request}"]
    if host:
        lines.append(f"host: {host}")
    if body:
        fields = parse_qsl(body, keep_blank_values=True)
        if fields:
            for name, value in fields:
                lines.append(f"{name.strip()}: {value.strip()}")
        else:
            lines.append(f"data: {body}")
    return lines


def print_http_section(events):
    """Prints the plain HTTP requests, grouping repeated ones."""
    print("HTTP REQUESTS (plain text, not encrypted)")
    print("-" * 70)
    if not events:
        print("  none captured\n")
        return

    groups = []
    for event in events:
        if groups and groups[-1][0] == event:
            groups[-1][1] += 1
        else:
            groups.append([event, 1])

    for number, (event, count) in enumerate(groups, start=1):
        times = f"  (x{count})" if count > 1 else ""
        lines = format_request(event)
        print(f"  {number}. {lines[0]}{times}")
        for line in lines[1:]:
            print(f"       {line}")
        print()


def print_report(results):
    """Prints a readable report built from run_capture()."""
    total_activity = sum(d["sent"] + d["received"] for d in results.values()) or 1
    ranked = sorted(results.items(), key=lambda kv: kv[1]["sent"] + kv[1]["received"], reverse=True)

    print("=" * 70)
    print("NETWORK TRAFFIC REPORT")
    print("=" * 70)
    print(f"Duration: {capture_seconds}s   Packets: {packet_count}   Devices: {len(results)}")
    print()

    print("DEVICES")
    print("-" * 70)
    print(f"  {'IP':<16}{'TYPE':<11}{'SENT':<11}{'RECEIVED':<11}{'SHARE':<8}ACTIVITY")
    for ip, data in ranked:
        total = data["sent"] + data["received"]
        share = total / total_activity * 100
        bar = "#" * max(1, round(share / 100 * BAR_WIDTH))
        print(
            f"  {ip:<16}{device_type(ip):<11}{human_size(data['sent']):<11}"
            f"{human_size(data['received']):<11}{share:5.1f}%  {bar}"
        )

        protocols = data["protocols"]
        proto_sum = sum(protocols.values()) or 1
        proto_text = ", ".join(
            f"{name} {value / proto_sum * 100:.0f}%" for name, value in protocols.most_common()
        )
        if proto_text:
            print(f"      protocols: {proto_text}")

        top_ports = data["ports"].most_common(3)
        if top_ports:
            ports_text = ", ".join(f"{format_port(p)} {human_size(b)}" for p, b in top_ports)
            print(f"      top ports: {ports_text}")

        if data["dns"]:
            sites = ", ".join(name for name, _ in data["dns"].most_common(5))
            print(f"      sites (DNS): {sites}")
        print()

    print_http_section(http_events)

    all_ports = Counter()
    for data in results.values():
        all_ports.update(data["ports"])
    print("TOP PORTS ON THE NETWORK")
    print("-" * 70)
    if all_ports:
        for port, size in all_ports.most_common(5):
            print(f"  {format_port(port):<26}{human_size(size)}")
    else:
        print("  none captured")
    print("=" * 70)