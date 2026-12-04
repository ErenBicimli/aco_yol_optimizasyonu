"""
Karınca Kolonisi Algoritması (Ant Colony Optimization - ACO)
Gezgin Satıcı Problemi (TSP) çözümü için geliştirilmiştir.
"""

from typing import List, Optional, Tuple
import numpy as np


class AntColonyOptimizer:
    """
    Verilen mesafe matrisi üzerinde başlangıç noktasından çıkıp
    tüm noktaları ziyaret ederek tekrar başlangıca dönen en kısa rotayı bulur.
    """

    def __init__(
        self,
        distance_matrix: np.ndarray,
        num_ants: int = 25,
        num_iterations: int = 100,
        alpha: float = 1.0,
        beta: float = 3.0,
        evaporation_rate: float = 0.5,
        q: float = 100.0,
        start_node: int = 0,
        seed: Optional[int] = None,
    ) -> None:
        self.distance_matrix = np.array(distance_matrix, dtype=float)
        self.num_nodes = len(self.distance_matrix)
        self.num_ants = num_ants
        self.num_iterations = num_iterations
        self.alpha = alpha
        self.beta = beta
        self.evaporation_rate = evaporation_rate
        self.q = q
        self.start_node = start_node
        self.rng = np.random.default_rng(seed)

        # Başlangıçta tüm kenarlara eşit miktarda feromon atanır.
        self.pheromone = np.ones((self.num_nodes, self.num_nodes), dtype=float)

        # Sezgisel bilgi (görünürlük): 1 / mesafe (sıfıra bölme önlenir).
        with np.errstate(divide="ignore"):
            self.heuristic = np.where(
                self.distance_matrix > 0,
                1.0 / self.distance_matrix,
                0.0,
            )

    def _calculate_tour_length(self, tour: List[int]) -> float:
        """Verilen kapalı turun toplam mesafesini hesaplar."""
        total = 0.0
        for i in range(len(tour) - 1):
            total += self.distance_matrix[tour[i]][tour[i + 1]]
        return total

    def _select_next_node(self, current: int, unvisited: List[int]) -> int:
        """
        Feromon ve sezgisel bilgiye göre rulet tekerleği (olasılıksal)
        yöntemiyle bir sonraki ziyaret edilecek noktayı seçer.
        """
        pheromone_values = self.pheromone[current, unvisited] ** self.alpha
        heuristic_values = self.heuristic[current, unvisited] ** self.beta
        weights = pheromone_values * heuristic_values

        total_weight = weights.sum()
        if total_weight <= 0 or np.isnan(total_weight):
            # Ağırlık sıfır çıkarsa rastgele seçim yapılır.
            return int(self.rng.choice(unvisited))

        probabilities = weights / total_weight
        return int(self.rng.choice(unvisited, p=probabilities))

    def _construct_tour(self) -> List[int]:
        """Tek bir karınca için başlangıçtan başlayıp başlangıca dönen tur üretir."""
        tour = [self.start_node]
        unvisited = [node for node in range(self.num_nodes) if node != self.start_node]

        current = self.start_node
        while unvisited:
            next_node = self._select_next_node(current, unvisited)
            tour.append(next_node)
            unvisited.remove(next_node)
            current = next_node

        # Turu tamamlamak için başlangıç noktasına (dağıtım merkezine) dönülür.
        tour.append(self.start_node)
        return tour

    def _update_pheromones(self, all_tours: List[Tuple[List[int], float]]) -> None:
        """Mevcut feromonları buharlaştırır ve karıncaların bıraktığı yeni feromonları ekler."""
        # Buharlaşma adımı
        self.pheromone *= (1.0 - self.evaporation_rate)

        # Her karınca, kendi tur uzunluğuyla ters orantılı feromon bırakır.
        for tour, length in all_tours:
            if length <= 0:
                continue
            deposit = self.q / length
            for i in range(len(tour) - 1):
                u, v = tour[i], tour[i + 1]
                self.pheromone[u][v] += deposit
                self.pheromone[v][u] += deposit

    def run(self) -> Tuple[List[int], float, List[float]]:
        """
        ACO algoritmasını çalıştırır.

        Returns:
            best_tour: En kısa rotadaki düğüm indeksleri listesi.
            best_distance: En kısa rotanın toplam mesafesi (km).
            history: Her iterasyon sonundaki en iyi mesafe değerleri listesi.
        """
        best_tour: List[int] = []
        best_distance = float("inf")
        history: List[float] = []

        for _ in range(self.num_iterations):
            iteration_tours: List[Tuple[List[int], float]] = []

            for _ in range(self.num_ants):
                tour = self._construct_tour()
                length = self._calculate_tour_length(tour)
                iteration_tours.append((tour, length))

                if length < best_distance:
                    best_distance = length
                    best_tour = tour

            self._update_pheromones(iteration_tours)
            history.append(best_distance)

        return best_tour, best_distance, history
