"""
Senaryo 1: Konya ilinde sıcak yemek dağıtım hizmeti veren firmanın
dağıtım merkezi ve 20 farklı öğrenci yurdu verileri.

Google Maps Geocoding API anahtarı verildiğinde adreslerden güncel
koordinatları çekebilir; anahtar yoksa hazır gerçek koordinatları kullanır.
"""

from typing import Dict, List, Optional, Tuple
import googlemaps


# Başlangıç noktası (0. indeks) dağıtım merkezi, devamındaki 20 nokta öğrenci yurtlarıdır.
LOCATIONS: List[Dict[str, object]] = [
    {
        "name": "Yemek Dağıtım Merkezi (Selçuklu)",
        "address": "Nalçacı Caddesi, Selçuklu, Konya, Türkiye",
        "lat": 37.8782,
        "lng": 32.4932,
        "is_depot": True,
    },
    {
        "name": "KYK Alaeddin Keykubat Yurdu",
        "address": "KYK Alaeddin Keykubat Öğrenci Yurdu, Bosna Hersek, Selçuklu, Konya",
        "lat": 38.0156,
        "lng": 32.5150,
    },
    {
        "name": "KYK Cumhuriyet Öğrenci Yurdu",
        "address": "KYK Cumhuriyet Öğrenci Yurdu, Bosna Hersek, Selçuklu, Konya",
        "lat": 38.0112,
        "lng": 32.5234,
    },
    {
        "name": "KYK Kutalmışoğlu Süleyman Şah Yurdu",
        "address": "Kutalmışoğlu Süleyman Şah Yurdu, Bosna Hersek, Selçuklu, Konya",
        "lat": 38.0185,
        "lng": 32.5210,
    },
    {
        "name": "KYK Konya Kız Öğrenci Yurdu",
        "address": "KYK Konya Kız Öğrenci Yurdu, Akademi, Selçuklu, Konya",
        "lat": 38.0260,
        "lng": 32.5105,
    },
    {
        "name": "KYK Şems-i Tebrizi Öğrenci Yurdu",
        "address": "KYK Şems-i Tebrizi Öğrenci Yurdu, Kosova, Selçuklu, Konya",
        "lat": 38.0045,
        "lng": 32.5290,
    },
    {
        "name": "KYK Mevlana Öğrenci Yurdu",
        "address": "KYK Mevlana Öğrenci Yurdu, Melikşah, Meram, Konya",
        "lat": 37.8725,
        "lng": 32.4648,
    },
    {
        "name": "KYK Meram Öğrenci Yurdu",
        "address": "KYK Meram Öğrenci Yurdu, Yenişehir, Meram, Konya",
        "lat": 37.8610,
        "lng": 32.4590,
    },
    {
        "name": "KYK Melike Hatun Kız Yurdu",
        "address": "KYK Melike Hatun Kız Öğrenci Yurdu, Lalebahçe, Meram, Konya",
        "lat": 37.8485,
        "lng": 32.4420,
    },
    {
        "name": "KYK Tahir Büyükkörükçü Yurdu",
        "address": "KYK Tahir Büyükkörükçü Öğrenci Yurdu, Köyceğiz, Meram, Konya",
        "lat": 37.8742,
        "lng": 32.4195,
    },
    {
        "name": "KYK Ali Ulvi Kurucu Yurdu",
        "address": "KYK Ali Ulvi Kurucu Öğrenci Yurdu, Köyceğiz, Meram, Konya",
        "lat": 37.8768,
        "lng": 32.4230,
    },
    {
        "name": "KYK Kimya Hatun Kız Yurdu",
        "address": "KYK Kimya Hatun Kız Öğrenci Yurdu, Hocacihan, Selçuklu, Konya",
        "lat": 37.8845,
        "lng": 32.4620,
    },
    {
        "name": "KYK Sadreddin Konevi Yurdu",
        "address": "KYK Sadreddin Konevi Öğrenci Yurdu, Yazır, Selçuklu, Konya",
        "lat": 37.9510,
        "lng": 32.5025,
    },
    {
        "name": "KYK Beyhekim Öğrenci Yurdu",
        "address": "KYK Beyhekim Öğrenci Yurdu, Beyhekim, Selçuklu, Konya",
        "lat": 37.9730,
        "lng": 32.5090,
    },
    {
        "name": "KYK Fahrünnisa Hatun Kız Yurdu",
        "address": "KYK Fahrünnisa Hatun Kız Öğrenci Yurdu, Sancak, Selçuklu, Konya",
        "lat": 37.9640,
        "lng": 32.5240,
    },
    {
        "name": "KYK Karatay Öğrenci Yurdu",
        "address": "KYK Karatay Öğrenci Yurdu, Akabe, Karatay, Konya",
        "lat": 37.8695,
        "lng": 32.5295,
    },
    {
        "name": "KYK Konya Erkek Öğrenci Yurdu",
        "address": "KYK Konya Erkek Öğrenci Yurdu, Ferhuniye, Selçuklu, Konya",
        "lat": 37.8760,
        "lng": 32.4880,
    },
    {
        "name": "KYK Kadı Burhaneddin Yurdu",
        "address": "KYK Kadı Burhaneddin Öğrenci Yurdu, Erenköy, Selçuklu, Konya",
        "lat": 37.9265,
        "lng": 32.4875,
    },
    {
        "name": "KYK Gevher Hatun Yurdu",
        "address": "KYK Gevher Hatun Öğrenci Yurdu, Fetih, Karatay, Konya",
        "lat": 37.8815,
        "lng": 32.5180,
    },
    {
        "name": "KYK Selçuklu Öğrenci Yurdu",
        "address": "KYK Selçuklu Öğrenci Yurdu, Şeker, Selçuklu, Konya",
        "lat": 37.8930,
        "lng": 32.4730,
    },
    {
        "name": "Karatay Üniversite Çevresi Yurdu",
        "address": "KTO Karatay Üniversitesi, Akabe, Karatay, Konya",
        "lat": 37.8630,
        "lng": 32.5360,
    },
]


def get_locations(api_key: Optional[str] = None, use_geocoding: bool = False) -> List[Dict[str, object]]:
    """
    Konya yemek dağıtım merkezi ve 20 öğrenci yurdu listesini döndürür.

    Args:
        api_key: Google Maps API anahtarı.
        use_geocoding: True ise ve geçerli bir api_key verilmişse Google Maps
            Geocoding API ile adreslerden güncel koordinatları çeker.

    Returns:
        Her biri name, address, lat, lng alanlarını içeren sözlük listesi.
    """
    locations = [loc.copy() for loc in LOCATIONS]

    if not use_geocoding or not api_key:
        return locations

    gmaps = googlemaps.Client(key=api_key)
    for loc in locations:
        try:
            result = gmaps.geocode(loc["address"])
            if result:
                geo = result[0]["geometry"]["location"]
                loc["lat"] = geo["lat"]
                loc["lng"] = geo["lng"]
        except Exception:
            # Herhangi bir adres bulunamazsa mevcut koordinat korunur.
            continue

    return locations


def get_coordinates_list(locations: List[Dict[str, object]]) -> List[Tuple[float, float]]:
    """Konum sözlüklerinden (lat, lng) demet listesi oluşturur."""
    return [(float(loc["lat"]), float(loc["lng"])) for loc in locations]
