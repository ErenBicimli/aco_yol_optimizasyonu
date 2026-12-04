"""
Streamlit Ana Uygulama Dosyası
Öğrenci: Eren Biçimli | Okul No: 2412721031
Senaryo 1: Konya ilinde sıcak yemek dağıtımı yapan firmanın
20 farklı öğrenci yurduna en kısa rotasının ACO ile belirlenmesi.
"""

import os
import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from streamlit_folium import st_folium

from config import (
    DEFAULT_ALPHA,
    DEFAULT_BETA,
    DEFAULT_EVAPORATION_RATE,
    DEFAULT_NUM_ANTS,
    DEFAULT_NUM_ITERATIONS,
    DEFAULT_Q,
)
from core.ant_algorithm import AntColonyOptimizer
from core.matrix_utils import get_distance_matrix
from data.coordinates import get_coordinates_list, get_locations
from visual.plotting import create_route_map, plot_convergence, plot_route_figure

# .env dosyasındaki ortam değişkenlerini yükle
load_dotenv()


def load_api_key() -> str:
    """
    Google Maps API anahtarını önce .streamlit/secrets.toml içinden,
    bulunamazsa .env (ortam değişkeni) üzerinden okur.
    """
    try:
        secret_key = st.secrets.get("GOOGLE_MAPS_API_KEY", "")
        if secret_key and secret_key != "BURAYA_GOOGLE_MAPS_API_KEY_YAZIN":
            return secret_key
    except Exception:
        pass

    env_key = os.getenv("GOOGLE_MAPS_API_KEY", "")
    if env_key and env_key != "BURAYA_GOOGLE_MAPS_API_KEY_YAZIN":
        return env_key
    return ""


def main() -> None:
    st.set_page_config(
        page_title="Konya Yemek Dağıtımı - ACO Rota Optimizasyonu",
        page_icon="🚚",
        layout="wide",
    )

    st.title("Konya Sıcak Yemek Dağıtımı - ACO Rota Optimizasyonu")
    st.markdown(
        "**Öğrenci:** Eren Biçimli (`2412721031`) | **Senaryo 1:** Konya ilindeki 20 farklı "
        "öğrenci yurduna en kısa yol ile sıcak yemek ulaştırılması"
    )

    api_key = load_api_key()

    # --- Yan Menü (Sidebar): ACO Parametreleri ---
    st.sidebar.header("Algoritma Parametreleri")

    num_ants = st.sidebar.slider("Karınca Sayısı", min_value=5, max_value=100, value=DEFAULT_NUM_ANTS, step=5)
    num_iterations = st.sidebar.slider("İterasyon Sayısı", min_value=10, max_value=300, value=DEFAULT_NUM_ITERATIONS, step=10)
    alpha = st.sidebar.slider("Alpha (Feromon Önemi - α)", min_value=0.1, max_value=5.0, value=DEFAULT_ALPHA, step=0.1)
    beta = st.sidebar.slider("Beta (Mesafe Önemi - β)", min_value=0.1, max_value=5.0, value=DEFAULT_BETA, step=0.1)
    evaporation_rate = st.sidebar.slider("Buharlaşma Oranı (ρ)", min_value=0.1, max_value=0.9, value=DEFAULT_EVAPORATION_RATE, step=0.05)

    st.sidebar.divider()
    st.sidebar.header("Mesafe Kaynağı")

    method_options = {
        "Google Maps API (Driving Distance)": "google_maps",
        "OSRM (Ücretsiz Gerçek Sürüş Mesafesi)": "osrm",
        "Haversine (Kuş Uçuşu)": "haversine",
    }
    default_index = 0 if api_key else 1
    selected_label = st.sidebar.selectbox(
        "Mesafe Hesaplama Yöntemi",
        options=list(method_options.keys()),
        index=default_index,
    )
    selected_method = method_options[selected_label]

    use_geocoding = st.sidebar.checkbox(
        "Koordinatları Geocoding API ile Güncelle",
        value=False,
        disabled=not bool(api_key),
    )

    if api_key:
        st.sidebar.success("Google Maps API anahtarı yüklendi.")
    else:
        st.sidebar.info(
            "Google Maps API anahtarı girilmediği için varsayılan olarak OSRM "
            "(gerçek karayolu sürüş mesafesi) kullanılır. `.env` veya "
            "`.streamlit/secrets.toml` dosyasına anahtar eklediğinizde Google Maps API aktif olur."
        )

    # Konum verilerini al
    locations = get_locations(api_key=api_key, use_geocoding=use_geocoding)

    # --- Duraklar Tablosu ---
    with st.expander("Konya Dağıtım Merkezi ve 20 Öğrenci Yurdu Listesi", expanded=False):
        df_locations = pd.DataFrame(
            [
                {
                    "No": i,
                    "Lokasyon": loc["name"],
                    "Adres": loc["address"],
                    "Enlem": loc["lat"],
                    "Boylam": loc["lng"],
                }
                for i, loc in enumerate(locations)
            ]
        )
        st.dataframe(df_locations, use_container_width=True, hide_index=True)

    # --- Algoritmayı Çalıştırma ---
    if st.button("En Kısa Rotayı Hesapla (ACO Başlat)", type="primary"):
        with st.spinner("Mesafe matrisi oluşturuluyor ve Karınca Kolonisi Algoritması çalışıyor..."):
            coords = get_coordinates_list(locations)
            dist_matrix, dur_matrix, source_label = get_distance_matrix(
                coords=coords,
                api_key=api_key,
                method=selected_method,
            )

            aco = AntColonyOptimizer(
                distance_matrix=dist_matrix,
                num_ants=num_ants,
                num_iterations=num_iterations,
                alpha=alpha,
                beta=beta,
                evaporation_rate=evaporation_rate,
                q=DEFAULT_Q,
                start_node=0,
            )
            best_tour, best_distance, history = aco.run()

            # Toplam süre varsa hesapla
            total_duration = None
            if dur_matrix is not None:
                total_duration = sum(
                    dur_matrix[best_tour[i]][best_tour[i + 1]]
                    for i in range(len(best_tour) - 1)
                )

            # Grafikleri figure/ klasörüne kaydet
            plot_route_figure(locations, best_tour, best_distance, save_path="figure/rota.png")
            conv_fig = plot_convergence(history, save_path="figure/convergence.png")

            st.session_state["result"] = {
                "locations": locations,
                "best_tour": best_tour,
                "best_distance": best_distance,
                "total_duration": total_duration,
                "history": history,
                "source_label": source_label,
                "conv_fig": conv_fig,
            }

    # --- Sonuçları Göster ---
    if "result" in st.session_state:
        res = st.session_state["result"]
        best_tour = res["best_tour"]
        best_distance = res["best_distance"]
        total_duration = res["total_duration"]
        locs = res["locations"]

        col1, col2, col3 = st.columns(3)
        col1.metric("En Kısa Toplam Mesafe", f"{best_distance:.2f} km")
        col2.metric(
            "Tahmini Toplam Süre",
            f"{total_duration:.1f} dk" if total_duration is not None else "API ile hesaplanır",
        )
        col3.metric("Mesafe Kaynağı", res["source_label"])

        # Harita ve Yakınsama Grafiği
        map_col, chart_col = st.columns([1.3, 1])

        with map_col:
            st.subheader("En Kısa Rota Haritası")
            route_map = create_route_map(locs, best_tour)
            st_folium(route_map, width=700, height=480, returned_objects=[])

        with chart_col:
            st.subheader("İterasyonlara Göre Mesafe Değişimi")
            st.pyplot(res["conv_fig"])

        # Sıralı rota listesi
        st.subheader("Önerilen Dağıtım Sırası")
        route_rows = [
            {
                "Sıra": step,
                "Durak": locs[idx]["name"],
                "Adres": locs[idx]["address"],
            }
            for step, idx in enumerate(best_tour)
        ]
        st.dataframe(pd.DataFrame(route_rows), use_container_width=True, hide_index=True)


if __name__ == "__main__":
    main()
