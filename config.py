"""
ACO (Karınca Kolonisi Algoritması) varsayılan parametre ayarları.
Öğrenci: Eren Biçimli (2412721031) - Senaryo 1 (Konya Sıcak Yemek Dağıtımı)
"""

# Varsayılan ACO Parametreleri
DEFAULT_NUM_ANTS = 25          # Her iterasyondaki karınca sayısı
DEFAULT_NUM_ITERATIONS = 100   # Toplam iterasyon sayısı
DEFAULT_ALPHA = 1.0            # Feromonun önem katsayısı (α)
DEFAULT_BETA = 3.0             # Mesafenin (sezgisel bilginin) önem katsayısı (β)
DEFAULT_EVAPORATION_RATE = 0.5 # Feromon buharlaşma oranı (ρ)
DEFAULT_Q = 100.0              # Feromon bırakma sabiti

# Harita ayarları (Konya merkez)
KONYA_CENTER = (37.8746, 32.4932)
DEFAULT_MAP_ZOOM = 11
