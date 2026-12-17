"""Exact longest paths with independently checkable optimality bounds.

The vertices are numbered in topological order. We allow zero-edge paths.
No third-party dependencies.
"""


def _index(size, edges):
    if type(size) is not int or size <= 0:
        raise ValueError("expected a positive vertex count")
    rows = [{} for _ in range(size)]
    for edge in edges:
        if type(edge) not in (list, tuple) or len(edge) != 3:
            raise ValueError("expected an edge triple")
        start, end, cost = edge
        if not all(type(x) is int for x in edge) or not 0 <= start < end < size:
            raise ValueError("expected integer edges in increasing topological order")
        if end not in rows[start] or cost > rows[start][end]:
            rows[start][end] = cost
    return rows


def solve(size, edges):
    """Return (one optimal path, per-vertex upper bounds) as tuples.

    Among optimal paths, choose the lexicographically first one.
    """
    rows = _index(size, edges)
    value = [0] * size
    successor = [None] * size
    for start in reversed(range(size)):
        for end, cost in rows[start].items():
            score = cost + value[end]
            if score > value[start] or (
                score == value[start] and score > 0 and end < successor[start]
            ):
                value[start] = score
                successor[start] = end

    at = value.index(max(value))
    path = []
    while at is not None:
        path.append(at)
        at = successor[at]
    return tuple(path), tuple(value)


def verify(size, edges, certificate):
    """Check a path and upper bounds without solving another longest path.

    Any optimal path and any valid tight upper certificate are accepted.
    Invalid graph inputs raise ValueError. Bad certificates return False.
    """
    rows = _index(size, edges)
    if type(certificate) not in (tuple, list) or len(certificate) != 2:
        return False
    path, bounds = certificate
    if any(type(x) not in (tuple, list) for x in certificate):
        return False
    if not path or len(bounds) != size:
        return False
    if any(type(i) is not int or not 0 <= i < size for i in path):
        return False
    if any(type(v) is not int or v < 0 for v in bounds):
        return False
    for i, row in enumerate(rows):
        if any(bounds[i] < w + bounds[j] for j, w in row.items()):
            return False
    total = 0
    for i, j in zip(path, path[1:]):
        if j not in rows[i]:
            return False
        total += rows[i][j]
    return total == max(bounds)
