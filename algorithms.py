
import heapq


# AI-assisted (ChatGPT), checked against the assessment examples.
def binary_search(sorted_items, target):
    """Find the target index in a sorted list or return -1."""
    low = 0
    high = len(sorted_items) - 1

    while low <= high:
        mid = (low + high) // 2

        if sorted_items[mid] == target:
            return mid
        elif sorted_items[mid] < target:
            low = mid + 1
        else:
            high = mid - 1

    return -1


# AI-assisted (ChatGPT), checked for stability and input preservation.
def merge_sort(items, key=None):
    """Return a new stable sorted list without changing the input."""
    if key is None:
        key = lambda x: x

    if len(items) <= 1:
        return items[:]

    mid = len(items) // 2
    left = merge_sort(items[:mid], key)
    right = merge_sort(items[mid:], key)

    result = []
    i = 0
    j = 0

    while i < len(left) and j < len(right):
        if key(left[i]) <= key(right[j]):
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1

    result.extend(left[i:])
    result.extend(right[j:])

    return result


# AI-assisted (ChatGPT), checked with repeated parcel IDs.
def find_duplicates(ids):
    """Return duplicate IDs once each in alphabetical order."""
    seen = set()
    duplicates = set()

    for parcel_id in ids:
        if parcel_id in seen:
            duplicates.add(parcel_id)
        else:
            seen.add(parcel_id)

    return sorted(duplicates)


# AI-assisted (ChatGPT), checked with equal weights and boundary k values.
def top_k_heaviest(parcels, k):
    """Return the k heaviest parcel IDs, with ties resolved by ID."""
    if k <= 0:
        return []

    ordered = sorted(parcels, key=lambda p: (-p[1], p[0]))

    return [parcel_id for parcel_id, weight in ordered[:k]]


# AI-assisted (ChatGPT), checked using the supplied roads.csv.
def build_graph(rows):
    """Build an undirected weighted graph from road records."""
    graph = {}

    for town_a, town_b, km in rows:
        graph.setdefault(town_a, {})
        graph.setdefault(town_b, {})

        graph[town_a][town_b] = km
        graph[town_b][town_a] = km

    return graph


# AI-assisted (ChatGPT), checked against the expected routes in the PDF.
def shortest_route(graph, start, end):
    """Find the shortest route using Dijkstra's algorithm."""
    if start not in graph:
        raise ValueError(f"Unknown town: {start}")

    if end not in graph:
        raise ValueError(f"Unknown town: {end}")

    if start == end:
        return 0, [start]

    distances = {start: 0}
    previous = {}
    priority_queue = [(0, start)]

    while priority_queue:
        distance, town = heapq.heappop(priority_queue)

        if distance > distances[town]:
            continue

        if town == end:
            break

        for neighbour, km in graph[town].items():
            new_distance = distance + km

            if new_distance < distances.get(neighbour, float("inf")):
                distances[neighbour] = new_distance
                previous[neighbour] = town

                heapq.heappush(
                    priority_queue,
                    (new_distance, neighbour)
                )

    if end not in distances:
        return None, []

    path = []
    current = end

    while current != start:
        path.append(current)
        current = previous[current]

    path.append(start)
    path.reverse()

    return distances[end], path
