"""Fastest shortest-path solver for grid mazes.

Reads every maze from the single file in /input and writes one answer
per maze (fewest moves from S to E, or -1) to the matching file in
/output.

Method: bidirectional breadth-first search, one whole level at a
time, always expanding the smaller frontier.  The maze bytes become a
bytearray where walls and row breaks are 3, cells reached from S are
1, cells reached from E are 2 and everything else is 0, so testing a
neighbour is a single bytearray lookup.  A wall row padded above and
below the grid (the newline at each row end acts as the side walls)
means the four neighbours of a cell are always p-1, p+1, p-stride and
p+stride with no bounds checks and no wrap-around.

Correctness of stopping at the first meeting: after expanding levels
to depths da (from S) and db (from E) with no meeting, every S-E path
is longer than da+db (a path of length <= da+db would hold a cell in
both visited balls, and the second ball to reach it would have seen
the first).  A meeting found while expanding to da+1 therefore has
length da+1+db, and every other path is longer than da+1+db, so the
first meeting in that level is already a shortest path.  Choosing
the smaller frontier each level keeps the explored area small in
corridors and open grids alike, and a frontier that dies out proves
there is no path.
"""

from os import listdir

# Translation table: '#' and '\n' become 3 (wall), all else 0 (open).
_t = bytearray(256)
_t[10] = 3
_t[35] = 3
_TABLE = bytes(_t)


def solve(chunk):
    """Shortest S-to-E distance in one maze given as raw bytes."""
    nl = chunk.find(b"\n")
    cols = len(chunk) if nl < 0 else nl
    stride = cols + 1
    start = chunk.find(b"S")
    goal = chunk.find(b"E")

    # Adjacent S and E: offsets differ by 1 within a row (a row break
    # sits between the end of one row and the start of the next, so
    # those offsets differ by 2) or by exactly one stride vertically.
    if abs(start - goal) == 1 or abs(start - goal) == stride:
        return 1

    if chunk.count(b"#") == 0:
        # No walls: the answer is the Manhattan distance.  Positions
        # are offsets into the chunk, so divide by the stride.
        sr, sc = divmod(start, stride)
        gr, gc = divmod(goal, stride)
        return abs(sr - gr) + abs(sc - gc)

    pad = b"#" * stride
    vis = bytearray(pad + chunk + b"\n" + pad).translate(_TABLE)
    start += stride
    goal += stride
    vis[start] = 1
    vis[goal] = 2

    front_a = [start]
    front_b = [goal]
    depth_a = 0
    depth_b = 0

    while front_a and front_b:
        if len(front_a) <= len(front_b):
            front, code, other = front_a, 1, 2
            depth_a += 1
            total = depth_a + depth_b
            expand_a = True
        else:
            front, code, other = front_b, 2, 1
            depth_b += 1
            total = depth_a + depth_b
            expand_a = False

        new = []
        append = new.append
        for p in front:
            n = p - 1
            v = vis[n]
            if v == 0:
                vis[n] = code
                append(n)
            elif v == other:
                return total
            n = p + 1
            v = vis[n]
            if v == 0:
                vis[n] = code
                append(n)
            elif v == other:
                return total
            n = p - stride
            v = vis[n]
            if v == 0:
                vis[n] = code
                append(n)
            elif v == other:
                return total
            n = p + stride
            v = vis[n]
            if v == 0:
                vis[n] = code
                append(n)
            elif v == other:
                return total

        if expand_a:
            front_a = new
        else:
            front_b = new

    return -1


def main():
    name = listdir("/input")[0]
    with open("/input/" + name, "rb") as f:
        data = f.read().strip()
    answers = [str(solve(chunk)) for chunk in data.split(b"\n\n")]
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open("/output/" + out_name, "w") as f:
        f.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
