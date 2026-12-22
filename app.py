import requests
import re
import time
from urllib.parse import quote_plus
import html
from urllib.parse import urlparse

st.set_page_config(
page_title="Telefon Avcısı",
@@ -12,162 +13,215 @@
)

st.title("📱 Telefon Avcısı")
st.caption("Uygun fiyatlı iPhone fırsatlarını keşfet.")
st.caption("iPhone al-sat fırsatlarını keşfet.")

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
    "iPhone 13", "iPhone 13 Pro", "iPhone 13 Pro Max",
    "iPhone 14", "iPhone 14 Plus", "iPhone 14 Pro",
"iPhone 14 Pro Max",
    "iPhone 15",
    "iPhone 15 Plus",
    "iPhone 15 Pro",
    "iPhone 15", "iPhone 15 Plus", "iPhone 15 Pro",
"iPhone 15 Pro Max",
    "iPhone 16",
    "iPhone 16 Plus",
    "iPhone 16 Pro",
    "iPhone 16", "iPhone 16 Plus", "iPhone 16 Pro",
"iPhone 16 Pro Max",
    "iPhone 17",
    "iPhone 17 Pro",
    "iPhone 17 Pro Max"
    "iPhone 17", "iPhone 17 Pro", "iPhone 17 Pro Max"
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
def clean_text(value):
    value = html.unescape(str(value or ""))
    value = re.sub(r"<[^>]+>", " ", value)
    value = re.sub(r"\s+", " ", value)
    return value.strip()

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
def normalize(value):
    value = clean_text(value).lower()
    value = re.sub(r"[^a-z0-9]", "", value)
    return value


def extract_price(text):
    text = clean_text(text)

    matches = re.findall(
        r"(?<!\d)(\d{1,3}(?:[.,]\d{3})+|\d{4,6})\s*(?:TL|₺)",
        text,
        re.IGNORECASE
)

    response.raise_for_status()
    return response.json()
    for match in matches:
        try:
            price = int(match.replace(".", "").replace(",", ""))
            if 1000 <= price <= 300000:
                return price
        except ValueError:
            continue

    return None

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

def matching_model(text, selected_models):
    normalized_text = normalize(text)

    for model in selected_models:
        if normalize(model) in normalized_text:
            return model

return None


def valid_listing_url(url, source):
    try:
        parsed = urlparse(url)
        host = parsed.netloc.lower().replace("www.", "")
        path = parsed.path.lower()

        if source == "Sahibinden":
            return (
                host == "sahibinden.com"
                and "/ilan/" in path
            )

        if source == "Letgo":
            return (
                host == "letgo.com"
                and (
                    "/item/" in path
                    or "/i/" in path
                )
            )

    except Exception:
        return False

    return False


def brave_search(query):
    response = requests.get(
        "https://api.search.brave.com/res/v1/web/search",
        headers={
            "Accept": "application/json",
            "X-Subscription-Token": API_KEY
        },
        params={
            "q": query,
            "count": 20,
            "country": "TR",
            "search_lang": "tr",
            "safesearch": "moderate"
        },
        timeout=25
    )

    response.raise_for_status()
    return response.json()


def search_listings(cities, models, min_price, max_price, sources):
results = []
    seen_urls = set()
    out_of_range = []
errors = []
    seen_urls = set()

    progress = st.progress(0)
total = max(1, len(cities) * len(sources))
completed = 0
    progress = st.progress(0)

    for city in cities:
        for source_name in sources:
            domain = SOURCES[source_name]
    model_query = " OR ".join(
        f'"{model}"' for model in models
    )

            model_query = " OR ".join(
                f'"{model}"' for model in models
            )
    for city in cities:
        for source in sources:
            domain = SOURCES[source]

query = (
                f"site:{domain} iPhone "
                f"site:{domain} "
f"({model_query}) "
f"{city} "
                f"{min_price} {max_price} TL"
                f"satılık ikinci el"
)

try:
data = brave_search(query)
                items = data.get("web", {}).get("results", [])

                web_results = data.get("web", {}).get("results", [])

                for item in web_results:
                    title = item.get("title", "")
                    link = item.get("url", "")
                    description = item.get("description", "")
                for item in items:
                    title = clean_text(item.get("title", ""))
                    description = clean_text(
                        item.get("description", "")
                    )
                    link = item.get("url", "").strip()

if not link or link in seen_urls:
continue

                    if domain not in link.lower():
                    if not valid_listing_url(link, source):
continue

                    seen_urls.add(link)
                    matched = matching_model(
                        title + " " + description,
                        models
                    )

                                   for item in items:
                    title = clean_text(item.get("title", ""))
                    description = clean_text(
                        item.get("description", "")
                    )
                    link = item.get("url", "").strip()

                    if not link or link in seen_urls:
                        continue

                    if domain not in link.lower():
                        continue

                    if not valid_listing_url(link, source):
                        continue

                    matched = matching_model(
                        title + " " + description,
                        models
                    )

                    if not matched:
                        continue

                    combined = f"{title} {description}"
                    price = extract_price(combined)

                    if price is None:
                        continue

                    if not min_price <= price <= max_price:
                        continue

                    listing = {
                        "title": title,
                        "url": link,
                        "description": description,
                        "city": city,
                        "source": source_name,
                        "model": matched,
                        "price": price
                    }

                    seen_urls.add(link)
                    results.append(listing)
                    seen_urls.add(link)

                    if price is not None:
                        if min_price <= price <= max_price:
                            results.append(listing)
                        else:
                            out_of_range.append(listing)
                    else:
                        results.append(listing)

                # API'ye gereksiz hızlı istek göndermemek için.
time.sleep(1)

except requests.exceptions.HTTPError as error:
                errors.append(
                    f"{source_name} / {city}: HTTP hatası "
                    f"({error.response.status_code if error.response else 'bilinmiyor'})"
                status = (
                    error.response.status_code
                    if error.response else "bilinmiyor"
)
                errors.append(f"{source} / {city}: HTTP {status}")

except requests.exceptions.RequestException:
                errors.append(
                    f"{source_name} / {city}: Bağlantı hatası"
                )
                errors.append(f"{source} / {city}: Bağlantı hatası")

except Exception:
                errors.append(
                    f"{source_name} / {city}: Beklenmeyen hata"
                )
                errors.append(f"{source} / {city}: Beklenmeyen hata")

completed += 1
progress.progress(completed / total)

progress.empty()

    return results, errors
    return results, out_of_range, errors


# SIDEBAR
@@ -182,25 +236,19 @@ def search_listings(cities, models, min_price, max_price, sources):

min_price, max_price = st.slider(
"Fiyat aralığı (TL)",
        min_value=0,
        max_value=100000,
        value=(20000, 50000),
        0, 100000,
        (20000, 50000),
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
            "iPhone 13", "iPhone 14", "iPhone 15",
            "iPhone 16", "iPhone 17",
            "iPhone 14 Pro", "iPhone 15 Pro",
            "iPhone 16 Pro", "iPhone 17 Pro"
]
)

@@ -210,33 +258,30 @@ def search_listings(cities, models, min_price, max_price, sources):
default=list(SOURCES.keys())
)

    st.divider()
    st.caption("Telefon Avcısı v1.0")


# MAIN
# SEARCH
st.header("🎯 Fırsat arama")

st.info(
    "Arama motorunda herkese açık ve indekslenmiş ilanlar aranır. "
    "İlanların güncel fiyatı ve hâlâ yayında olup olmadığı "
    "satın almadan önce kontrol edilmelidir."
    "Yalnızca herkese açık arama sonuçları kullanılır. "
    "İlanların güncelliği ve fiyatı ayrıca kontrol edilmelidir."
)

if st.button("🔍 FIRSATLARI ARA", type="primary", use_container_width=True):
if st.button(
    "🔍 FIRSATLARI ARA",
    type="primary",
    use_container_width=True
):

if not API_KEY:
        st.error(
            "Brave API anahtarı bulunamadı. "
            "Streamlit Secrets bölümünü kontrol et."
        )
        st.error("Brave API anahtarı bulunamadı.")

elif not cities or not models or not sources:
st.warning("Şehir, model ve kaynak seçmelisin.")

else:
        with st.spinner("İlanlar aranıyor..."):
            results, errors = search_listings(
        with st.spinner("İlanlar taranıyor..."):
            results, out_of_range, errors = search_listings(
cities,
models,
min_price,
@@ -245,59 +290,77 @@ def search_listings(cities, models, min_price, max_price, sources):
)

st.session_state["results"] = results
        st.session_state["out_of_range"] = out_of_range
st.session_state["errors"] = errors


# RESULTS
if "results" in st.session_state:

results = st.session_state["results"]
    errors = st.session_state.get("errors", [])
    out_of_range = st.session_state["out_of_range"]
    errors = st.session_state["errors"]

st.divider()
    st.header(f"📋 Arama sonuçları ({len(results)})")

    col1, col2, col3 = st.columns(3)

    col1.metric("Bütçeye uygun / fiyatı belirsiz", len(results))
    col2.metric("Bütçe dışı", len(out_of_range))
    col3.metric("Toplam bulunan", len(results) + len(out_of_range))

if errors:
        with st.expander("Arama sırasında oluşan hatalar"):
        with st.expander("Arama hataları"):
for error in errors:
st.warning(error)

    st.subheader("🟢 Bulunan ilanlar")

if not results:
        st.warning(
            "Sonuç bulunamadı. Farklı modeller veya şehirlerle tekrar dene."
        )
        st.info("Bu kriterlerle uygun ilan bulunamadı.")

for item in results:

with st.container(border=True):
st.subheader(item["title"])

st.caption(
                f"📍 {item['city']}  |  "
                f"📍 {item['city']} | "
                f"📱 {item['model']} | "
f"🌐 {item['source']}"
)

st.write(item["description"])

if item["price"] is not None:
                st.write(
                    f"**Arama sonucunda görünen fiyat:** "
                    f"{item['price']:,} TL"
                st.markdown(
                    f"**Bulunan fiyat: {item['price']:,} TL**"
)
                if not (min_price <= item["price"] <= max_price):
                    st.caption(
                        "Bu fiyat seçtiğin aralığın dışında."
                    )
else:
                st.caption(
                    "Fiyat bilgisi arama sonucundan doğrulanamadı."
                st.warning(
                    "Arama sonucunda doğrulanabilir fiyat bulunamadı."
)

            st.link_button(
                "İlanı incele ↗",
                item["url"]
            st.link_button("İlanı incele ↗", item["url"])

    st.divider()
    st.subheader("🟠 Bütçe dışındaki ilanlar")

    if not out_of_range:
        st.caption("Bütçe dışında ilan bulunamadı.")

    for item in out_of_range:

        with st.container(border=True):
            st.write(f"**{item['title']}**")

            st.caption(
                f"{item['city']} | {item['model']} | {item['source']}"
)

            st.write(f"Fiyat: {item['price']:,} TL")
            st.link_button("İlanı incele ↗", item["url"])


st.divider()
st.caption(
    "Telefon Avcısı v1.0 | Yalnızca herkese açık arama sonuçları. "
    "Otomatik ilan kazıma veya satın alma işlemi yapılmaz."
)
st.caption("Telefon Avcısı v1.1 | Güvenli arama modu")
