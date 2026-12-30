from flask import Flask, jsonify, request
from recommender import matrix as ratings, recommend, users_list
from content_recommender import df as movies, recommend as by_content
from cluster import clusters as build_clusters, elbow as build_elbow, fit_articles
from search import compare as compare_search, elastic_ready
from classifier import FILES as CLASSIFY_FILES, classify as classify_text, reports as classify_reports
from compare_lab9 import experiment as deep_experiment, predict as deep_predict
from compare import (
    EPS,
    MIN_SAMPLES,
    articles as dbscan_articles,
    assign_near_core,
    compare,
    dbscan,
)
from search_engine import (
    by_id as search_by_id,
    documents as search_documents,
    index as search_index,
    search as bm25_search,
    suggest as bm25_suggest,
)

SEARCH_CATEGORIES = {doc["source"].casefold() for doc in search_documents}

articles, vectorizer, matrix, model = fit_articles()
CLUSTERS = build_clusters(articles, vectorizer, model)
ELBOW = build_elbow(matrix)

app = Flask(__name__)

PRODUCTS = [
    {"id": 1, "nazwa": "Klawiatura mechaniczna", "kategoria": "akcesoria",
     "cena": 349.99, "opis": "Przełączniki hot-swap, podświetlenie RGB"},
    {"id": 2, "nazwa": "Mysz bezprzewodowa", "kategoria": "akcesoria",
     "cena": 129.00, "opis": "Ciche przyciski, 4000 DPI"},
    {"id": 3, "nazwa": "Monitor 27 cali", "kategoria": "monitory",
     "cena": 1099.00, "opis": "Matryca IPS, 144 Hz"},
    {"id": 4, "nazwa": "Słuchawki nauszne", "kategoria": "audio",
     "cena": 449.00, "opis": "ANC, 40 h pracy na baterii"},
    {"id": 5, "nazwa": "Hub USB-C", "kategoria": "akcesoria",
     "cena": 199.00, "opis": "HDMI, 3x USB-A, czytnik SD"},
]

@app.get("/api/health")
def health():
    return jsonify({
        "status": "ok",
        "movies": len(movies),
        "users": len(ratings),
        "articles": len(search_documents),
        "services": ["content", "collaborative", "search", "feedback"],
    })

@app.route("/api/products")
def products():
    # Pobranie parametru max_price z zapytania HTTP
    max_price = request.args.get("max_price", type=float)

    if max_price is not None:
        # Zwrócenie tylko tych produktów, które są tańsze lub w tej samej cenie
        filtered_products = [p for p in PRODUCTS if p["cena"] <= max_price]
        return jsonify(filtered_products)

    return jsonify(PRODUCTS)

@app.route("/api/products/<int:product_id>")
def get_product(product_id):
    # Szuka produktu w liście PRODUCTS
    product = next((p for p in PRODUCTS if p["id"] == product_id), None)

    if product is None:
        # Zwraca błąd 404 i JSON, jeśli nie znaleziono
        return jsonify({"error": "Produkt nie zostal znaleziony"}), 404

    return jsonify(product)

@app.route("/api/products", methods=["POST"])
def add_product():
    data = request.get_json()

    # Prosta walidacja czy w przesłanym JSON-ie są wymagane pola
    if not data or not "nazwa" in data or not "cena" in data:
        return jsonify({"error": "Brak wymaganych danych (nazwa, cena)"}), 400

    # Wyliczanie nowego ID (najwyższe dotychczasowe + 1)
    new_id = max((p["id"] for p in PRODUCTS), default=0) + 1

    new_product = {
        "id": new_id,
        "nazwa": data["nazwa"],
        "kategoria": data.get("kategoria", "inne"),
        "cena": data["cena"],
        "opis": data.get("opis", "")
    }

    PRODUCTS.append(new_product)
    # Zwracamy dodany produkt i kod 201 Created
    return jsonify(new_product), 201

@app.route("/api/recommend")
def api_recommend():
    # Pobieramy nazwę użytkownika oraz parametry
    user = request.args.get("user")
    top_n = request.args.get("top_n", default=5, type=int)

    # Wyłuskujemy 'k' (ilość sąsiadów)
    k = request.args.get("k", default=3, type=int)

    # Brak podanego użytkownika w parametrze to błąd HTTP 400
    if not user:
        return jsonify({"error": "Brak parametru user"}), 400

    # Walidacja limitów wyzwania: top_n od 1 do 10, k od 1 do 11
    if not (1 <= top_n <= 10):
        top_n = 5
    if not (1 <= k <= 11):
        k = 3

    # Uruchomienie nowej logiki collaborative filtering
    results = recommend(user, top_n, k)

    # Jeżeli zwróci None (czyli nie było takiego usera w pliku CSV), błąd HTTP 404
    if results is None:
        return jsonify({"error": "Uzytkownik nie znaleziony w bazie", "known_users": users_list}), 404

    # Zwracamy spakowany wynik (tytuł, przewidywana ocena i dla kogo z sąsiadów)
    return jsonify(results)

@app.route("/api/users")
def api_users():
    return jsonify(users_list)

@app.route("/api/clusters")
def api_clusters():
    return jsonify(CLUSTERS)

@app.route("/api/clusters/<int:cluster_id>")
def api_cluster(cluster_id):
    group = next((c for c in CLUSTERS if c["cluster_id"] == cluster_id), None)
    if group is None:
        return jsonify({"error": f"Klaster {cluster_id} nie istnieje"}), 404
    return jsonify(group)

@app.route("/api/elbow")
def api_elbow():
    return jsonify(ELBOW)

@app.get("/api/compare")
def api_compare():
    return jsonify({"eps": EPS, "min_samples": MIN_SAMPLES, "results": compare()})

@app.get("/api/noise")
def api_noise():
    return jsonify([
        {"id": int(article["id"]), "title": article["title"]}
        for article, label in zip(dbscan_articles, dbscan.labels_)
        if label == -1
    ])

@app.post("/api/cluster/assign")
def api_assign():
    body = request.get_json(silent=True)
    text = body.get("text", "") if isinstance(body, dict) else ""
    if not isinstance(text, str) or not text.strip():
        return jsonify({"error": "podaj niepusty tekst w polu text"}), 400
    if len(text) > 4000:
        return jsonify({"error": "tekst jest za długi (maks. 4000 znaków)"}), 413
    return jsonify(assign_near_core(text))

@app.get("/api/search")
def api_search():
    query = request.args.get("q", "").strip()
    if not query or len(query) > 200:
        return jsonify({"error": "podaj q (1-200 znaków)"}), 400

    raw_limit = request.args.get("top_n")
    if raw_limit is None:
        raw_limit = request.args.get("top_k", "10")
    try:
        top_k = int(raw_limit)
    except ValueError:
        return jsonify({"error": "top_n/top_k musi być liczbą całkowitą od 1 do 10"}), 400
    if not (1 <= top_k <= 10):
        return jsonify({"error": "top_n/top_k musi być od 1 do 10"}), 400

    category = request.args.get("category")
    if category is not None:
        category = category.strip()
        if category and category.casefold() not in SEARCH_CATEGORIES:
            return jsonify({"error": f"nieznana kategoria: {category}"}), 400
        if not category:
            category = None

    results = bm25_search(query, top_k=top_k, category=category)
    return jsonify({
        "query": query,
        "count": len(results),
        "results": results,
        "suggestions": bm25_suggest(query),
    })

@app.get("/api/index/<term>")
def api_index(term):
    key = term.strip().lower()
    if not key:
        return jsonify({"error": "podaj hasło"}), 400
    posting = search_index.get(key, {})
    return jsonify({
        "term": key,
        "df": len(posting),
        "postings": [
            {"id": doc_id, "tf": tf, "title": search_by_id[doc_id]["title"]}
            for doc_id, tf in sorted(posting.items())
        ],
    })

@app.get("/api/status")
def api_status():
    return jsonify({
        "elastic": elastic_ready(),
        "semantic": "model ładowany przy pierwszym zapytaniu",
    })

@app.get("/api/search/compare")
def api_search_compare():
    query = request.args.get("q", "").strip()
    if not query or len(query) > 200:
        return jsonify({"error": "q musi mieć od 1 do 200 znaków"}), 400
    try:
        top_k = int(request.args.get("top_k", "5"))
    except ValueError:
        return jsonify({"error": "top_k musi być liczbą"}), 400
    if not 1 <= top_k <= 10:
        return jsonify({"error": "top_k musi być od 1 do 10"}), 400
    fuzzy = request.args.get("fuzzy", "0")
    if fuzzy not in ("0", "1"):
        return jsonify({"error": "fuzzy musi być 0 albo 1"}), 400
    try:
        return jsonify(compare_search(query, top_k, fuzzy == "1"))
    except ConnectionError as error:
        return jsonify({"error": str(error)}), 503

@app.get("/api/metrics")
def api_metrics():
    return jsonify(classify_reports)

@app.post("/api/classify/<task>")
def api_classify(task):
    if task not in CLASSIFY_FILES:
        return jsonify({"error": "nieznane zadanie", "tasks": sorted(CLASSIFY_FILES)}), 404
    body = request.get_json(silent=True)
    text = body.get("text", "") if isinstance(body, dict) else ""
    if not isinstance(text, str) or not text.strip():
        return jsonify({"error": "podaj niepusty tekst w polu text"}), 400
    if len(text) > 4000:
        return jsonify({"error": "tekst jest za długi (maks. 4000 znaków)"}), 413
    return jsonify(classify_text(task, text))

@app.get("/api/metrics/deep")
def api_deep_metrics():
    return jsonify({
        "labels": ["negative", "neutral", "positive"],
        "reports": deep_experiment()["reports"],
        "note": "54 sztuczne opinie; powtarzalne końcówki usunięte; test 14 tekstów",
    })

@app.post("/api/predict")
@app.post("/api/classify/deep")
def api_predict():
    body = request.get_json(silent=True)
    text = body.get("text", "") if isinstance(body, dict) else ""
    if not isinstance(text, str) or not text.strip():
        return jsonify({"error": "podaj niepusty tekst w polu text"}), 400
    if len(text) > 4000:
        return jsonify({"error": "tekst jest za długi (maks. 4000 znaków)"}), 413
    return jsonify({"text": text, "predictions": deep_predict(text)})

def parse_top_n():
    try:
        count = int(request.args.get("top_n", "5"))
    except ValueError:
        return None
    return count if 1 <= count <= 10 else None


@app.get("/api/catalog")
def catalog():
    return jsonify({
        "movies": sorted(movies["title"].tolist()),
        "users": sorted(ratings.index.tolist()),
    })


@app.get("/api/recommend/content")
def content_recommend():
    title = request.args.get("title", "").strip()
    genre = request.args.get("genre", "").strip() or None
    count = parse_top_n()
    if not title or count is None:
        return jsonify({"error": "podaj title i top_n od 1 do 10"}), 400
    result = by_content(title, top_n=count, genre=genre)
    if result is None:
        return jsonify({"error": "nie znam takiego filmu"}), 404
    return jsonify({"query": title, "results": result})


@app.get("/api/recommend/collaborative")
def collaborative_recommend():
    user = request.args.get("user", "").strip()
    count = parse_top_n()
    if not user or count is None:
        return jsonify({"error": "podaj user i top_n od 1 do 10"}), 400
    result = recommend(user, top_n=count)
    if result is None:
        return jsonify({"error": "nie znam takiego użytkownika"}), 404
    return jsonify({"query": user, "results": result})


@app.post("/api/feedback")
def feedback():
    body = request.get_json(silent=True)
    text = body.get("text", "") if isinstance(body, dict) else ""
    if not isinstance(text, str) or not text.strip():
        return jsonify({"error": "podaj niepusty tekst w polu text"}), 400
    if len(text) > 4000:
        return jsonify({"error": "tekst jest za długi (maks. 4000 znaków)"}), 413
    return jsonify(classify_text("sentiment", text))

if __name__ == "__main__":
    app.run(debug=True)