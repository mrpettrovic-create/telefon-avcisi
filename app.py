import streamlit as st
import sqlite3
from pathlib import Path
from datetime import datetime

DB = Path("telefon_avcisi.db")

st.set_page_config(page_title="Telefon Avcısı", page_icon="📱", layout="wide")

def connect():
    con = sqlite3.connect(DB)
    con.execute("""
        CREATE TABLE IF NOT EXISTS listings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT,
            model TEXT,
            storage TEXT,
            city TEXT,
            device_type TEXT,
            buy_price REAL,
            resale_price REAL,
            expenses REAL,
            battery TEXT,
            condition TEXT,
            notes TEXT,
            seller_url TEXT
        )
    """)
    return con

def money(v):
    return f"{v:,.0f} TL".replace(",", ".")

st.title("📱 Telefon Avcısı")
st.caption("iPhone al-sat fırsatlarını kaydet, kârını hesapla ve satıcı mesajı hazırla.")

with st.sidebar:
    st.header("Arama hedefleri")
    st.write("**Şehirler:** Ankara, İstanbul")
    st.write("**Bütçe:** 20.000–50.000 TL")
    st.write("**Minimum net kâr:** 5.000 TL")
    st.info("Bu ilk prototipte ilan bilgileri elle girilir. Otomatik kaynak bağlantıları sonraki aşamada eklenecek.")

tab1, tab2 = st.tabs(["➕ İlan ekle / analiz et", "📋 Kayıtlı ilanlar"])

with tab1:
    st.subheader("İlan bilgileri")
    c1, c2, c3 = st.columns(3)
    with c1:
        model = st.text_input("Model", placeholder="iPhone 15 Pro")
        storage = st.selectbox("Hafıza", ["128 GB", "256 GB", "512 GB", "1 TB"])
        city = st.selectbox("Şehir", ["Ankara", "İstanbul", "Diğer"])
        device_type = st.selectbox("Cihaz türü", ["Türkiye cihazı", "Yurt dışı"])
    with c2:
        buy_price = st.number_input("İstenen alış fiyatı (TL)", min_value=0, step=500)
        resale_price = st.number_input("Tahmini satış fiyatı (TL)", min_value=0, step=500)
        expenses = st.number_input("Toplam gider (TL)", min_value=0, step=100)
        battery = st.text_input("Pil sağlığı", placeholder="%89")
    with c3:
        condition = st.selectbox("Kozmetik durum", ["Belirtilmedi", "Çok iyi", "İyi", "Orta", "Yıpranmış"])
        seller_url = st.text_input("İlan bağlantısı")
        notes = st.text_area("Açıklama / şüpheli noktalar", height=120)

    net = resale_price - buy_price - expenses
    margin = (net / buy_price * 100) if buy_price else 0
    st.divider()
    k1, k2, k3 = st.columns(3)
    k1.metric("Tahmini net kâr", money(net))
    k2.metric("Alış fiyatına göre getiri", f"%{margin:.1f}")
    k3.metric("Hedef", "Ulaşıldı" if net >= 5000 else "Hedef altında")

    if buy_price and resale_price:
        if net >= 5000:
            decision = "AL — hedef kâr karşılanıyor (cihaz kontrolleri şart)."
        elif net > 0:
            decision = "PAZARLIK YAP — 5.000 TL net kâr hedefi için alış fiyatını düşür."
        else:
            decision = "UZAK DUR — mevcut varsayımlarla zarar görünüyor."
        st.success(decision) if net >= 5000 else st.warning(decision)

    st.subheader("Satıcıya mesaj taslağı")
    target_buy = max(0, resale_price - expenses - 5000)
    draft = (
        f"Merhaba, {model} {storage} ilanınızla ilgileniyorum. "
        f"Cihazın pil sağlığı, parça değişimi, Face ID, ekran ve kasa durumu hakkında "
        f"bilgi verebilir misiniz? Mümkünse bu alanların fotoğraflarını da paylaşabilir misiniz? "
        f"Cihazı kontrol ederek almak isterim. Son fiyat olarak {money(target_buy)} düşünür müsünüz?"
    )
    st.text_area("Kopyalanabilir taslak", value=draft, height=130)

    if st.button("İlanı kaydet", type="primary", disabled=not model.strip()):
        con = connect()
        con.execute(
            """INSERT INTO listings
            (created_at, model, storage, city, device_type, buy_price, resale_price,
             expenses, battery, condition, notes, seller_url)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (datetime.now().isoformat(timespec="seconds"), model, storage, city,
             device_type, buy_price, resale_price, expenses, battery, condition, notes, seller_url)
        )
        con.commit()
        con.close()
        st.success("İlan kaydedildi.")

with tab2:
    st.subheader("Kayıtlı ilanlar")
    con = connect()
    rows = con.execute(
        """SELECT created_at, model, storage, city, device_type, buy_price,
                  resale_price, expenses, battery, condition, seller_url
           FROM listings ORDER BY id DESC"""
    ).fetchall()
    con.close()
    if rows:
        for row in rows:
            created, model, storage, city, dtype, buy, resale, expenses, battery, condition, url = row
            net = (resale or 0) - (buy or 0) - (expenses or 0)
            with st.expander(f"{model} {storage} — {money(net)} tahmini net kâr"):
                st.write(f"**Şehir:** {city} · **Tür:** {dtype} · **Pil:** {battery or 'Belirtilmedi'}")
                st.write(f"**Kozmetik:** {condition}")
                st.write(f"**Alış:** {money(buy or 0)} · **Satış tahmini:** {money(resale or 0)} · **Gider:** {money(expenses or 0)}")
                if url:
                    st.markdown(f"[İlanı aç]({url})")
    else:
        st.info("Henüz kayıt yok. İlk ilanını üstteki sekmeden ekleyebilirsin.")

st.divider()
st.caption("Not: Kâr hesabı girilen tahmini satış fiyatına dayanır; cihaz doğrulaması ve piyasa kontrolü yapılmadan satın alma kararı verilmemelidir.")
