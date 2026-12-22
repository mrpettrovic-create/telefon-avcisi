
import streamlit as st
import requests
import re
import time
from urllib.parse import quote_plus

st.set_page_config(
    page_title="Telefon Avcısı",
    page_icon="📱",
    layout="wide"
)

st.title("📱 Telefon Avcısı")
st.caption("Uygun fiyatlı iPhone fırsatlarını keşfet.")

# API anahtarı Streamlit Secrets üzerinden okunur.
try:
    API_KEY = st.secrets["BRAVE_API_KEY"]
except Exception:
    API_KEY = ""

MODELS = [
    "iPhone 13",
    "iPhone 13 Pro",
    "iPhone 13 Pro Max",
    "iPhone 14",
    "iPhone 14 Plus",
    "iPhone 14 Pro",
    "iPhone 14 Pro Max",
    "iPhone 15",
    "iPhone 15 Plus",
    "iPhone 15 Pro",
    "iPhone 15 Pro Max",
    "iPhone 16",
    "iPhone 16 Plus",
    "iPhone 16 Pro",
    "iPhone 16 Pro Max",
    "iPhone 17",
    "iPhone 17 Pro",
    "iPhone 17 Pro Max"
]

SOURCES = {
    "Sahibinden": "sahibinden.com",
    "Letgo": "letgo.com"
}

def brave_search(query):
    url = "https://api.search.brave.com/res/v1/web/search"

    headers = {
        "Accept": "application/json",
        "X-Subscription-Token": API_KEY
    }

    params = {
        "q": query,
        "count": 20,
        "country": "TR",
        "search_lang": "tr",
        "safesearch": "moderate"
    }

    response = requests.get(
        url,
        headers=headers,
        params=params,
        timeout=25
    )

    response.raise_for_status()
    return response.json()


def extract_price(text):
    patterns = [
        r'(\d{1,3}(?:[.,]\d{3})+)\s*(?:TL|₺)',
        r'(\d{4,6})\s*(?:TL|₺)'
    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            value = match.group(1).replace(".", "").replace(",", "")
            try:
                return int(value)
            except ValueError:
                pass

    return None


def search_listings(cities, models, min_price, max_price, sources):
    results = []
    seen_urls = set()
    errors = []

    progress = st.progress(0)
    total = max(1, len(cities) * len(sources))
    completed = 0

    for city in cities:
        for source_name in sources:
            domain = SOURCES[source_name]

            model_query = " OR ".join(
                f'"{model}"' for model in models
            )

            query = (
                f"site:{domain} iPhone "
                f"({model_query}) "
                f"{city} "
                f"{min_price} {max_price} TL"
            )

            try:
                data = brave_search(query)

                web_results = data.get("web", {}).get("results", [])

                for item in web_results:
                    title = item.get("title", "")
                    link = item.get("url", "")
                    description = item.get("description", "")

                    if not link or link in seen_urls:
                        continue

                    if domain not in link.lower():
                        continue

                    seen_urls.add(link)

                    combined = f"{title} {description}"
                    price = extract_price(combined)

                    results.append({
                        "title": title,
                        "url": link,
                        "description": description,
                        "city": city,
                        "source": source_name,
                        "price": price
                    })

                # API'ye gereksiz hızlı istek göndermemek için.
                time.sleep(1)

            except requests.exceptions.HTTPError as error:
                errors.append(
                    f"{source_name} / {city}: HTTP hatası "
                    f"({error.response.status_code if error.response else 'bilinmiyor'})"
                )
            except requests.exceptions.RequestException:
                errors.append(
                    f"{source_name} / {city}: Bağlantı hatası"
                )
            except Exception:
                errors.append(
                    f"{source_name} / {city}: Beklenmeyen hata"
                )

            completed += 1
            progress.progress(completed / total)

    progress.empty()

    return results, errors


# SIDEBAR
with st.sidebar:
    st.header("🔎 Arama kriterleri")

    cities = st.multiselect(
        "Şehirler",
        ["Ankara", "İstanbul"],
        default=["Ankara", "İstanbul"]
    )

    min_price, max_price = st.slider(
        "Fiyat aralığı (TL)",
        min_value=0,
        max_value=100000,
        value=(20000, 50000),
        step=1000
    )

    models = st.multiselect(
        "iPhone modelleri",
        MODELS,
        default=[
            "iPhone 13",
            "iPhone 14",
            "iPhone 15",
            "iPhone 16",
            "iPhone 17",
            "iPhone 14 Pro",
            "iPhone 15 Pro",
            "iPhone 16 Pro",
            "iPhone 17 Pro"
        ]
    )

    sources = st.multiselect(
        "İlan kaynakları",
        list(SOURCES.keys()),
        default=list(SOURCES.keys())
    )

    st.divider()
    st.caption("Telefon Avcısı v1.0")


# MAIN
st.header("🎯 Fırsat arama")

st.info(
    "Arama motorunda herkese açık ve indekslenmiş ilanlar aranır. "
    "İlanların güncel fiyatı ve hâlâ yayında olup olmadığı "
    "satın almadan önce kontrol edilmelidir."
)

if st.button("🔍 FIRSATLARI ARA", type="primary", use_container_width=True):

    if not API_KEY:
        st.error(
            "Brave API anahtarı bulunamadı. "
            "Streamlit Secrets bölümünü kontrol et."
        )

    elif not cities or not models or not sources:
        st.warning("Şehir, model ve kaynak seçmelisin.")

    else:
        with st.spinner("İlanlar aranıyor..."):
            results, errors = search_listings(
                cities,
                models,
                min_price,
                max_price,
                sources
            )

        st.session_state["results"] = results
        st.session_state["errors"] = errors

if "results" in st.session_state:

    results = st.session_state["results"]
    errors = st.session_state.get("errors", [])

    st.divider()
    st.header(f"📋 Arama sonuçları ({len(results)})")

    if errors:
        with st.expander("Arama sırasında oluşan hatalar"):
            for error in errors:
                st.warning(error)

    if not results:
        st.warning(
            "Sonuç bulunamadı. Farklı modeller veya şehirlerle tekrar dene."
        )

    for item in results:

        with st.container(border=True):
            st.subheader(item["title"])

            st.caption(
                f"📍 {item['city']}  |  "
                f"🌐 {item['source']}"
            )

            st.write(item["description"])

            if item["price"] is not None:
                st.write(
                    f"**Arama sonucunda görünen fiyat:** "
                    f"{item['price']:,} TL"
                )
                if not (min_price <= item["price"] <= max_price):
                    st.caption(
                        "Bu fiyat seçtiğin aralığın dışında."
                    )
            else:
                st.caption(
                    "Fiyat bilgisi arama sonucundan doğrulanamadı."
                )

            st.link_button(
                "İlanı incele ↗",
                item["url"]
            )

st.divider()
st.caption(
    "Telefon Avcısı v1.0 | Yalnızca herkese açık arama sonuçları. "
    "Otomatik ilan kazıma veya satın alma işlemi yapılmaz."
)
