INFINITY = float('inf')

_saved_tables = {}

def build_tables(graph):
    # find the distance between every pair oc cities once
    cities = sorted(graph)
    index = {city: number for number, city in enumerate(cities)}
    size = len(cities)

    #initialize distance and next stop tables
    distance = [[INFINITY] * size for _ in range(size)]
    next_stop = [[None] * size for _ in range(size)]

    for i in range(size):
        distance[i][i] = 0
        next_stop[i][i] = cities[i]

    for city, roads in graph.items():
        i = index[city]
        for neighbor, miles in roads:
            j = index[neighbor]
            if miles < distance[i][j]:
                distance[i][j] = miles
                next_stop[i][j] = neighbor

    # try every k as middle stop between i and j
    for k in range(size):
        row_k = distance[k]
        for i in range(size):
            i_to_k = distance[i][k]
            if i_to_k == INFINITY:
                continue
            row_i = distance[i]
            for j in range(size):
                through_k = i_to_k + row_k[j]
                if through_k < row_i[j]:
                    row_i[j] = through_k
                    next_stop[i][j] = next_stop[i][k]

    return cities, index, distance, next_stop

def shortest_path(graph, start, destination):
    #same as dijkstra but answers by looking at tables
    if id(graph) not in _saved_tables:
        _saved_tables[id(graph)] = build_tables(graph)
    cities, index, distance, next_stop = _saved_tables[id(graph)]

    if start not in index or destination not in index:
        return None, INFINITY
    i, j = index[start], index[destination]

    if distance[i][j] == INFINITY:
        return None, INFINITY

    path = [start]
    current = start
    while current != destination:
        current_index = index[current]

        next_city = next_stop[index[current]][j]

        if next_city is None:
            return None, INFINITY
        
        path.append(next_city)
        current = next_city
    return path, distance[i][j]

    
