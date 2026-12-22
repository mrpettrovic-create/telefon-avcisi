
import streamlit as st
from urllib.parse import quote_plus

st.set_page_config(page_title="Telefon Avcısı", page_icon="📱", layout="wide")

st.title("📱 Telefon Avcısı")
st.caption("Uygun fiyatlı iPhone fırsatlarını tek tuşla ara.")

with st.sidebar:
    st.header("Arama kriterleri")
    cities = st.multiselect("Şehirler", ["Ankara", "İstanbul"], default=["Ankara", "İstanbul"])
    min_price, max_price = st.slider("Fiyat aralığı (TL)", 0, 100000, (20000, 50000), step=1000)
    models = st.multiselect(
        "iPhone modelleri",
        ["iPhone 13", "iPhone 14", "iPhone 15", "iPhone 16", "iPhone 17",
         "iPhone 14 Pro", "iPhone 15 Pro", "iPhone 16 Pro", "iPhone 17 Pro",
         "iPhone 14 Pro Max", "iPhone 15 Pro Max", "iPhone 16 Pro Max",
         "iPhone 17 Pro Max"],
        default=["iPhone 13", "iPhone 14", "iPhone 15", "iPhone 16",
                 "iPhone 17", "iPhone 14 Pro", "iPhone 15 Pro",
                 "iPhone 16 Pro", "iPhone 17 Pro"]
    )
    device_types = st.multiselect(
        "Cihaz türü",
        ["Türkiye cihazı", "Yurt dışı"],
        default=["Türkiye cihazı", "Yurt dışı"]
    )
    battery = st.selectbox("Minimum pil", ["Farketmez", "%80", "%85", "%90", "%95"])
    condition = st.selectbox("Kozmetik", ["Farketmez", "Temiz / Çok iyi", "İyi", "Hasarsız"])

st.divider()
st.subheader("Fırsat arama")

st.write("Kriterlerini belirledikten sonra aşağıdaki düğmeye bas.")

if st.button("🔍 FIRSATLARI ARA", type="primary", use_container_width=True):
    if not cities or not models:
        st.warning("En az bir şehir ve model seçmelisin.")
    else:
        st.session_state["search_started"] = True

if st.session_state.get("search_started"):
    st.divider()
    st.subheader("Arama sonuçlarına ulaş")

    st.info(
        "Bu sürüm, seçtiğin kriterlere göre arama bağlantıları oluşturur. "
        "İlanları otomatik çekme henüz bağlı değildir."
    )

    for city in cities:
        st.markdown(f"### 📍 {city}")

        query = (
            f'"{" OR ".join(models)}" {city} '
            f'{min_price} {max_price} {" ".join(device_types)}'
        )

        sahibinden = "site:sahibinden.com/ilan " + query
        letgo = "site:letgo.com " + query

        col1, col2 = st.columns(2)

        with col1:
            st.markdown(
                f"[Sahibinden ilanlarını ara](https://www.google.com/search?q={quote_plus(sahibinden)})"
            )

        with col2:
            st.markdown(
                f"[Letgo ilanlarını ara](https://www.google.com/search?q={quote_plus(letgo)})"
            )

        st.caption(
            f"Modeller: {', '.join(models)} | "
            f"Bütçe: {min_price:,}–{max_price:,} TL".replace(",", ".")
        )

st.divider()
st.caption("Telefon Avcısı v0.2")
