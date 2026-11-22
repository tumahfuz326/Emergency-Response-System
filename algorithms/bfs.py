
from collections import deque


def bfs(G, start_node, max_depth=2):

    visited = set()
    queue = deque()

    visited.add(start_node)
    queue.append((start_node, 0))

    nearby_nodes = []

    while queue:

        current_node, depth = queue.popleft()

        nearby_nodes.append(current_node)

        if depth == max_depth:
            continue

        for neighbor in G.successors(current_node):

            if neighbor not in visited:

                visited.add(neighbor)
                queue.append((neighbor, depth + 1))

    return nearby_nodes
