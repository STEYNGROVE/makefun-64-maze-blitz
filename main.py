from os import environ, listdir


PASSABLE = bytes(0 if value == 35 else 1 for value in range(256))


def queue_distance(grid, width, start, end):
    seen = bytearray(grid)
    seen[start] = 0
    front = [start]
    distance = 0
    while front:
        distance += 1
        following = []
        for cell in front:
            for neighbor in (cell - 1, cell + 1, cell - width, cell + width):
                if seen[neighbor]:
                    if neighbor == end:
                        return distance
                    seen[neighbor] = 0
                    following.append(neighbor)
        front = following
    return -1


def maze_distance(rows, columns):
    # One wall column separates rows, and wall rows bound vertical shifts.
    width = columns + 1
    border = b"#" * width
    raw = border + b"#".join(rows) + b"#" + border
    start, end = raw.index(b"S"), raw.index(b"E")
    grid = raw.translate(PASSABLE)
    unseen = int.from_bytes(grid, "little")
    front = 1 << (8 * start)
    target = 1 << (8 * end)
    unseen ^= front
    stride = 8 * width
    distance = 0
    while front:
        distance += 1
        front = ((front << 8) | (front >> 8) |
                 (front << stride) | (front >> stride)) & unseen
        if front & target:
            return distance
        unseen ^= front
        if distance == 128 and front and front.bit_count() < 12:
            return queue_distance(grid, width, start, end)
    return -1


def solve(data):
    lines = iter(data.splitlines())
    answers = []
    for _ in range(int(next(lines))):
        row_count, column_count = map(int, next(lines).split())
        rows = [next(lines) for _ in range(row_count)]
        answers.append(str(maze_distance(rows, column_count)))
    return ("\n".join(answers) + "\n").encode()


def main():
    incoming = environ.get("MAKEFUN_INPUT_DIR", "/input")
    outgoing = environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    filename, = listdir(incoming)
    with open(f"{incoming}/{filename}", "rb") as source:
        result = solve(source.read())
    with open(f"{outgoing}/{filename[:-3]}.out", "wb") as target:
        target.write(result)


if __name__ == "__main__":
    main()
