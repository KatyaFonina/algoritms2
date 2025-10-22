from collections import defaultdict, deque
from typing import List, Set, Optional, Dict

class DependencyGraph:
    def __init__(self):
       
        self.graph_deps: Dict[str, List[str]] = defaultdict(list)
        self.components: Set[str] = set()

    def add_component(self, name: str):
        self.components.add(name)

    def add_dependency(self, dependent: str, dependency: str):
        
        self.add_component(dependent)
        self.add_component(dependency)
        self.graph_deps[dependent].append(dependency)

    def _build_reverse_graph(self) -> Dict[str, List[str]]:
        
        rev = defaultdict(list)
        for depender, deps in self.graph_deps.items():
            for d in deps:
                rev[d].append(depender)
        
        for comp in self.components:
            if comp not in rev:
                rev[comp] = []
        return rev

    def is_acyclic(self) -> bool:
        rev_graph = self._build_reverse_graph()
        visited = set()
        rec_stack = set()

        def dfs(node):
            visited.add(node)
            rec_stack.add(node)
            for neighbor in rev_graph[node]:
                if neighbor not in visited:
                    if not dfs(neighbor):
                        return False
                elif neighbor in rec_stack:
                    return False
            rec_stack.remove(node)
            return True

        for node in rev_graph:
            if node not in visited:
                if not dfs(node):
                    return False
        return True

    def get_topological_order(self) -> Optional[List[str]]:
        if not self.is_acyclic():
            return None
        rev_graph = self._build_reverse_graph()
        in_degree = {node: 0 for node in rev_graph}
        for deps in rev_graph.values():
            for d in deps:
                in_degree[d] += 1

       
        queue = deque([node for node, deg in in_degree.items() if deg == 0])
        topo_order = []

        while queue:
            node = queue.popleft()
            topo_order.append(node)
            for neighbor in rev_graph[node]:
                in_degree[neighbor] -= 1
                if in_degree[neighbor] == 0:
                    queue.append(neighbor)

        if len(topo_order) != len(self.components):
            return None  
        return topo_order
        
class DependencyAnalyzer:
    def __init__(self, graph: DependencyGraph):
        self.graph = graph

    def find_dependencies_bfs(self, start: str) -> List[List[str]]:
        if start not in self.graph.components:
            return []
        visited = set()
        levels = []
        queue = deque([start])
        visited.add(start)

        while queue:
            level_size = len(queue)
            current_level = []
            next_nodes = []

            for _ in range(level_size):
                node = queue.popleft()
                for dep in self.graph.graph_deps.get(node, []):
                    if dep not in visited:
                        visited.add(dep)
                        current_level.append(dep)
                        next_nodes.append(dep)

            if current_level:
                levels.append(current_level)
                queue.extend(next_nodes)

        return levels

    def find_dependencies_dfs(self, start: str) -> Set[str]:
        if start not in self.graph.components:
            return set()
        visited = set()

        def dfs(node):
            for dep in self.graph.graph_deps.get(node, []):
                if dep not in visited:
                    visited.add(dep)
                    dfs(dep)

        dfs(start)
        return visited
        
if __name__ == "__main__":
    
    dg = DependencyGraph()
    dg.add_dependency("A", "D")
    dg.add_dependency("B", "E")
    dg.add_dependency("E", "D") 
    dg.add_dependency("A", "B")
    dg.add_dependency("C", "C")
    dg.add_dependency("B", "D")
    

    print("Цикличен?", not dg.is_acyclic()) 
    topo = dg.get_topological_order()
    if topo is None:
        print("Ошибка: обнаружен цикл, сборка невозможна.")
    else:
        print("Порядок сборки:", topo)

    analyzer = DependencyAnalyzer(dg)
    print("BFS от A:", analyzer.find_dependencies_bfs("A"))
    print("DFS от A:", analyzer.find_dependencies_dfs("A"))