# Semantic Search & Vector Database

## Project Information

**Nama Project:** Semantic Search Destinasi Wisata Indonesia

**Tema Dataset:** Destinasi wisata dan kuliner khas Indonesia

**Deskripsi Singkat:** Aplikasi pencarian destinasi wisata berdasarkan makna (*semantic similarity*), bukan kecocokan kata persis. User menulis query dengan bahasa natural, misalnya "pantai buat surfing dan lihat sunset", lalu aplikasi mengubah query menjadi embedding, mencarinya di vector database Qdrant, dan mengembalikan destinasi yang maknanya paling mirip beserta similarity score-nya. Project ini tidak menggunakan LLM; fokusnya di embedding, semantic similarity, vector database, dan retrieval.

## Dataset

### Jumlah Data

30 data.

### Kategori yang Digunakan

4 kategori:

| Kategori | Jumlah |
|---|---:|
| `alam` | 8 |
| `pantai` | 8 |
| `budaya-sejarah` | 7 |
| `kuliner` | 7 |

Setiap data di `data.py` memiliki `title` (nama destinasi), `text` (deskripsi 1–2 kalimat yang diubah menjadi embedding), dan `category`.

### Kenapa kalian memilih dataset tersebut?

Karena Indonesia punya destinasi yang sangat beragam dan tema ini gampang diuji dengan query bahasa sehari-hari. Orang yang mencari tempat liburan biasanya tidak mengetik nama tempatnya, tapi mendeskripsikan suasana yang diinginkan, misalnya "tempat sejuk buat healing" atau "kuliner pedas khas Sumatera". Itu persis kasus yang cocok untuk semantic search: kata-katanya beda dari dataset, tapi maknanya nyambung. Empat kategori yang cukup berbeda (alam, pantai, budaya-sejarah, kuliner) juga membuat hasil pencarian gampang dinilai relevan atau tidak.

## Tech Stack

- Python 3.12
- FastAPI + Uvicorn (backend API dan halaman demo `/ui`)
- SentenceTransformers dengan model `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` (embedding)
- Qdrant (`qdrant-client`, mode local persistent di folder `qdrant_data/`) sebagai vector database
- PyTorch CPU (backend untuk model embedding)
- Pydantic (validasi request body)

## Application Flow

```text
Dataset
   ↓
Embedding
   ↓
Vector
   ↓
Qdrant
```

```text
User Query
   ↓
Embedding
   ↓
Qdrant Search
   ↓
Top-K Results
```

**Penjelasan:** Saat indexing, semua deskripsi destinasi di `data.py` diambil teksnya, lalu model embedding mengubah tiap teks menjadi vector 384 dimensi — sederhananya, deretan angka yang mewakili makna teks tersebut. Vector itu disimpan ke Qdrant sebagai *point*, lengkap dengan payload berisi `title`, `text`, dan `category`, supaya hasil pencarian nanti bisa menampilkan info aslinya, bukan cuma angka.

Saat user melakukan pencarian, query user diubah menjadi vector dengan model yang sama persis. Karena modelnya sama, vector query dan vector dataset hidup di "ruang makna" yang sama, jadi bisa dibandingkan. Qdrant menghitung cosine similarity antara vector query dan semua vector di collection, lalu mengembalikan `top_k` data dengan score tertinggi. Semakin dekat score ke 1, semakin mirip maknanya.

Di aplikasi ini indexing juga berjalan otomatis saat server start jika collection masih kosong, jadi aplikasi langsung bisa dipakai search. Endpoint `POST /index` tetap disediakan untuk indexing manual, dan aman diulang karena collection dibuat ulang setiap kali indexing (tidak ada data dobel).

## Embedding Model

**Model yang digunakan:** `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`

**Menurut kalian, apa fungsi embedding model pada project ini?**

Embedding model adalah penerjemah teks menjadi angka yang membawa makna. Model ini dilatih supaya kalimat yang maknanya mirip menghasilkan vector yang berdekatan, walaupun kata-katanya berbeda dan bahasanya beda (model ini multilingual, mendukung bahasa Indonesia). Contohnya query "pantai buat surfing dan lihat sunset" tidak mengandung kata "selancar" atau "matahari terbenam", tapi vector-nya tetap dekat dengan deskripsi Pantai Kuta yang memakai kata-kata tersebut. Tanpa embedding, pencarian hanya bisa mencocokkan kata persis seperti keyword search biasa. Output model ini berupa vector 384 dimensi untuk setiap teks, dan ukuran itu yang dipakai sebagai `vector_size` collection Qdrant.

## Vector Database

**Apa fungsi Qdrant pada aplikasi kalian?**

Qdrant menyimpan semua vector hasil embedding dataset beserta payload-nya, lalu saat ada query, Qdrant yang bertugas mencari vector-vector yang paling mirip (nearest neighbor) dengan cepat menggunakan cosine similarity. Jadi aplikasi tidak perlu menghitung kemiripan ke semua data sendiri setiap ada pencarian; cukup kirim vector query ke Qdrant dan terima hasil top-k yang sudah terurut berdasarkan score. Di project ini Qdrant berjalan dalam mode local persistent (`QdrantClient(path="qdrant_data")`), jadi datanya tersimpan di folder `qdrant_data/` dan tetap ada setelah server dimatikan, tanpa perlu menjalankan server Qdrant terpisah.

**Apa saja data yang kalian simpan di payload?**

Setiap point di Qdrant menyimpan:

- `id` — nomor urut data (1–30)
- `vector` — embedding 384 dimensi dari teks deskripsi
- payload `title` — nama destinasi, misalnya "Pantai Kuta, Bali"
- payload `text` — deskripsi destinasi yang di-embedding
- payload `category` — kategori destinasi (`alam`, `pantai`, `budaya-sejarah`, `kuliner`)

Payload inilah yang dikembalikan ke user sebagai hasil pencarian, jadi user melihat nama, deskripsi, dan kategori destinasi, bukan hanya score.

## API Endpoint

| Method | Endpoint | Fungsi |
|---|---|---|
| GET | `/` | Info aplikasi, jumlah dataset, dan daftar endpoint |
| GET | `/health` | Cek status server, model, dan jumlah dokumen ter-index |
| POST | `/index` | Indexing dataset ke Qdrant (idempotent, aman diulang) |
| POST | `/search` | Semantic search dengan `query` dan `top_k` (1–20, default 3) |
| GET | `/ui` | Halaman demo sederhana untuk mencoba pencarian dari browser |
| GET | `/docs` | Dokumentasi interaktif FastAPI (Swagger UI) |

## Example Request

Request aktual yang digunakan saat testing:

```json
{
  "query": "pantai buat surfing dan lihat sunset",
  "top_k": 3
}
```

## Example Response

Response aktual dari aplikasi untuk request di atas:

```json
{
  "query": "pantai buat surfing dan lihat sunset",
  "top_k": 3,
  "results": [
    {
      "title": "Pantai Tanjung Aan, Lombok",
      "text": "Teluk berpasir putih berbentuk bulan sabit di Lombok Tengah dengan air laut jernih berwarna biru kehijauan dan ombak yang tenang. Bukit kecil di sisinya menjadi titik favorit untuk melihat matahari terbenam, sementara perahu nelayan bisa disewa menuju pantai-pantai tersembunyi di sekitarnya.",
      "category": "pantai",
      "score": 0.6835
    },
    {
      "title": "Tanjung Bira, Sulawesi Selatan",
      "text": "Pantai berpasir putih selembut bedak di ujung selatan Sulawesi dengan air laut gradasi biru yang jernih. Dari sini perahu menyeberang ke Pulau Liukang Loe untuk snorkeling, dan sore harinya matahari terbenam terlihat jelas di cakrawala laut lepas.",
      "category": "pantai",
      "score": 0.6589
    },
    {
      "title": "Pantai Kuta, Bali",
      "text": "Pantai berpasir putih paling terkenal di Bali dengan ombak yang bersahabat untuk belajar selancar. Menjelang sore kawasan ini ramai oleh wisatawan yang menunggu matahari terbenam, dikelilingi kafe, toko suvenir, dan kehidupan malam di sekitar Legian.",
      "category": "pantai",
      "score": 0.6412
    }
  ]
}
```

Perhatikan: query memakai kata "surfing" dan "sunset", sedangkan dataset memakai "selancar" dan "matahari terbenam". Hasilnya tetap pantai-pantai yang relevan karena yang dicocokkan adalah makna, bukan kata persis.

## Experiment 1 — Semantic Search

Lima query natural yang tidak menyalin kata-kata dari dataset. Untuk tiap query ditampilkan top result beserta dua hasil berikutnya sebagai konteks.

### Query 1

**Query:** `tempat liburan sejuk di pegunungan buat healing`

**Top Result:** Dataran Tinggi Dieng, Jawa Tengah (kategori `alam`)

**Similarity Score:** 0.546

Hasil berikutnya: Gunung Bromo (0.3986), Ngarai Sianok (0.3933).

**Menurut kalian apakah hasilnya relevan? Kenapa?** Relevan. Dieng memang dataran tinggi yang sejuk, berkabut, dan suasananya tenang jauh dari keramaian kota — persis gambaran "healing di pegunungan". Menariknya kata "healing" tidak ada di dataset sama sekali, tapi model tetap menangkap maksud suasana santai dan sejuknya. Score-nya tidak terlalu tinggi (0.546) karena query-nya pendek dan umum, tapi urutan hasilnya masuk akal, semuanya kategori alam pegunungan.

### Query 2

**Query:** `pantai buat surfing dan lihat sunset`

**Top Result:** Pantai Tanjung Aan, Lombok (kategori `pantai`)

**Similarity Score:** 0.6835

Hasil berikutnya: Tanjung Bira (0.6589), Pantai Kuta (0.6412).

**Menurut kalian apakah hasilnya relevan? Kenapa?** Relevan, ketiganya pantai dengan pemandangan matahari terbenam. Tapi ada catatan jujur: secara fakta, Kuta sebenarnya yang paling cocok untuk surfing karena deskripsinya menyebut ombak untuk belajar selancar, sedangkan Tanjung Aan ombaknya justru tenang. Model sepertinya lebih menangkap bagian "lihat sunset" dan suasana pantai secara umum daripada detail "surfing". Ini contoh bahwa semantic search menangkap makna keseluruhan kalimat, tapi detail spesifik bisa kalah oleh kemiripan suasana.

### Query 3

**Query:** `wisata sejarah kerajaan kuno di Jawa`

**Top Result:** Kota Tua Jakarta (kategori `budaya-sejarah`)

**Similarity Score:** 0.6934

Hasil berikutnya: Keraton Yogyakarta (0.6065), Istana Maimun, Medan (0.5813).

**Menurut kalian apakah hasilnya relevan? Kenapa?** Sebagian relevan. Semua hasil memang kategori budaya-sejarah, dan Keraton Yogyakarta di posisi kedua adalah jawaban yang paling tepat untuk "kerajaan di Jawa". Tapi top result-nya Kota Tua Jakarta yang sebenarnya peninggalan kolonial Belanda, bukan kerajaan kuno, dan Istana Maimun ada di Medan, bukan di Jawa. Model menangkap konsep "sejarah + bangunan tua + istana", tapi kurang peka pada detail lokasi "di Jawa" dan perbedaan kolonial vs kerajaan. Jadi kategorinya benar, detailnya belum tentu.

### Query 4

**Query:** `kuliner pedas khas Sumatera`

**Top Result:** Rendang, Padang (kategori `kuliner`)

**Similarity Score:** 0.75

Hasil berikutnya: Coto Makassar (0.6686), Pempek, Palembang (0.6491).

**Menurut kalian apakah hasilnya relevan? Kenapa?** Sangat relevan, ini hasil terbaik dari lima query dengan score tertinggi 0.75. Rendang memang kuliner pedas khas Sumatera Barat, dan Pempek dari Palembang (Sumatera Selatan) juga masuk tiga besar. Coto Makassar di posisi kedua sebenarnya dari Sulawesi, tapi sama-sama sup/masakan berbumbu kuat yang pedas, jadi secara makna kuliner dia dekat. Model berhasil menggabungkan tiga konsep sekaligus: makanan, pedas, dan Sumatera.

### Query 5

**Query:** `danau besar dengan pemandangan gunung`

**Top Result:** Ngarai Sianok, Bukittinggi (kategori `alam`)

**Similarity Score:** 0.5876

Hasil berikutnya: Pantai Tanjung Aan (0.5453), Air Terjun Tumpak Sewu (0.5283). Danau Toba yang sebenarnya paling tepat baru muncul di peringkat 5 dengan score 0.5213 (diuji dengan top_k=10).

**Menurut kalian apakah hasilnya relevan? Kenapa?** Kurang relevan, dan ini temuan menarik dari eksperimen ini. Secara manusia, jawaban yang benar jelas Danau Toba: danau vulkanik raksasa. Tapi model menaruh Ngarai Sianok di atas, kemungkinan karena deskripsinya menyebut "pemandangan ... dengan latar Gunung Singgalang" yang sangat mirip frasa "pemandangan gunung", sedangkan deskripsi Danau Toba lebih menekankan budaya Batak dan suasana tenang. Pelajarannya: kualitas deskripsi di dataset sangat memengaruhi hasil. Kalau deskripsi Danau Toba ditambah kalimat soal pemandangan pegunungan di sekelilingnya, kemungkinan besar peringkatnya naik.

## Experiment 2 — Top-K

**Query:** `snorkeling melihat terumbu karang dan ikan tropis`

### Top-K = 1

Actual Result:

| # | Title | Category | Score |
|---:|---|---|---:|
| 1 | Kepulauan Raja Ampat, Papua Barat | pantai | 0.6694 |

### Top-K = 3

Actual Result:

| # | Title | Category | Score |
|---:|---|---|---:|
| 1 | Kepulauan Raja Ampat, Papua Barat | pantai | 0.6694 |
| 2 | Pink Beach, Pulau Komodo | pantai | 0.6677 |
| 3 | Taman Laut Bunaken, Sulawesi Utara | pantai | 0.6443 |

### Top-K = 5

Actual Result:

| # | Title | Category | Score |
|---:|---|---|---:|
| 1 | Kepulauan Raja Ampat, Papua Barat | pantai | 0.6694 |
| 2 | Pink Beach, Pulau Komodo | pantai | 0.6677 |
| 3 | Taman Laut Bunaken, Sulawesi Utara | pantai | 0.6443 |
| 4 | Tanjung Bira, Sulawesi Selatan | pantai | 0.635 |
| 5 | Kepulauan Derawan, Kalimantan Timur | pantai | 0.5069 |

**Apa perubahan yang kalian lihat ketika nilai Top-K diperbesar?**

Hasil teratasnya tidak berubah sama sekali; top_k hanya menentukan berapa banyak hasil di bawahnya yang ikut ditampilkan. Score-nya menurun bertahap: tiga hasil pertama sangat berdekatan (0.6694, 0.6677, 0.6443) dan semuanya memang destinasi snorkeling/terumbu karang yang terkenal. Hasil ke-4 Tanjung Bira (0.635) masih relevan karena ada snorkeling di Pulau Liukang Loe. Hasil ke-5 Derawan score-nya turun cukup jauh ke 0.5069 dan deskripsinya lebih soal penyu dan danau ubur-ubur, jadi relevansinya mulai longgar.

**Apakah menambah Top-K selalu membuat hasil pencarian menjadi lebih baik?**

Tidak selalu. Top-k besar berguna kalau user ingin melihat banyak pilihan atau kalau jawaban terbaik belum tentu di peringkat pertama (seperti kasus Danau Toba di Experiment 1 yang baru muncul di peringkat 5). Tapi semakin besar top_k, semakin banyak hasil dengan score rendah yang relevansinya meragukan ikut tampil, sehingga user harus menyaring sendiri. Menurut saya top_k 3–5 adalah titik tengah yang enak untuk dataset sekecil ini: cukup memberi pilihan tanpa membanjiri user dengan hasil yang lemah. Di aplikasi nyata, biasanya top_k digabung dengan ambang batas score minimum supaya hasil yang terlalu tidak relevan tidak ditampilkan.

## Experiment 3 — Bad Retrieval

**Query:** `tempat wisata yang tidak ramai dan bukan pantai`

**Actual Results:**

| # | Title | Category | Score |
|---:|---|---|---:|
| 1 | Pantai Kuta, Bali | pantai | 0.5843 |
| 2 | Ngarai Sianok, Bukittinggi | alam | 0.475 |
| 3 | Kepulauan Derawan, Kalimantan Timur | pantai | 0.4676 |

**Similarity Score:** 0.5843 (top result)

**Kenapa menurut kalian hasil tersebut kurang relevan?**

Karena hasilnya justru kebalikan dari yang diminta. User secara eksplisit bilang "bukan pantai" dan "tidak ramai", tapi top result-nya Pantai Kuta — pantai paling ramai di Bali. Dua dari tiga hasil adalah pantai. Query ini sengaja memakai negasi, dan model gagal memahaminya.

**Menurut kalian apa yang mungkin menyebabkan hasil tersebut?**

Embedding model seperti ini pada dasarnya mengukur kemiripan topik, bukan logika. Kata "pantai" di query membuat vector query dekat dengan semua deskripsi pantai, dan kata "bukan" di depannya hampir tidak mengubah arah vector-nya. Hal yang sama terjadi pada "tidak ramai": deskripsi Kuta yang menyebut "ramai oleh wisatawan" justru jadi mirip karena sama-sama membahas keramaian. Jadi semantic search lemah dalam menangani negasi dan pengecualian; untuk kebutuhan seperti itu biasanya perlu filter metadata (misalnya filter category != pantai di Qdrant) atau reranking, bukan mengandalkan embedding saja.

Sebagai pembanding, saya juga mencoba query di luar domain `cara memperbaiki motor mogok`. Hasilnya Sate Madura (0.0923), Kota Tua Jakarta (0.0719), Kawah Ijen (0.0643) — jelas tidak relevan, tapi score-nya sangat rendah mendekati 0. Itu menunjukkan sistem sebenarnya "tahu" tidak ada yang mirip, hanya saja Qdrant tetap mengembalikan tetangga terdekat apa pun itu. Karena itu score bisa dipakai sebagai sinyal: hasil dengan score di bawah ambang tertentu sebaiknya dianggap tidak ditemukan.

## Cara Menjalankan

```bash
git clone https://github.com/fizzxyz/tugas-semantic-search.git
cd tugas-semantic-search

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt
```

Catatan: `requirements.txt` hasil `pip freeze` berisi `torch==2.16.0+cpu`, yaitu build PyTorch khusus CPU. Baris `--extra-index-url https://download.pytorch.org/whl/cpu` sudah ditambahkan di bagian atas file supaya pip bisa menemukannya dan tidak mengunduh versi CUDA yang jauh lebih besar.

Jalankan server:

```bash
fastapi dev main.py
# atau
uvicorn main:app --reload
```

Lalu buka:

- http://127.0.0.1:8000/docs — dokumentasi dan testing endpoint
- http://127.0.0.1:8000/ui — halaman demo pencarian

Saat pertama kali dijalankan, model embedding akan diunduh dari HuggingFace (sekitar 470 MB) dan dataset otomatis di-index ke Qdrant. Pencarian pertama bisa terasa lebih lama karena model dimuat ke memori; berikutnya cepat. Untuk indexing manual:

```bash
curl -X POST http://127.0.0.1:8000/index
curl -X POST http://127.0.0.1:8000/search \
  -H "Content-Type: application/json" \
  -d '{"query": "pantai buat surfing dan lihat sunset", "top_k": 3}'
```

Script `experiment.py` menjalankan ulang ketiga eksperimen di README ini terhadap server yang sedang aktif (port 8001 di script tersebut, sesuaikan bila perlu) dan menyimpan hasilnya ke `experiment_results.json`.

## Personal Reflection

1. **Sebelum mengerjakan tugas ini, bagaimana kalian membayangkan sebuah search engine bekerja? Apakah ada perbedaan setelah mempelajari semantic search?**

   Sebelumnya saya membayangkan search engine bekerja seperti fitur "find" di dokumen: mencocokkan kata yang diketik dengan kata yang ada di data, lalu mengurutkan dari yang paling banyak kata cocoknya. Setelah mengerjakan project ini, saya paham ada cara lain yang sama sekali berbeda: teks diubah menjadi vector yang mewakili makna, lalu yang dibandingkan adalah kedekatan makna, bukan kesamaan huruf. Bedanya terasa sekali saat query "surfing dan sunset" bisa menemukan deskripsi berbahasa Indonesia "selancar" dan "matahari terbenam" tanpa satu pun kata yang sama.

2. **Menurut kalian apa perbedaan terbesar antara keyword search dan semantic search?**

   Keyword search mencari kata yang sama persis, semantic search mencari makna yang mirip. Keyword search unggul untuk hal yang harus persis, misalnya nama tempat, kode, atau istilah teknis, dan hasilnya gampang diprediksi. Semantic search unggul saat user tidak tahu istilah yang tepat atau mendeskripsikan kebutuhan dengan bahasa sendiri, tapi hasilnya berupa peringkat kemiripan yang tidak selalu sempurna — seperti yang terlihat di query danau dan query negasi pada eksperimen saya. Keduanya saling melengkapi, bukan saling menggantikan.

3. **Menurut kalian apa fungsi embedding di dalam semantic search?**

   Embedding adalah jembatan antara bahasa manusia dan matematika. Ia mengubah teks menjadi deretan angka (di project ini 384 dimensi) sedemikian rupa sehingga teks yang maknanya mirip punya angka yang berdekatan. Tanpa embedding, komputer hanya melihat teks sebagai rangkaian karakter dan tidak punya cara mengukur "kemiripan makna". Dengan embedding, kemiripan bisa dihitung, misalnya dengan cosine similarity, dan pencarian berubah dari mencocokkan kata menjadi mencari tetangga terdekat di ruang vector.

4. **Kenapa embedding tidak cukup hanya disimpan di list Python jika jumlah data menjadi sangat banyak?**

   Untuk 30 data, list Python memang cukup dan menghitung cosine similarity satu per satu masih cepat. Tapi kalau datanya jutaan, setiap query harus membandingkan vector query ke semua data, yang lambat dan boros memori, apalagi kalau banyak user mencari bersamaan. Vector database seperti Qdrant memakai struktur index khusus (misalnya HNSW) supaya pencarian tetangga terdekat bisa dilakukan jauh lebih cepat tanpa memeriksa semua data, plus menyediakan penyimpanan persisten, filter metadata, dan pengelolaan data yang rapi. Jadi masalahnya bukan bisa atau tidak, tapi skala dan kecepatan.

5. **Bagian project mana yang paling sulit kalian pahami?**

   Bagian yang paling sulit adalah memahami kenapa hasil pencarian kadang tidak sesuai harapan padahal kodenya benar. Awalnya saya mengira kalau top result-nya aneh berarti ada bug, ternyata memang sifat embedding-nya: ia menangkap kemiripan topik dan suasana, lemah di negasi dan detail lokasi, dan sangat dipengaruhi cara deskripsi dataset ditulis. Kasus Danau Toba yang kalah dari Ngarai Sianok mengajarkan saya bahwa kualitas teks dataset sama pentingnya dengan kode pencariannya.

6. **Bagian kode mana yang paling banyak dibantu oleh AI?**

   Bagian yang paling banyak dibantu AI adalah penulisan kode aplikasi secara keseluruhan: struktur FastAPI, integrasi SentenceTransformers dan Qdrant, halaman demo `/ui`, dan penyusunan dataset 30 destinasi beserta deskripsinya. Saya juga dibantu menyusun script eksperimen dan draf README ini.

7. **Jelaskan dengan bahasa kalian sendiri bagaimana bagian kode tersebut bekerja.**

   Alurnya begini: saat server start, aplikasi memuat model embedding dan memeriksa apakah collection Qdrant sudah berisi data; kalau kosong, dataset di `data.py` diubah menjadi embedding lalu disimpan sebagai point berisi vector dan payload. Ketika ada request `POST /search`, query user diubah menjadi vector dengan model yang sama, vector itu dikirim ke Qdrant untuk dicari tetangga terdekatnya sebanyak `top_k`, lalu payload dari hasil-hasil tersebut (nama, deskripsi, kategori) dikembalikan sebagai JSON beserta score kemiripannya. Model dan client Qdrant di-load sekali saja secara lazy supaya tidak dimuat ulang di setiap request.

8. **Menurut kalian, aplikasi semantic search yang kalian buat bisa dikembangkan menjadi aplikasi apa jika project ini dilanjutkan?**

   Paling natural dikembangkan menjadi fitur rekomendasi destinasi di aplikasi travel: user menulis suasana liburan yang diinginkan dengan bahasa bebas, lalu sistem merekomendasikan destinasi, hotel, atau paket wisata yang cocok. Datasetnya bisa diperbesar dari data destinasi sungguhan, ditambah filter kategori/lokasi/harga memakai payload Qdrant, dan digabung dengan LLM untuk menjelaskan kenapa destinasi itu direkomendasikan (pola RAG). Selain travel, pola yang sama bisa dipakai untuk pencarian produk, dokumen, atau FAQ berdasarkan makna.

## AI Usage

**AI tools yang digunakan:** Muse (Meta AI assistant).

**AI digunakan untuk membantu bagian apa?**

AI membantu menulis kode `main.py` (FastAPI, embedding, integrasi Qdrant, halaman demo), menyusun dataset 30 destinasi wisata di `data.py`, membuat script eksperimen, menjalankan pengujian, dan menyusun draf README termasuk analisis hasil eksperimen.

**Bagian apa yang kalian ubah atau tentukan sendiri setelah mendapatkan hasil dari AI?**

Saya menentukan arah tema datasetnya (destinasi wisata Indonesia) dan memeriksa hasil aplikasi dengan menjalankan dan mencobanya sendiri lewat halaman demo dan endpoint `/docs`, termasuk melihat actual output dari ketiga eksperimen. Bagian Personal Reflection di README ini adalah draf yang perlu saya baca dan sesuaikan lagi dengan pengalaman serta kata-kata saya sendiri sebelum dikumpulkan.

## Checklist

- [x] Project dapat dijalankan
- [x] FastAPI dapat dibuka melalui `/docs`
- [x] SentenceTransformer berhasil digunakan (model `paraphrase-multilingual-MiniLM-L12-v2`, vector 384 dimensi)
- [x] Qdrant berhasil digunakan (local persistent, cosine similarity)
- [x] Dataset minimal 20 data (30 data)
- [x] Dataset minimal memiliki 3 kategori (4 kategori)
- [x] Dataset berhasil di-index ke Qdrant
- [x] Semantic Search berhasil berjalan
- [x] Search result menampilkan similarity score
- [x] `top_k` dapat diubah (1–20)
- [x] 5 query berbeda sudah diuji (Experiment 1)
- [x] Top-K 1 sudah diuji
- [x] Top-K 3 sudah diuji
- [x] Top-K 5 sudah diuji
- [x] Minimal 1 Bad Retrieval ditemukan (query negasi)
- [x] README sudah diisi
- [x] Personal Reflection sudah dijawab (draf, akan disesuaikan sendiri)
- [x] AI Usage sudah dijelaskan
- [x] `requirements.txt` tersedia
- [x] Project sudah di-push ke GitHub
- [x] Link repository GitHub sudah siap dikumpulkan
