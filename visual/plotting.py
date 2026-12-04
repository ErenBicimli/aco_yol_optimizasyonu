"""
En kısa rotanın harita üzerinde çizimi (Folium + Matplotlib) ve
iterasyonlara göre en kısa mesafe (yakınsama) grafiği modülü.
"""

import os
from typing import Dict, List, Optional
import folium
import matplotlib.pyplot as plt

from config import DEFAULT_MAP_ZOOM, KONYA_CENTER


def create_route_map(
    locations: List[Dict[str, object]],
    best_tour: List[int],
) -> folium.Map:
    """
    Bulunan en kısa rotayı Konya haritası üzerinde etkileşimli Folium
    haritası olarak çizer.
    """
    route_map = folium.Map(location=KONYA_CENTER, zoom_start=DEFAULT_MAP_ZOOM)

    # Rota çizgisinin koordinatlarını sırala
    route_coords = [
        (float(locations[idx]["lat"]), float(locations[idx]["lng"]))
        for idx in best_tour
    ]

    folium.PolyLine(
        locations=route_coords,
        color="#d9534f",
        weight=4,
        opacity=0.85,
        tooltip="En Kısa Yemek Dağıtım Rotası",
    ).add_to(route_map)

    # Ziyaret sırasına göre işaretçileri (marker) yerleştir
    for step, idx in enumerate(best_tour[:-1]):
        loc = locations[idx]
        lat, lng = float(loc["lat"]), float(loc["lng"])
        is_depot = idx == best_tour[0]

        popup_text = (
            f"<b>{step}. Durak:</b> {loc['name']}<br>"
            f"<b>Adres:</b> {loc['address']}<br>"
            f"<b>Koordinat:</b> ({lat:.4f}, {lng:.4f})"
        )

        folium.Marker(
            location=(lat, lng),
            popup=folium.Popup(popup_text, max_width=280),
            tooltip=f"{step}. {loc['name']}",
            icon=folium.Icon(
                color="red" if is_depot else "blue",
                icon="home" if is_depot else "cutlery",
                prefix="fa",
            ),
        ).add_to(route_map)

    return route_map


def plot_route_figure(
    locations: List[Dict[str, object]],
    best_tour: List[int],
    best_distance: float,
    save_path: Optional[str] = "figure/rota.png",
) -> plt.Figure:
    """
    En kısa rotayı koordinat düzleminde Matplotlib grafiği olarak çizer
    ve isteğe bağlı olarak PNG olarak kaydeder.
    """
    fig, ax = plt.subplots(figsize=(10, 7))

    lats = [float(locations[idx]["lat"]) for idx in best_tour]
    lngs = [float(locations[idx]["lng"]) for idx in best_tour]

    ax.plot(lngs, lats, "-o", color="#1f77b4", linewidth=2, markersize=6, label="En Kısa Rota")
    ax.scatter(lngs[0], lats[0], color="red", s=130, zorder=5, label="Dağıtım Merkezi (Başlangıç)")

    for step, idx in enumerate(best_tour[:-1]):
        x = float(locations[idx]["lng"])
        y = float(locations[idx]["lat"])
        ax.annotate(
            f"{step}",
            (x, y),
            textcoords="offset points",
            xytext=(5, 5),
            fontsize=8,
            fontweight="bold",
        )

    ax.set_title(f"Konya Yemek Dağıtım Rotası (Toplam Mesafe: {best_distance:.2f} km)")
    ax.set_xlabel("Boylam (Longitude)")
    ax.set_ylabel("Enlem (Latitude)")
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.legend()
    plt.tight_layout()

    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        fig.savefig(save_path, dpi=150)

    return fig


def plot_convergence(
    history: List[float],
    save_path: Optional[str] = "figure/convergence.png",
) -> plt.Figure:
    """
    İterasyonlara göre bulunan en kısa mesafenin değişimini (yakınsama) çizer.
    """
    fig, ax = plt.subplots(figsize=(9, 4.5))
    iterations = list(range(1, len(history) + 1))

    ax.plot(iterations, history, color="#2e7d32", linewidth=2)
    ax.set_title("İterasyonlara Göre En Kısa Mesafe Değişimi (ACO Yakınsama)")
    ax.set_xlabel("İterasyon")
    ax.set_ylabel("En Kısa Mesafe (km)")
    ax.grid(True, linestyle="--", alpha=0.5)
    plt.tight_layout()

    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        fig.savefig(save_path, dpi=150)

    return fig
