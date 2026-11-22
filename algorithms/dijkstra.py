
import heapq


def dijkstra(G, source):

    # Create adjacency list
    adj = {node: [] for node in G.nodes}

    for u, v, data in G.edges(data=True):
        distance = float(data.get("length", 1))
        adj[u].append((v, distance))

    # Initialize distances
    distances = {source: float("inf") for source in G.nodes}
    previous = {}

    distances[source] = 0

    # Priority queue
    pq = [(0, source)]

    while pq:

        current_distance, current_node = heapq.heappop(pq)

        # Ignore outdated entries
        if current_distance > distances[current_node]:
            continue

        # Check neighboring nodes
        for neighbor, weight in adj[current_node]:

            new_distance = current_distance + weight

            if new_distance < distances[neighbor]:

                distances[neighbor] = new_distance
                previous[neighbor] = current_node

                heapq.heappush(
                    pq,
                    (new_distance, neighbor)
                )

    return distances, previous


def reconstruct_path(previous, source, target):

    path = []
    current = target

    while current != source:

        path.append(current)

        if current not in previous:
            return []

        current = previous[current]

    path.append(source)

    path.reverse()

    return path
