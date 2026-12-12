"""TomoeScan - main menu (entry point)."""

import os

from tomoescan_options import diagram, scanner, sniffer

# Enables ANSI colors on Windows 11 terminals.
os.system("")

RED = "\033[91m"
DARK_RED = "\033[31m"
BOLD = "\033[1m"
RESET = "\033[0m"

last_scan = None  # result of option 1, used by option 3


def design_logo():
    logo = """\033[31m
                    ⠀⣠⠤⠄⠀⠀⠀⠀⠀⠀⠈⠉⠉⠉⠉⠙⠒⠒⠒⢤⡀
                    ⢠⣤⣤⣴⣶⣶⣶⣶⣤⣤⠀⣤⣤⣤⣤⣄⣀⡀⠀⠀⠀⠀⠀⠀⠀⣀⡀
                    ⠚⢿⣿⣿⣿⣿⣿⣿⣿⠃⠀⠹⣿⣦⠙⠻⢿⣿⣷⣿⣶⠤⠀⠀⠀⠀⠈⠉⢦⡀
                    ⠐⢬⢿⣿⣿⣿⣿⣿⣿⠀⠀⠀⠹⣿⣷⣄⢀⣾⣿⣿⢄⣠⣾⣿⠗⢲⠀⢀⡀
                    ⠀⠀⠠⠹⣿⣿⣿⣿⣿⠀⠀⣠⣾⣿⣿⣿⣿⠻⠟⣷⣿⣿⣿⣧⠀⠀⠐⣿⣿⣶⣄⡀
                    ⠀⠀⠀⠀⢜⢿⣿⣿⣿⣆⢠⣿⣿⣿⣿⢿⣿⠀⢀⣿⣿⣾⣿⣿⣷⡀⢠⣿⣿⣿⣿⣿⣷⣄⡀
                    ⠀⢀⡀⠀⠀⠑⢝⠿⣿⣿⣦⠀⠀⠀⠀⠸⣿⡇⣼⣿⠉⠛⢛⢛⠿⢃⣾⣿⣿⣿⣿⣿⣿⣿⣿⣦⠄
                    ⠀⠀⠙⢦⡀⠀⠀⠁⠈⠙⡿⢷⡀⠀⠀⠀⢻⣿⡿⠃⠀⠀⠀⣀⣶⣿⣿⣿⣿⣿⡿⢿⠛⠉⠁⣀⡏
                    ⠀⠀⠀⠀⠀⠉⠓⠤⠀⠀⠀⠁⠀⠀⠀⠘⠒⠻⠥⠤⠀⠀⡐⢛⡛⠛⠛⠍⠉⠁⠀⠀⠀⠀⠀⠀⠞⠁


▄▄▄█████▓ ▒█████   ███▄ ▄███▓ ▒█████  ▓█████   ██████  ▄████▄   ▄▄▄       ███▄    █ 
▓  ██▒ ▓▒▒██▒  ██▒▓██▒▀█▀ ██▒▒██▒  ██▒▓█   ▀ ▒██    ▒ ▒██▀ ▀█  ▒████▄     ██ ▀█   █ 
▒ ▓██░ ▒░▒██░  ██▒▓██    ▓██░▒██░  ██▒▒███   ░ ▓██▄   ▒▓█    ▄ ▒██  ▀█▄  ▓██  ▀█ ██▒
░ ▓██▓ ░ ▒██   ██░▒██    ▒██ ▒██   ██░▒▓█  ▄   ▒   ██▒▒▓▓▄ ▄██▒░██▄▄▄▄██ ▓██▒  ▐▌██▒
▒██▒ ░ ░ ████▓▒░▒██▒   ░██▒░ ████▓▒░░▒████▒▒██████▒▒▒ ▓███▀ ░ ▓█   ▓██▒▒██░   ▓██░
▒ ░░   ░ ▒░▒░▒░ ░ ▒░   ░  ░░ ▒░▒░▒░ ░░ ▒░ ░▒ ▒▓▒ ▒ ░░ ░▒ ▒  ░ ▒▒   ▓▒█░░ ▒░   ▒ ▒ 
    ░      ░ ▒ ▒░ ░  ░      ░  ░ ▒ ▒░  ░ ░  ░░ ░▒  ░ ░  ░  ▒     ▒   ▒▒ ░░ ░░   ░ ▒░
░      ░ ░ ░ ▒  ░      ░   ░ ░ ░ ▒     ░   ░  ░  ░  ░          ░   ▒      ░   ░ ░ 
            ░ ░         ░       ░ ░     ░  ░      ░  ░ ░            ░  ░         ░ 
                                                      ░                             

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
    for dev in last_scan:
        print(RED + f"{dev['ip']:<15} {dev['type']:<12} {dev['name']}" + RESET)
        print(RED + f"    open:   {dev['open_ports'] or 'none'}" + RESET)
        print(RED + f"    closed: {dev['closed_ports'] or 'none'}" + RESET)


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
    devices = [(dev["type"], dev["ip"]) for dev in last_scan]
    print(RED + diagram.draw_network(gateway, devices) + RESET)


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