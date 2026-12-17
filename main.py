"""Semantic Search & Vector Database — Destinasi Wisata Indonesia.

Flow indexing:
    Dataset (data.py) -> Embedding Model -> Vector -> Qdrant

Flow pencarian:
    User Query -> Embedding Model -> Query Vector -> Qdrant -> Top-K Results

Embedding model : sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2
Vector database : Qdrant (local persistent, folder qdrant_data/)
Distance metric : Cosine similarity
"""

import threading
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams
from sentence_transformers import SentenceTransformer

from data import documents

MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
COLLECTION_NAME = "destinasi_wisata"
QDRANT_PATH = "qdrant_data"

# Model dan client di-load secara lazy (sekali saja) agar import aplikasi
# tetap ringan dan endpoint /health bisa menjawab sebelum model siap.
_model: SentenceTransformer | None = None
_client: QdrantClient | None = None
_lock = threading.Lock()


def get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        with _lock:
            if _model is None:
                _model = SentenceTransformer(MODEL_NAME)
    return _model


def get_client() -> QdrantClient:
    global _client
    if _client is None:
        with _lock:
            if _client is None:
                _client = QdrantClient(path=QDRANT_PATH)
    return _client


def collection_count() -> int:
    """Jumlah point di collection, 0 jika collection belum ada."""
    client = get_client()
    if not client.collection_exists(COLLECTION_NAME):
        return 0
    return client.count(COLLECTION_NAME, exact=True).count


def index_dataset() -> int:
    """Ubah seluruh dataset menjadi embedding lalu simpan ke Qdrant.

    Idempotent: collection dibuat ulang setiap kali fungsi ini dipanggil,
    jadi aman dijalankan berkali-kali tanpa data dobel.
    """
    model = get_model()
    client = get_client()

    texts = [doc["text"] for doc in documents]
    embeddings = model.encode(texts, normalize_embeddings=True)
    vector_size = embeddings.shape[1]  # 384 untuk model ini

    if client.collection_exists(COLLECTION_NAME):
        client.delete_collection(COLLECTION_NAME)
    client.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE),
    )

    points = [
        PointStruct(
            id=i + 1,
            vector=embedding.tolist(),
            payload={
                "title": doc["title"],
                "text": doc["text"],
                "category": doc["category"],
            },
        )
        for i, (doc, embedding) in enumerate(zip(documents, embeddings))
    ]
    client.upsert(collection_name=COLLECTION_NAME, points=points)
    return len(points)


def ensure_indexed() -> None:
    """Index dataset otomatis jika collection masih kosong."""
    if collection_count() == 0:
        index_dataset()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Auto-index di background saat startup supaya aplikasi langsung bisa
    # dipakai search, tanpa memblokir server saat model pertama kali di-load.
    def _warmup():
        try:
            ensure_indexed()
        except Exception as exc:  # jangan sampai server gagal start
            print(f"[startup] auto-index gagal: {exc}")

    threading.Thread(target=_warmup, daemon=True).start()
    yield


app = FastAPI(
    title="Semantic Search Destinasi Wisata Indonesia",
    description=(
        "Pencarian destinasi wisata berdasarkan makna (semantic similarity) "
        "menggunakan SentenceTransformers dan Qdrant."
    ),
    lifespan=lifespan,
)


class SearchRequest(BaseModel):
    query: str = Field(..., min_length=3, max_length=500,
                       examples=["pantai buat surfing dan lihat sunset"])
    top_k: int = Field(default=3, ge=1, le=20, examples=[3])


@app.get("/")
def home():
    return {
        "message": "Semantic Search Destinasi Wisata Indonesia",
        "model": MODEL_NAME,
        "dataset_size": len(documents),
        "categories": sorted({doc["category"] for doc in documents}),
        "endpoints": {
            "health": "GET /health",
            "index": "POST /index",
            "search": "POST /search",
            "ui": "GET /ui",
            "docs": "GET /docs",
        },
    }


@app.get("/health")
def health():
    try:
        indexed = collection_count()
    except Exception:
        indexed = 0
    return {
        "status": "OK",
        "model": MODEL_NAME,
        "model_loaded": _model is not None,
        "indexed_documents": indexed,
    }


@app.post("/index")
def index():
    """Indexing dataset ke Qdrant (aman diulang / idempotent)."""
    try:
        total = index_dataset()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Indexing gagal: {exc}")
    return {
        "message": "Dataset berhasil di-index ke Qdrant",
        "collection": COLLECTION_NAME,
        "indexed_documents": total,
    }


@app.post("/search")
def search(request: SearchRequest):
    """Semantic search: query -> embedding -> Qdrant -> top-k hasil."""
    try:
        ensure_indexed()
        model = get_model()
        client = get_client()
        query_vector = model.encode(
            request.query, normalize_embeddings=True
        ).tolist()
        response = client.query_points(
            collection_name=COLLECTION_NAME,
            query=query_vector,
            limit=request.top_k,
            with_payload=True,
        )
        results = [
            {
                "title": point.payload.get("title"),
                "text": point.payload.get("text"),
                "category": point.payload.get("category"),
                "score": round(point.score, 4),
            }
            for point in response.points
        ]
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Search gagal: {exc}")
    return {"query": request.query, "top_k": request.top_k, "results": results}


UI_HTML = """<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Semantic Search Wisata Indonesia</title>
<style>
  body { font-family: system-ui, sans-serif; margin: 0; background: #f6f7f9; color: #1c2333; }
  .wrap { max-width: 760px; margin: 0 auto; padding: 32px 16px 64px; }
  h1 { font-size: 26px; margin-bottom: 4px; }
  p.sub { color: #5b6478; margin-top: 0; }
  .card { background: #fff; border: 1px solid #e3e6ee; border-radius: 14px; padding: 18px; margin-top: 16px; }
  label { font-size: 13px; font-weight: 600; display: block; margin-bottom: 6px; }
  input[type=text] { width: 100%; box-sizing: border-box; padding: 12px; border: 1px solid #ccd2e0; border-radius: 10px; font-size: 15px; }
  .row { display: flex; gap: 10px; margin-top: 12px; flex-wrap: wrap; align-items: end; }
  select { padding: 11px; border: 1px solid #ccd2e0; border-radius: 10px; }
  button { padding: 11px 18px; border: 0; border-radius: 10px; background: #2563eb; color: #fff; font-weight: 600; cursor: pointer; }
  button.secondary { background: #e8ecf5; color: #1c2333; }
  button:disabled { opacity: .55; cursor: wait; }
  .examples button { background: #eef2ff; color: #25407c; font-weight: 500; padding: 7px 12px; font-size: 13px; }
  .result { border-top: 1px solid #edf0f6; padding: 14px 0; }
  .result:first-child { border-top: 0; }
  .title { font-weight: 700; }
  .badge { display: inline-block; font-size: 11px; font-weight: 700; padding: 2px 8px; border-radius: 999px; background: #e0eaff; color: #25407c; margin-left: 8px; vertical-align: 2px; }
  .score { float: right; font-variant-numeric: tabular-nums; color: #2563eb; font-weight: 700; }
  .text { color: #3d465c; margin-top: 6px; line-height: 1.55; font-size: 14px; }
  .bar { height: 6px; background: #edf0f6; border-radius: 999px; margin-top: 8px; overflow: hidden; }
  .bar > div { height: 100%; background: #2563eb; }
  #status { color: #5b6478; font-size: 13px; margin-top: 10px; min-height: 18px; }
</style>
</head>
<body>
<div class="wrap">
  <h1>Semantic Search Wisata Indonesia</h1>
  <p class="sub">Cari destinasi berdasarkan makna, bukan kata persis. Dataset 30 destinasi: alam, pantai, budaya-sejarah, kuliner.</p>

  <div class="card">
    <label for="query">Query pencarian</label>
    <input id="query" type="text" placeholder="mis. pantai buat surfing dan lihat sunset"
           value="pantai buat surfing dan lihat sunset">
    <div class="row">
      <div>
        <label for="topk">Top-K</label>
        <select id="topk">
          <option>1</option><option selected>3</option><option>5</option><option>10</option>
        </select>
      </div>
      <button id="searchBtn" onclick="doSearch()">Cari</button>
      <button class="secondary" id="indexBtn" onclick="doIndex()">Index Ulang Dataset</button>
    </div>
    <div class="row examples">
      <button onclick="setQuery('tempat liburan sejuk di pegunungan buat healing')">pegunungan sejuk</button>
      <button onclick="setQuery('wisata sejarah kerajaan kuno di Jawa')">sejarah kerajaan Jawa</button>
      <button onclick="setQuery('kuliner pedas khas Sumatera')">kuliner pedas Sumatera</button>
      <button onclick="setQuery('danau besar dengan pemandangan gunung')">danau &amp; gunung</button>
    </div>
    <div id="status"></div>
  </div>

  <div class="card" id="resultsCard" style="display:none">
    <div id="results"></div>
  </div>
</div>
<script>
const statusEl = document.getElementById('status');
function setQuery(q) { document.getElementById('query').value = q; doSearch(); }
async function doIndex() {
  const btn = document.getElementById('indexBtn');
  btn.disabled = true; statusEl.textContent = 'Meng-index dataset ke Qdrant...';
  try {
    const r = await fetch('/index', { method: 'POST' });
    const data = await r.json();
    statusEl.textContent = r.ok
      ? `Berhasil: ${data.indexed_documents} dokumen ter-index ke collection "${data.collection}".`
      : 'Gagal index: ' + JSON.stringify(data);
  } catch (e) { statusEl.textContent = 'Error: ' + e; }
  btn.disabled = false;
}
async function doSearch() {
  const query = document.getElementById('query').value.trim();
  const top_k = parseInt(document.getElementById('topk').value, 10);
  const btn = document.getElementById('searchBtn');
  if (!query) { statusEl.textContent = 'Query tidak boleh kosong.'; return; }
  btn.disabled = true; statusEl.textContent = 'Mencari... (pencarian pertama bisa agak lama saat model dimuat)';
  try {
    const r = await fetch('/search', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ query, top_k })
    });
    const data = await r.json();
    if (!r.ok) { statusEl.textContent = 'Gagal: ' + JSON.stringify(data); btn.disabled = false; return; }
    statusEl.textContent = `Query: "${data.query}" — top_k=${data.top_k}`;
    document.getElementById('results').innerHTML = data.results.map((x, i) => `
      <div class="result">
        <span class="score">${x.score.toFixed(4)}</span>
        <span class="title">${i + 1}. ${x.title ?? ''}</span><span class="badge">${x.category}</span>
        <div class="text">${x.text}</div>
        <div class="bar"><div style="width:${Math.max(0, Math.min(100, x.score * 100))}%"></div></div>
      </div>`).join('');
    document.getElementById('resultsCard').style.display = 'block';
  } catch (e) { statusEl.textContent = 'Error: ' + e; }
  btn.disabled = false;
}
document.getElementById('query').addEventListener('keydown', e => { if (e.key === 'Enter') doSearch(); });
</script>
</body>
</html>
"""


@app.get("/ui", response_class=HTMLResponse)
def ui():
    return UI_HTML
