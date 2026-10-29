def build_graph(roads):
    #starts with empty graph
    graph = {}
    #organize roads by start city
    for road in roads:
        start = road["start"]
        end = road["end"]
        distance = road["distance"]

        #creates a list for each start city if needed
        if start not in graph:
            graph[start] = []
        if end not in graph:
            graph[end] = []
        
        graph[start].append((end, distance))
        graph[end].append((start, distance))  # Assuming roads are bidirectional
    
    return graph