# TomoeScan

![TomoeScan demo](docs/demo.gif)

![TomoeScan menu](docs/tomoescan.png)

Command-line tool for Windows 11 that discovers the devices on your local network, lists open and closed ports, captures traffic, and draws the topology in the terminal.

Final project for the CS50X course (Harvard).

## Features

1. **List IPs and ports**: finds connected devices and shows the open and closed ports of each one.
2. **Network sniffer**: captures local network traffic until you press a key and shows bytes sent and received per IP.
3. **Draw the network**: draws the router and the devices found in the last scan in the terminal.
4. **Exit**.

## Requirements

- Windows 11
- Python 3.10 or higher
- [Npcap](https://npcap.com/) installed (required for option 2)
- Run as **administrator** for option 2

## Installation

```
git clone https://github.com/Mello-dev1/TomoeScan.git
cd tomoescan
pip install -r requirements.txt
```

## Usage

Open the terminal as administrator and run:

```
python main.py
```

Choose an option from the menu and follow the instructions on screen.

## Structure

```
tomoescan/
├── main.py          # menu and entry point
├── tomoescan/
│   ├── scanner.py   # host and port discovery
│   ├── sniffer.py   # packet capture
│   └── diagram.py   # network drawing
├── demo_http.py     # test HTTP server for the sniffer demo
├── docs/
│   ├── demo.gif     # animated demo
│   └── menu.png     # menu screenshot
└── tests/
```

## Usage notice

Use TomoeScan **only on your own network** or on networks where you have explicit permission. The sniffer only shows metadata (IPs, ports, and data volume). Encrypted traffic, such as HTTPS, does not reveal its content.

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file.

## Author

Gustavo mello — [Mello-dev1](https://github.com/Mello-dev1)
