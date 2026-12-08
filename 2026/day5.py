import re

from utils import get_data


def parse_btn(btn):
    if btn == "[oct]":
        def operation(val):
            return int(oct(val)[2:])
        is_valid_first_btn = False
    elif btn == "[bksp]":
        def operation(val) :
            return val // 10
        is_valid_first_btn = False
    elif match := re.fullmatch(r"\[(-?\d+)->(-?\d+)\]", btn):
        a = match.group(1)
        b = match.group(2)

        def operation(val):
            return int(str(val).replace(a, b))
        is_valid_first_btn = a == "0"
    elif match := re.fullmatch(r"\[\*(-?\d+)\]", btn):
        a = int(match.group(1))
        def operation(val):
            return val * a
        is_valid_first_btn = False
    elif match := re.fullmatch(r"\[/(-?\d+)\]", btn):
        a = int(match.group(1))
        def operation(val):
            return val // a
        is_valid_first_btn = False
    elif match := re.fullmatch(r"\[(-?\d+)\]", btn):
        a = int(match.group(1))
        def operation(val):
            if val > 0:
                return int(str(val) + str(a))
            return a
        is_valid_first_btn = True
    else:
        raise ValueError(f"Unknown button: {btn!r}")

    return operation, is_valid_first_btn 

def solve():
    data = get_data(5).split(" ")

    btns = []
    valid_first_btn_idx = []
    for i in range(len(data)):
        btn, is_valid_first_btn = parse_btn(data[i])
        btns.append(btn)
        if(is_valid_first_btn):
            valid_first_btn_idx.append(i)

    last_values = {}
    current_values = {0}

    depth = 0
    while len(last_values) < len(current_values):
        next_values = set(current_values)  # Include all previously reachable values
        
        for val in current_values:
            # Only expand first button at depth 0
            if depth == 0:
                btns_to_try = valid_first_btn_idx
            else:
                btns_to_try = range(len(btns))
            
            for btn_idx in btns_to_try:
                new_val = btns[btn_idx](val)
                if new_val <= 9999:
                    next_values.add(new_val)

        last_values = current_values
        current_values = next_values
        if(depth == 2):
            part1 = sum(current_values)
        depth += 1
    
    part2 = sum(current_values)

    return part1, part2