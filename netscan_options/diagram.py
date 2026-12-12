"""Diagram: draws the network in the terminal."""

BOX_WIDTH = 16
GAP = 3
PER_ROW = 3
LABELS = {"computer": "Computer", "phone": "Phone", "electronic": "Electronic"}


def make_box(device_type, ip):
    label = LABELS.get(device_type, device_type)
    border = "+" + "-" * BOX_WIDTH + "+"
    return [
        border,
        f"|{label:^{BOX_WIDTH}}|",
        f"|{ip:^{BOX_WIDTH}}|",
        border,
    ]


def new_line(width):
    return [" "] * width


def to_text(line):
    return "".join(line).rstrip()


def trunk_line(width, trunk):
    line = new_line(width)
    line[trunk] = "|"
    return to_text(line)


def draw_network(gateway_ip, devices):
    rows = [devices[i:i + PER_ROW] for i in range(0, len(devices), PER_ROW)]
    slot = BOX_WIDTH + 2 + GAP
    label = f"[ Router {gateway_ip} ]"
    width = max([len(label)] + [len(row) * slot - GAP for row in rows])
    trunk = width // 2

    output = [label.center(width).rstrip()]

    for row in rows:
        row_width = len(row) * slot - GAP
        start = trunk - row_width // 2
        centers = [start + i * slot + (BOX_WIDTH + 2) // 2 for i in range(len(row))]

        output.append(trunk_line(width, trunk))

        bar = new_line(width)
        for x in range(min(centers + [trunk]), max(centers + [trunk]) + 1):
            bar[x] = "-"
        for c in centers:
            bar[c] = "+"
        bar[trunk] = "+"
        output.append(to_text(bar))

        drops = new_line(width)
        for c in centers:
            drops[c] = "|"
        output.append(to_text(drops))

        boxes = [make_box(d["type"], d["ip"]) for d in row]
        for n in range(4):
            line = new_line(width)
            for i, box in enumerate(boxes):
                pos = start + i * slot
                line[pos:pos + BOX_WIDTH + 2] = list(box[n])
            output.append(to_text(line))

    return "\n".join(output) + "\n"