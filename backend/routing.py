import heapq

# --- 1. THE MULTI-FLOOR GPS GRID ---
# Notice the 'Stairs' act as a bridge between the Ground and 1st floors!
campus_nodes = {
    # GROUND FLOOR
    'Entrance':  {'x': 100, 'y': 800, 'neighbors': {'Main_Hall': 2}},
    'Main_Hall': {'x': 300, 'y': 800, 'neighbors': {'Entrance': 2, 'Stairs_GF': 2}},
    'Stairs_GF': {'x': 300, 'y': 600, 'neighbors': {'Main_Hall': 2, 'Stairs_1F': 5}}, # 5 cost to walk up stairs
    
    # 1ST FLOOR
    'Stairs_1F': {'x': 300, 'y': 600, 'neighbors': {'Stairs_GF': 5, 'Lab_101': 2, 'Library': 15}}, # 15 = Long Detour Hallway
    'Lab_101':   {'x': 100, 'y': 600, 'neighbors': {'Stairs_1F': 2, 'Canteen': 2}},
    'Canteen':   {'x': 100, 'y': 400, 'neighbors': {'Lab_101': 2, 'Library': 2}},
    'Library':   {'x': 300, 'y': 400, 'neighbors': {'Canteen': 2, 'Stairs_1F': 15}}
}

# --- 2. THE CROWD AVOIDANCE LOGIC ---
def get_dynamic_map(crowded_locations):
    dynamic_map = {}
    for node, data in campus_nodes.items():
        dynamic_map[node] = {}
        for neighbor, distance in data['neighbors'].items():
            # If a room is crowded, multiply the distance by 10!
            multiplier = 10 if neighbor in crowded_locations else 1
            dynamic_map[node][neighbor] = distance * multiplier
    return dynamic_map

# --- 3. THE PATHFINDER ---
def find_shortest_path(graph, start, end):
    if start not in graph or end not in graph:
        return 0, [] # Failsafe if room isn't found
        
    queue = [(0, start, [])]
    seen = set()
    while queue:
        (cost, node, path) = heapq.heappop(queue)
        if node not in seen:
            seen.add(node)
            path = path + [node]
            if node == end:
                return cost, path
            for next_node, distance in graph.get(node, {}).items():
                heapq.heappush(queue, (cost + distance, next_node, path))
    return None, []

# --- 4. THE FRONTEND TRANSLATOR ---
def get_route_coordinates(path):
    return [{"id": node, "x": campus_nodes[node]['x'], "y": campus_nodes[node]['y']} for node in path]