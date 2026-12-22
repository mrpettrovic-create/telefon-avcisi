# Telefon Avcısı — İlk prototip

Bu sürüm, ilan bilgilerini elle girerek kâr hesabı yapmanı, ilanları kaydetmeni ve satıcıya mesaj taslağı hazırlamanı sağlar.

## Bilgisayarda çalıştırma

1. Python 3.10 veya üzerini yükle.
2. Bu klasörü aç.
3. Terminal / Komut İstemi'nde klasöre gir.
4. Şunları çalıştır:

```bash
pip install -r requirements.txt
streamlit run app.py
```

Uygulama tarayıcıda açılır.

## İlk sürümün sınırları

- Sahibinden / Letgo otomatik taraması henüz bağlı değil.
- WhatsApp mesaj gönderimi yok; mesaj taslağı hazırlanır.
- Tahmini satış fiyatını kullanıcı girer.
- Veriler `telefon_avcisi.db` adlı yerel SQLite dosyasında saklanır.

Bir sonraki geliştirme aşamasında ücretsiz çevrimiçi test yayını, kullanıcı girişi, izinli ilan kaynakları ve yapay zekâ analizini ekleyeceğiz.
