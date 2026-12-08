from utils import get_data
from utils.mapUtilsComplex import parse_map

def isSquare(map, square_pos):
    if(len(square_pos) != 4):
        return False

    for i in range(len(square_pos)):
        if not map.is_in_map(square_pos[i]) or map.get_item(square_pos[i]) != '#':
            return False
        
    return True

def getAllSquareAxisAligned(map):
    all_possible_square_pos = map.find_all_items('#')
    
    max_square_size = min(map.width, map.height)
    squares = []

    for cur_pos in all_possible_square_pos:
        for i in range(1, max_square_size):
            square = [cur_pos, cur_pos + i, cur_pos + i * 1j, cur_pos + i + i * 1j]
            if isSquare(map, square):
                squares.append(tuple(square))

    return set(squares)

def getAllSquare(map):
    tree_pos_set = set(map.find_all_items('#'))
    squares = set()

    # For each pair of positions, treat them as adjacent corners of a potential square
    for i, corner_a in enumerate(tree_pos_set):
        for j, corner_b in enumerate(list(tree_pos_set)[i+1:], start=i+1):
            # Vector from A to B (one side of the square)
            side = corner_b - corner_a
            
            # Rotate 90 degrees using complex multiplication: multiply by 1j
            rotated_side = side * 1j
            
            # Calculate the other two corners
            corner_c = corner_b + rotated_side
            corner_d = corner_a + rotated_side
            
            # Quick fail: check if corners exist in the map before calling isSquare
            if corner_c not in tree_pos_set or corner_d not in tree_pos_set:
                continue
            
            # Create the square with all 4 corners
            square = [corner_a, corner_b, corner_c, corner_d]
            
            # Validate the square (should always pass now due to pre-check)
            if isSquare(map, square):
                # Normalize to avoid duplicates: sort corners to get canonical form
                normalized = tuple(sorted(square, key=lambda p: (p.real, p.imag)))
                squares.add(normalized)

    return squares
    

def solve():
    data = get_data(3)
    map = parse_map(data)

    part1 = len(getAllSquareAxisAligned(map))
    part2 = len(getAllSquare(map))

    return part1, part2