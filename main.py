# Оскільки Python має тільки словники, які ти сам маєш дебагерити, то для цього використаємо
# вбудований defaultdict з collections.
from collections import defaultdict
from itertools import combinations
import random, time, statistics

class Graph:
    def __init__(self, vertices: int, edges: list, representationAsList=True):
        # Для конструктора графів потрібно, очевидно, створити змінні для кількості вершини та ребер. Також, тут же, переберемо ребра.
        # [(1, 2), (3,5), ...] 
        if vertices <= 0:
            raise ValueError("Кількість вершин має бути більша за 1!")
        self.V = vertices 
        self.graph_list = defaultdict(list)
        self.graph_matrix = [[0] * vertices for _ in range(vertices)]
        if edges:
            self.add_edges(edges)   
        self.representationState = representationAsList
    
    def add_edges(self, edges: list) -> list | None:
        is_cycle = False
        # Функція, щоб додавати нові ребра для матриць та списків
        for u,v in edges:
            if u < 1 or u > self.V or v < 1 or v > self.V:
                raise ValueError("Неможливо вставити таке ребро у граф!")
            
            if (v, u) in edges:
                if is_cycle:
                    continue
                is_cycle = True
            else:
                is_cycle = False
            #для списка
            self.graph_list[u].append(v)

            #для матрички
            self.graph_matrix[u-1][v-1] = 1

    def show_explicit_form(self) -> str:
        # Виведення графа в явній формі
        verts = [str(vert) for vert in range(1, self.V+1)]
        V = ','.join(verts)
        E = ','.join(f'<{u},{v}>' for u in self.graph_list for v in self.graph_list[u])
        return "G={{"+V+"}, {" + E + "}}"

    def to_matrix(self) -> list:
        return "\n".join([str(row) for row in self.graph_matrix])
    
    def to_list(self) -> dict:
        return dict(self.graph_list)
    
    def switch_presentation_mode(self) -> list | dict:
        self.representationState = not self.representationState
        return self.to_matrix() if not self.representationState else self.to_list()
    
    def dfs(self, vertex, visited, result):
        visited.add(vertex)
        
        # тут ми відвідуємо сусідів, і якщо їх ми ще не дивилися, то пора
        if self.representationState:
            for neighbor in self.graph_list[vertex]:
                if neighbor not in visited:
                    self.dfs(neighbor, visited, result)
            result.append(vertex)
        else:
            for neighbor in range(1, self.V + 1):
                if self.graph_matrix[vertex-1][neighbor-1] == 1 and neighbor not in visited:
                    self.dfs(neighbor, visited, result)
            result.append(vertex)
            
    def topological_sort_list(self) -> list:
        # топологічне сортування для списків суміжності
        visited = set()
        result = []
        
        # LIFO DFS
        for vertex in range(1, self.V + 1):
            if vertex not in visited:
                self.dfs(vertex, visited, result)
        
        # і оскільки це був LIFO, то видаємо результат навпаки.
        return result[::-1]
    
    def topological_sort_matrix(self) -> list:
        visited = set()
        result = []

        for vertex in range(1, self.V + 1):
            if vertex not in visited:
                self.dfs(vertex, visited, result)

        return result[::-1]

    @staticmethod
    def generate_random_graph(verts:int, density:float) -> "Graph":
        if verts <= 0:
            raise ValueError("Кількість вершин має бути натуральним числом!")
        if not 0.0 <= density <= 1.0:
            raise ValueError("Щільність має бути в межах від 0 до 1 включно!")
        
        graph = Graph(verts, edges=None)

        #модель Ердеша — Реньї
        p = density
        edges = []

        verticies = range(1, verts+1)
        for i, j in combinations(verticies, 2):
            if random.random() < p:
                edges.append((i, j))

        if edges:
            graph.add_edges(edges)

        return graph

class Experimentator:
    def __init__(self):
        def nested():
            return defaultdict(list)
        self.results = {
            'list': defaultdict(nested),
            'matrix': defaultdict(nested)
        }

    def run_single_experiment(self, verts: int, density: float, representation: bool, runs: int = 20) -> dict:
        # функція для прогону експеримента 
        times = []

        graphs = [Graph.generate_random_graph(verts, density) for _ in range(runs)]

        for graph in graphs:
            if representation:
                start_time = time.perf_counter()
                graph.topological_sort_list()
                end_time = time.perf_counter()
            else:
                start_time = time.perf_counter()
                graph.topological_sort_matrix()
                end_time = time.perf_counter()
            times.append(end_time-start_time)

        # вивалюємо статистику, hell yeah
        return {
            'mean': statistics.mean(times),
            'min': min(times),
            'max': max(times)
        }
    
    # гіпер-мега-над-супер-дупер потрібний в житті клас для прогону ПАЧОК експериментів!
    def run_series(self, vert_sizes: list, densities: list, runs: int = 20):
        # дістаємо кількість експериментів (кількість вершин проганяється через всі щільності, ще й для списків і матриць.)
        total_experiments = len(vert_sizes) * len(densities) * 2
        current = 0

        print("З вами Галілео, рубрика ееееееееекспериментииииии!")
        print(f"Кількість прогонів: {total_experiments}\n\n")

        # виконуємо цей самий експеримент.
        for verts in vert_sizes:
            for denses in densities:
                # для списків
                current += 1
                print(f"[{current}/{total_experiments}] Вершини: {verts} з щільністю {denses:.2f} як список")
                result = self.run_single_experiment(verts, denses, True, runs)
                self.results['list'][verts][denses] = result

                # для матриць
                current += 1
                print(f"[{current}/{total_experiments}] Вершини: {verts} з щільністю {denses:.2f} як матриця")
                result = self.run_single_experiment(verts, denses, False, runs)
                self.results['matrix'][verts][denses] = result

        print("\n\n")
        print("Ееееееееекспериментииииии закінчено!")

    def display_results(self):
        # ну і виводимо результати.
        first_vertex = next(iter(self.results['list']))
        densities = sorted(self.results['list'][first_vertex].keys())

        vertices_list = sorted(self.results['list'].keys())
        
        print("Результати Галілео: (час у мілісекундах)\n")
        
        print("\nСПИСОК СУМІЖНОСТІ:\n")
        for v in vertices_list:
            print(f"Вершин: {v:3d} | ", end="")
            for d in densities:
                time_ms = self.results['list'][v][d]['mean'] * 1000
                print(f"𝛿={d:.1f}: {time_ms:7.4f}  ", end="")
            print()
        
        print("\nМАТРИЦЯ СУМІЖНОСТІ:\n")
        for v in vertices_list:
            print(f"Вершин: {v:3d} | ", end="")
            for d in densities:
                time_ms = self.results['matrix'][v][d]['mean'] * 1000
                print(f"𝛿={d:.1f}: {time_ms:7.4f}  ", end="")
            print()

# значення для експерименту, ну і він сам.
VERTEX_SIZES = [20, 40, 60, 80, 100, 120, 140, 160, 180, 200]
DENSITIES = [0.1, 0.2, 0.3, 0.4, 0.5] 
NUM_RUNS = 20 
exp = Experimentator()
exp.run_series(VERTEX_SIZES, DENSITIES, NUM_RUNS)
exp.display_results()
