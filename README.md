![NetScan banner](docs/netscan.png)

NetScan is a command-line tool for Windows 11 that helps you explore your local network. It finds connected devices, identifies their type and manufacturer when possible, checks which TCP ports are open, and measures their response time.

This project is my final project for [CS50x](https://cs50.harvard.edu/x/) at Harvard University.

---

## Table of Contents

- [What It Does](#what-it-does)
- [How It Works](#how-it-works)
- [Requirements](#requirements)
- [Installation](#installation)
- [Usage](#usage)
- [Project Structure](#project-structure)
- [Limitations](#limitations)
- [Usage Notice](#usage-notice)
- [Project Decisions](#project-decisions)
- [License](#license)
- [Use of AI](#Use-of-AI)

---

## What It Does

When you start NetScan, a menu with four options appears:

| Option | Description |
|---|---|
| `1` | Scans the local network and shows each device's IP address, name or manufacturer, type, ping, and open TCP ports. |
| `2` | Network sniffer: captures local network traffic until you press a key, then shows the bytes sent and received by each IP address. |
| `3` | Draws a simple network diagram in the terminal, with the router at the top and the connected devices below it. It uses the results of the last scan. |
| `4` | Exits the program. |

### Example output of option 1

```text
IP              NAME                TYPE        PING    OPEN PORTS
192.168.18.1    unknown             electronic  1ms     53, 80
192.168.18.2    DESKTOP-USER        computer    1ms     135, 139, 445
192.168.18.10   random MAC          phone       2ms     -
```

---

## How It Works

The scanner relies mainly on **TCP**, plus a few commands that already come with Windows. It does not use Scapy, Npcap, or any external scanning library. The only feature that needs extra software is the sniffer (option 2).

### Finding devices on the network

1. **Detecting the local network.** NetScan opens a UDP socket to `8.8.8.8` to learn which local IP address Windows would use. No data is sent. From that address, it builds the `/24` network (for example, `192.168.18.0/24`).

2. **TCP probing.** Each address in the network is tested on the ports in `DISCOVERY_PORTS`, such as 80, 443, and 445. If any of them accepts a connection, the address is considered active.

3. **Reading the ARP table.** Some devices, especially smartphones, do not answer TCP probes. To avoid missing them, NetScan runs `arp -a`, which lists the devices Windows has already communicated with, along with their MAC addresses.

4. **Filtering the results.** Broadcast and multicast addresses are removed from the ARP results, so they are not listed as devices.

### Identifying each device

- **Name.** NetScan first tries a reverse DNS lookup with `gethostbyaddr`. If that returns nothing, it tries NetBIOS with `nbtstat -A`. For the computer running the scan, it uses `socket.gethostname()`.

- **Manufacturer.** The first three bytes of the MAC address (the OUI) are looked up in the IEEE database, stored in `oui.csv`.

- **Random MAC addresses.** Modern smartphones often use a randomized MAC address for privacy. When the second hexadecimal digit is `2`, `3`, `6`, `7`, `a`, `b`, `e`, or `f`, NetScan shows `random MAC` instead of guessing a manufacturer.

- **Device type.** There is no reliable way to know the type of every device remotely, so NetScan applies simple rules, in this order:
  1. If the name contains `iphone`, `android`, or `galaxy`, or the MAC is random, the type is `phone`.
  2. If port `62078` is open (a port associated with iPhones), the type is `phone`.
  3. If the name contains `desktop` or `laptop`, or port `445` or `3389` is open, the type is `computer`.
  4. Otherwise, the type is `electronic`.

### Checking ports and response time

- **Open ports.** Each device is tested against `COMMON_PORTS`, a list of about 40 common service ports. A port that accepts a TCP connection is shown as open.

- **Ping.** `ping -n 1` sends one ICMP packet and measures the response time.

To keep the scan fast, devices are checked at the same time, using threads.

### Protocols used

| Protocol | What it is used for |
|---|---|
| TCP | Finding active devices and checking open ports |
| ARP (`arp -a`) | Reading MAC addresses, including those of devices that do not answer TCP |
| UDP (no data sent) | Finding the local IP address and the network |
| ICMP (`ping`) | Measuring response time |
| DNS and NetBIOS | Getting device names |

---

## Requirements

- Windows 11
- Python 3.10 or higher
- [Npcap](https://npcap.com/), only for option 2
- A terminal running as **administrator**, only for option 2

---

## Installation

```bash
git clone https://github.com/Mello-dev1/NetScan.git
cd NetScan
pip install -r requirements.txt
```

### Manufacturer database (optional)

To show device manufacturers, NetScan needs the IEEE OUI database.

1. Find the IEEE OUI Registry and download its CSV file.
2. Save it as `netscan_options/oui.csv`, in the same folder as `scanner.py`.

Without this file, manufacturers show as `unknown`. The rest of the program works normally.

---

## Usage

Open a terminal in the project folder and run:

```bash
python main.py
```

Type the number of an option and press Enter.

- Option 1 takes a few seconds, because it checks many addresses and ports.
- For option 2, open the terminal **as administrator**.

---

## Project Structure

```text
NetScan/
├── main.py                 # Entry point: logo, menu, and option calls
├── netscan_options/
│   ├── __init__.py
│   ├── scanner.py          # Option 1: finds devices and checks ports
│   ├── sniffer.py          # Option 2: captures network traffic
│   ├── diagram.py          # Option 3: draws the network diagram
│   └── oui.csv             # Manufacturer database (downloaded separately)
├── demonstration_server/
│   └── demo_http.py        # Local HTTP server for the sniffer demonstration
├── docs/
│   ├── netscan.png
│   ├── demo.gif
│   └── menu.png
├── tests/
│   ├── __init__.py
│   └── test_netscan.py
├── requirements.txt
├── LICENSE
└── README.md
```

---

## Limitations

- **Windows 11 only.** `ipconfig`, `arp`, and `nbtstat` are Windows commands.
- **TCP only.** UDP ports are not checked. An open UDP port often cannot be confirmed, because many services do not reply.
- **Sample of ports.** Only the ports in `COMMON_PORTS` are tested, not all 65,535.
- **Type is an estimate.** The type is based on names, ports, and MAC patterns. A laptop with a random MAC address appears as `phone`.
- **Names are often missing.** Many home devices do not register a name, so they show as `unknown`.
- **Random MAC hides the manufacturer.** Devices with a random MAC show `random MAC` instead of the brand.
- **No exact model.** NetScan can identify the manufacturer, but not the model. For example, it can show that a device is from Apple, without telling whether it is an iPhone 15.
- **The sniffer sees only what reaches your PC.** On a normal Wi-Fi network, it captures your own traffic and broadcast packets, not the traffic between other devices.
- **Encrypted content stays hidden.** HTTPS traffic shows only addresses, ports, and data volume.

---

## Usage Notice

NetScan is for learning. Use it **only on your own network**, or on networks where you have explicit permission to test.

Scanning or capturing traffic on devices or networks you do not own, without permission, may be illegal.

The sniffer shows metadata and does not try to hide its activity. The scanner does not hide the origin of its requests either.

---

## Project Decisions

This section explains the decisions that shaped how NetScan works and why I made them.

### Protocols and how they are used

**TCP connections for discovery and port checks.** NetScan decides whether a device is alive, and which ports are open, by trying to open a TCP connection. If the connection completes, the port is open. This needs no administrator rights and no extra library. The trade-off is that it is slower than a raw SYN scan and only covers TCP.

**ARP table as a second source of devices.** Smartphones often ignore TCP probes, so a TCP-only scan missed them: it found 3 devices, while the ARP table showed 8. The ARP table lists the devices the PC has recently communicated with, so it fills that gap. It is read with `arp -a`, which comes with Windows.

**UDP used only to find the local address.** NetScan opens a UDP socket to `8.8.8.8` and reads the local address the system selects. No packet is sent. The step only tells the program which network prefix (`/24`) to scan.

**ICMP ping only for response time.** One `ping` per device measures latency. It does not decide whether a device exists, because many devices block ICMP.

**NetBIOS and reverse DNS for names.** Both are standard ways to resolve names on a local network. They are tried in order, and the name falls back to `unknown` when neither answers.

### Sniffer design

**Scapy with Npcap.** Python's standard library cannot capture packets on Windows. Npcap provides the driver, and Scapy reads the packets through it.

**Metadata only.** The sniffer counts bytes and packets per IP and records protocols and ports. It does not decrypt traffic, rebuild files, or save captured content. HTTPS stays unreadable, and that is expected.

**Stop with a key press.** The capture runs until the user presses a key, so the user decides how long to observe the traffic.

**Demonstration with fictional data.** `demo_http.py` runs on the user's own PC and serves a fake form. It shows how unencrypted HTTP exposes data, without using any real person's information.

### Scope and purpose

**Local network only.** The scanner works on the `/24` network of the PC running it. It does not scan external addresses.

**No anonymity or evasion features.** NetScan does not hide its source, randomize timing, or fragment packets to avoid detection. The goal is to learn how a local network is organized, and a visible tool keeps that goal clear.

**Legal boundaries.** Intercepting or observing communications that belong to other people is restricted in many countries. In Brazil, for example, interception of communications is regulated by Law 9.296/1996, and accessing another person's device without authorization can fall under Article 154-A of the Penal Code. For this reason, NetScan is documented for use only on your own network, and the demonstration uses a server and data created for the project.

---

## Use of AI

I used Claude as a supplementary AI copilot throughout the development of this project. It occasionally assisted me in exploring architectural approaches, considering how to organize the modules, and evaluating suitable protocols for different features. I also used it as a reference to clarify specific technical concepts, including TCP connections, ARP, NetBIOS, and packet capture, whenever needed. However, the implementation, testing, and validation of the code were carried out by me. I was responsible for the project's technical decisions, architecture, feature selection, and overall scope, using AI assistance only as a supporting resource during the development process.

---

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

---

## Author

Gustavo Mello Branco: [Mello-dev1](https://github.com/Mello-dev1)