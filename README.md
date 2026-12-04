# Konya Sıcak Yemek Dağıtımı - Karınca Kolonisi Algoritması (ACO) ile Rota Optimizasyonu

- **Ad Soyad:** Eren Biçimli
- **Okul Numarası:** 2412721031
- **Senaryo:** Senaryo 1 — Konya ilinde sıcak yemek dağıtım hizmeti veren bir yemek firmasının her gün 20 farklı öğrenci yurduna yemeğin soğumaması ve yakıt tasarrufu için en kısa rotayla yemek ulaştırması.
- **GitHub Repo:** https://github.com/ErenBicimli/aco_yol_optimizasyonu

## Projenin Amacı

Bu projede, Konya il merkezindeki yemek dağıtım mutfağından çıkış yaparak 20 farklı öğrenci yurduna uğrayıp tekrar merkeze dönen servis aracının **en kısa rotasını** bulmak için **Karınca Kolonisi Algoritması (Ant Colony Optimization - ACO)** geliştirilmiştir.

Noktalar arası mesafeler **Google Maps Distance Matrix API** (gerçek karayolu sürüş mesafesi - driving distance) ile alınmakta; API anahtarı girilmediği durumlarda ise ücretsiz **OSRM** (gerçek karayolu sürüş mesafesi ve süresi) veya **Haversine** (kuş uçuşu) mesafesi kullanılmaktadır. Sonuçlar **Streamlit** arayüzü üzerinden harita ve yakınsama grafiği ile görselleştirilmektedir.

## Proje Klasör Yapısı

```text
aco_yol_optimizasyonu/
├── main.py                      # Streamlit ana uygulama dosyası
├── config.py                    # ACO varsayılan parametre ayarları
├── requirements.txt             # Gerekli Python kütüphaneleri
├── aco_yol_optimizasyonu.ipynb  # Adım adım çalıştırılabilir Jupyter Notebook
├── .env                         # Google Maps API anahtarı (.gitignore içinde)
├── .gitignore                   # Gizli dosyaları koruma listesi
├── data/
│   └── coordinates.py           # Konya dağıtım merkezi ve 20 öğrenci yurdu verileri
├── core/
│   ├── haversine.py             # Kuş uçuşu mesafe hesabı (Haversine)
│   ├── matrix_utils.py          # Google Maps Distance Matrix API mesafe matrisi
│   └── ant_algorithm.py         # Karınca Kolonisi Algoritması (ACO)
├── visual/
│   └── plotting.py              # Harita çizimi ve iterasyon yakınsama grafiği
├── .streamlit/
│   └── secrets.toml             # Streamlit API anahtarı (.gitignore içinde)
├── figure/                      # Oluşturulan rota.png ve convergence.png (.gitignore içinde)
└── README.md
```

## Kurulum

1. Depoyu klonlayın veya proje klasörüne gidin:
   ```bash
   git clone https://github.com/ErenBicimli/aco_yol_optimizasyonu.git
   cd aco_yol_optimizasyonu
   ```

2. Gerekli kütüphaneleri yükleyin:
   ```bash
   pip install -r requirements.txt
   ```

3. Google Maps API anahtarınızı ekleyin:
   - `.env` dosyasını açıp `GOOGLE_MAPS_API_KEY=AIza...` şeklinde kendi anahtarınızı yazın **veya**
   - `.streamlit/secrets.toml` dosyasını açıp `GOOGLE_MAPS_API_KEY = "AIza..."` şeklinde yazın.
   - Bu dosyalar `.gitignore` içinde olduğu için GitHub'a yüklenmez.

## Çalıştırma

Streamlit arayüzünü başlatmak için:

```bash
python -m streamlit run main.py
```

Açılan arayüzde:
- Sol menüden karınca sayısı, iterasyon sayısı, α (feromon önemi), β (mesafe önemi) ve buharlaşma oranı (ρ) parametrelerini ayarlayabilirsiniz.
- **En Kısa Rotayı Hesapla (ACO Başlat)** butonuna basarak en kısa dağıtım rotasını harita üzerinde ve iterasyonlara göre mesafe değişimini grafikte görebilirsiniz.
- Grafikler otomatik olarak `figure/rota.png` ve `figure/convergence.png` olarak kaydedilir.
