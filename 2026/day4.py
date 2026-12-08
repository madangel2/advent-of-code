from utils import get_data

def shortest_repeat_length(barcode):
    if not barcode:
        return 0

    if len(set(barcode) - {"?"}) <= 1:
            return 1

    # Mark the positions occupied by each known character.
    masks = {}
    for i, char in enumerate(barcode):
        if char != "?":
            masks[char] = masks.get(char, 0) | (1 << i)

    known = 0
    for mask in masks.values():
        known |= mask

    # Bit d marks a distance d between two different characters.
    conflicts = 0
    for i, char in enumerate(barcode):
        if char != "?":
            conflicts |= (known ^ masks[char]) >> i

    # A length works if none of its multiples is a conflict distance.
    for length in range(1, len(barcode) + 1):
        if all(
            not ((conflicts >> distance) & 1)
            for distance in range(length, len(barcode), length)
        ):
            return length

def solve():
    data = get_data(4)
    barcodes = data.splitlines()
    big_barcode = "".join(barcodes)

    part1 = sum(shortest_repeat_length(barcode) for barcode in barcodes)
    part2 = shortest_repeat_length(big_barcode)

    return part1, part2