"""netscan - main menu (entry point)."""

import os

from netscan_options import scanner
from netscan_options import scanner, sniffer, diagram

# Enables ANSI colors on Windows 11 terminals.
os.system("")

RED = "\033[97m"       # bright white
DARK_RED = "\033[37m"  # normal white
BOLD = "\033[1m"
RESET = "\033[0m"

last_scan = None  # result of option 1, used by option 3


def design_logo():
    logo = """\033[97m

 _   _      _   ____                  
| \ | | ___| |_/ ___|  ___ __ _ _ __  
|  \| |/ _ \ __\___ \ / __/ _` | '_ \ 
| |\  |  __/ |_ ___) | (_| (_| | | | |
|_| \_|\___|\__|____/ \___\__,_|_| |_|
\033[0m"""

    print(f"{logo}")


def clear_screen():
    os.system("cls")


def show_menu():
    options = [
        "1 - List IPs and open/closed ports",
        "2 - Network sniffer",
        "3 - Draw the network",
        "4 - Exit",
    ]
    print(BOLD + RED + "=" * 44 + RESET)
    for option in options:
        print(RED + "  " + option + RESET)
    print(BOLD + RED + "=" * 44 + RESET + "\n")


def show_error(msg):
    print(BOLD + RED + "[!] " + msg + RESET)


def pause():
    input(DARK_RED + "\nPress Enter to return to the menu..." + RESET)


def option_scan():
    """Option 1: find devices on the network and their ports."""
    global last_scan
    print(RED + "Scanning the network, please wait..." + RESET)
    last_scan = scanner.scan_network()
    if not last_scan:
        show_error("No devices found.")
        return

    print()
    print(BOLD + RED + f"{'IP':<16}{'TYPE':<13}{'PING':<9}OPEN PORTS" + RESET)
    print(RED + "-" * 62 + RESET)
    for dev in last_scan:
        ping = f"{dev['ping_ms']} ms" if dev["ping_ms"] is not None else "-"
        open_ports = ", ".join(map(str, dev["open_ports"])) or "none"
        print(RED + f"{dev['ip']:<16}{dev['type']:<13}{ping:<9}{open_ports}" + RESET)
        closed = ", ".join(map(str, dev["closed_ports"]))
        print(DARK_RED + f"{'':<16}closed: {closed}" + RESET)
    print(RED + f"\n{len(last_scan)} device(s) found." + RESET)


def option_sniffer():
    """Option 2: capture traffic until a key is pressed."""
    print(RED + "Capturing traffic. Press any key to stop." + RESET)
    summary = sniffer.run_capture()
    for ip, data in summary.items():
        print(RED + f"{ip:<15} sent: {data['sent']:<8} received: {data['received']}" + RESET)


def option_draw():
    """Option 3: draw the network from the last scan."""
    if last_scan is None:
        show_error("Run option 1 first to get the network data.")
        return
    gateway = scanner.get_gateway()
    print(RED + diagram.draw_network(gateway, last_scan) + RESET)


MENU = {
    "1": option_scan,
    "2": option_sniffer,
    "3": option_draw,
}


def main():
    while True:
        clear_screen()
        design_logo()
        show_menu()
        choice = input(BOLD + RED + "Choose> " + RESET).strip()

        if choice == "4":
            print(RED + "\nGoodbye!" + RESET)
            break
        if choice not in MENU:
            show_error("Invalid option, try again.")
            pause()
            continue
        MENU[choice]()
        pause()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(RED + "\n\nExited." + RESET)