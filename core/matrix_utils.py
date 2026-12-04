"""
Noktalar arası mesafe ve süre matrisini oluşturma modülü.
1. Google Maps Distance Matrix API (gerçek sürüş mesafesi - API anahtarı ile)
2. OSRM (OpenStreetMap Routing - ücretsiz gerçek karayolu sürüş mesafesi)
3. Haversine (kuş uçuşu mesafe - çevrimdışı yedek)
"""

from typing import List, Optional, Tuple
import numpy as np
import googlemaps
import requests

from core.haversine import haversine_distance


def build_haversine_matrix(coords: List[Tuple[float, float]]) -> np.ndarray:
    """Koordinat listesi için kuş uçuşu (Haversine) mesafe matrisi (km) oluşturur."""
    n = len(coords)
    matrix = np.zeros((n, n), dtype=float)

    for i in range(n):
        for j in range(n):
            if i != j:
                matrix[i][j] = haversine_distance(coords[i], coords[j])

    return matrix


def build_google_maps_distance_matrix(
    coords: List[Tuple[float, float]],
    api_key: str,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Google Maps Distance Matrix API ile gerçek sürüş mesafesi (km) ve
    tahmini sürüş süresi (dakika) matrislerini oluşturur.

    Not: Distance Matrix API tek istekte en fazla 100 element (origin x destination)
    kabul ettiği için istekler küçük bloklar halinde gönderilir.
    """
    gmaps = googlemaps.Client(key=api_key)
    n = len(coords)
    distance_matrix = np.zeros((n, n), dtype=float)
    duration_matrix = np.zeros((n, n), dtype=float)

    # Her istekte (batch_size * n) <= 100 olacak şekilde blok boyutu belirlenir.
    batch_size = max(1, 100 // n)
    coord_strings = [f"{lat},{lng}" for lat, lng in coords]

    for start_idx in range(0, n, batch_size):
        end_idx = min(start_idx + batch_size, n)
        origins = coord_strings[start_idx:end_idx]

        response = gmaps.distance_matrix(
            origins=origins,
            destinations=coord_strings,
            mode="driving",
            language="tr",
        )

        rows = response.get("rows", [])
        for offset, row in enumerate(rows):
            i = start_idx + offset
            elements = row.get("elements", [])
            for j, element in enumerate(elements):
                if i == j:
                    distance_matrix[i][j] = 0.0
                    duration_matrix[i][j] = 0.0
                elif element.get("status") == "OK":
                    # API mesafeyi metre, süreyi saniye olarak döndürür.
                    distance_matrix[i][j] = element["distance"]["value"] / 1000.0
                    duration_matrix[i][j] = element["duration"]["value"] / 60.0
                else:
                    fallback_km = haversine_distance(coords[i], coords[j])
                    distance_matrix[i][j] = fallback_km
                    duration_matrix[i][j] = (fallback_km / 40.0) * 60.0

    return distance_matrix, duration_matrix


def build_osrm_distance_matrix(
    coords: List[Tuple[float, float]],
    timeout: int = 20,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    OSRM (OpenStreetMap) Table servisi üzerinden gerçek karayolu sürüş
    mesafesi (km) ve sürüş süresi (dakika) matrislerini döndürür.
    """
    # OSRM koordinatları 'boylam,enlem' (lng,lat) sırasıyla bekler.
    coord_str = ";".join(f"{lng},{lat}" for lat, lng in coords)
    url = (
        f"https://router.project-osrm.org/table/v1/driving/{coord_str}"
        "?annotations=distance,duration"
    )

    resp = requests.get(url, timeout=timeout)
    resp.raise_for_status()
    data = resp.json()

    if data.get("code") != "Ok":
        raise RuntimeError(f"OSRM yanıt hatası: {data.get('message', data.get('code'))}")

    n = len(coords)
    raw_distances = data["distances"]
    raw_durations = data["durations"]

    distance_matrix = np.zeros((n, n), dtype=float)
    duration_matrix = np.zeros((n, n), dtype=float)

    for i in range(n):
        for j in range(n):
            if i == j:
                distance_matrix[i][j] = 0.0
                duration_matrix[i][j] = 0.0
            elif raw_distances[i][j] is not None and raw_durations[i][j] is not None:
                distance_matrix[i][j] = raw_distances[i][j] / 1000.0
                duration_matrix[i][j] = raw_durations[i][j] / 60.0
            else:
                fallback_km = haversine_distance(coords[i], coords[j])
                distance_matrix[i][j] = fallback_km
                duration_matrix[i][j] = (fallback_km / 40.0) * 60.0

    return distance_matrix, duration_matrix


def get_distance_matrix(
    coords: List[Tuple[float, float]],
    api_key: Optional[str] = None,
    use_google_maps: bool = True,
    method: Optional[str] = None,
) -> Tuple[np.ndarray, Optional[np.ndarray], str]:
    """
    Seçilen yönteme göre mesafe ve süre matrisini döndürür.

    Args:
        coords: (lat, lng) koordinat listesi.
        api_key: Google Maps API anahtarı.
        use_google_maps: method belirtilmediyse Google Maps kullanım tercihi.
        method: "google_maps", "osrm" veya "haversine".

    Returns:
        (distance_matrix_km, duration_matrix_min, source_label)
    """
    if method is None:
        method = "google_maps" if (use_google_maps and api_key) else "osrm"

    if method == "google_maps":
        if api_key:
            try:
                dist_matrix, dur_matrix = build_google_maps_distance_matrix(coords, api_key)
                return dist_matrix, dur_matrix, "Google Maps API (Driving Distance)"
            except Exception as exc:
                # Google Maps hata verirse OSRM ile gerçek sürüş mesafesi denenir.
                try:
                    dist_matrix, dur_matrix = build_osrm_distance_matrix(coords)
                    return dist_matrix, dur_matrix, f"OSRM Driving Distance (Google API Hatası: {exc})"
                except Exception:
                    dist_matrix = build_haversine_matrix(coords)
                    return dist_matrix, None, f"Haversine (API Hatası: {exc})"
        else:
            method = "osrm"

    if method == "osrm":
        try:
            dist_matrix, dur_matrix = build_osrm_distance_matrix(coords)
            return dist_matrix, dur_matrix, "OSRM (Gerçek Karayolu Sürüş Mesafesi)"
        except Exception:
            dist_matrix = build_haversine_matrix(coords)
            return dist_matrix, None, "Haversine (OSRM erişilemedi)"

    dist_matrix = build_haversine_matrix(coords)
    return dist_matrix, None, "Haversine (Kuş Uçuşu)"
