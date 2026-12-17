"""Script eksperimen untuk README (jalankan saat server aktif di port 8001).

Menjalankan:
- Experiment 1: 5 query semantic search berbeda
- Experiment 2: query yang sama dengan top_k 1, 3, 5
- Experiment 3: bad retrieval (query negasi / di luar domain)

Hasil aktual dicetak dan disimpan ke experiment_results.json.
"""

import json

import requests

BASE = "http://127.0.0.1:8001"

EXPERIMENT_1_QUERIES = [
    "tempat liburan sejuk di pegunungan buat healing",
    "pantai buat surfing dan lihat sunset",
    "wisata sejarah kerajaan kuno di Jawa",
    "kuliner pedas khas Sumatera",
    "danau besar dengan pemandangan gunung",
]

TOPK_QUERY = "snorkeling melihat terumbu karang dan ikan tropis"

BAD_QUERIES = [
    "tempat wisata yang tidak ramai dan bukan pantai",
    "cara memperbaiki motor mogok",
    "wisata salju di Indonesia",
]


def search(query: str, top_k: int = 3) -> dict:
    resp = requests.post(f"{BASE}/search", json={"query": query, "top_k": top_k},
                         timeout=120)
    resp.raise_for_status()
    return resp.json()


def show(data: dict) -> None:
    print(f"\nQuery: {data['query']} (top_k={data['top_k']})")
    for i, r in enumerate(data["results"], 1):
        print(f"  {i}. [{r['category']}] {r['title']} — score {r['score']}")


def main() -> None:
    print("POST /index:", requests.post(f"{BASE}/index", timeout=300).json())

    results = {"experiment_1": [], "experiment_2": {}, "experiment_3": []}

    print("\n=== Experiment 1: Semantic Search ===")
    for q in EXPERIMENT_1_QUERIES:
        data = search(q, top_k=3)
        show(data)
        results["experiment_1"].append(data)

    print("\n=== Experiment 2: Top-K ===")
    for k in (1, 3, 5):
        data = search(TOPK_QUERY, top_k=k)
        show(data)
        results["experiment_2"][str(k)] = data

    print("\n=== Experiment 3: Bad Retrieval ===")
    for q in BAD_QUERIES:
        data = search(q, top_k=3)
        show(data)
        results["experiment_3"].append(data)

    with open("experiment_results.json", "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print("\nHasil disimpan ke experiment_results.json")


if __name__ == "__main__":
    main()
