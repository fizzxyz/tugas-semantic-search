"""Dataset destinasi wisata Indonesia untuk semantic search.

Setiap data memiliki:
- title    : nama destinasi / pengalaman wisata
- text     : deskripsi yang diubah menjadi embedding
- category : alam | pantai | budaya-sejarah | kuliner
"""

documents = [
    # ---------------- Alam (8) ----------------
    {
        "title": "Gunung Bromo, Jawa Timur",
        "text": "Gunung berapi aktif di Jawa Timur dengan lautan pasir luas dan kawah yang masih mengepulkan asap. Pengunjung biasanya datang sebelum subuh untuk menyaksikan matahari terbit dari Penanjakan dengan latar Gunung Semeru, lalu menyeberangi padang pasir dengan jip dan menaiki tangga menuju bibir kawah.",
        "category": "alam",
    },
    {
        "title": "Kawah Ijen, Banyuwangi",
        "text": "Danau kawah berwarna toska di perbatasan Banyuwangi dan Bondowoso yang terkenal dengan fenomena api biru pada malam hari. Pendakian dini hari melewati jalur berbatu, dan di dasar kawah para penambang memikul bongkahan belerang kuning dari dekat permukaan danau asam.",
        "category": "alam",
    },
    {
        "title": "Danau Toba, Sumatera Utara",
        "text": "Danau vulkanik raksasa di Sumatera Utara yang terbentuk dari letusan gunung purba, dengan Pulau Samosir di tengahnya. Suasananya tenang dan sejuk, cocok untuk bersantai di tepi danau, naik perahu, dan mengenal budaya Batak di desa-desa sekitarnya.",
        "category": "alam",
    },
    {
        "title": "Gunung Rinjani, Lombok",
        "text": "Gunung berapi tertinggi kedua di Indonesia di Pulau Lombok dengan danau kawah Segara Anak yang biru kehijauan. Jalur pendakiannya menantang selama beberapa hari melewati savana, hutan, dan punggungan berbatu, digemari pendaki berpengalaman yang mencari tantangan.",
        "category": "alam",
    },
    {
        "title": "Dataran Tinggi Dieng, Jawa Tengah",
        "text": "Kawasan pegunungan sejuk di Jawa Tengah dengan kawah belerang, telaga berwarna-warni, dan kompleks candi Hindu kuno di tengah ladang kentang. Kabut pagi dan udara dingin membuat daerah ini terasa seperti negeri di atas awan, cocok untuk liburan santai jauh dari keramaian kota.",
        "category": "alam",
    },
    {
        "title": "Air Terjun Tumpak Sewu, Lumajang",
        "text": "Air terjun lebar berbentuk tirai raksasa di kaki Gunung Semeru, Jawa Timur, dengan aliran air yang jatuh dari tebing melingkar setinggi sekitar 120 meter. Pengunjung bisa melihatnya dari gardu pandang di atas atau turun menyusuri jalur curam menuju dasar lembah yang hijau dan berkabut percikan air.",
        "category": "alam",
    },
    {
        "title": "Taman Nasional Komodo, NTT",
        "text": "Kawasan konservasi kepulauan di Nusa Tenggara Timur, habitat asli komodo, kadal terbesar di dunia. Selain melihat komodo dari dekat bersama ranger, pengunjung dapat trekking di perbukitan savana kering dan menikmati panorama pulau-pulau kecil di Laut Flores.",
        "category": "alam",
    },
    {
        "title": "Ngarai Sianok, Bukittinggi",
        "text": "Lembah hijau curam di Bukittinggi, Sumatera Barat, dengan dinding tebing dan sungai kecil mengalir di dasarnya. Dari taman panorama di atas, pengunjung menikmati pemandangan ngarai yang membentang jauh dengan latar Gunung Singgalang, terutama indah saat pagi berkabut tipis.",
        "category": "alam",
    },
    # ---------------- Pantai (8) ----------------
    {
        "title": "Pantai Kuta, Bali",
        "text": "Pantai berpasir putih paling terkenal di Bali dengan ombak yang bersahabat untuk belajar selancar. Menjelang sore kawasan ini ramai oleh wisatawan yang menunggu matahari terbenam, dikelilingi kafe, toko suvenir, dan kehidupan malam di sekitar Legian.",
        "category": "pantai",
    },
    {
        "title": "Pantai Tanjung Aan, Lombok",
        "text": "Teluk berpasir putih berbentuk bulan sabit di Lombok Tengah dengan air laut jernih berwarna biru kehijauan dan ombak yang tenang. Bukit kecil di sisinya menjadi titik favorit untuk melihat matahari terbenam, sementara perahu nelayan bisa disewa menuju pantai-pantai tersembunyi di sekitarnya.",
        "category": "pantai",
    },
    {
        "title": "Pink Beach, Pulau Komodo",
        "text": "Pantai dengan pasir berwarna merah muda yang berasal dari pecahan koral merah, terletak di Pulau Komodo. Airnya jernih dan tenang untuk berenang dan snorkeling melihat terumbu karang serta ikan tropis, dengan latar perbukitan kering khas kepulauan Flores.",
        "category": "pantai",
    },
    {
        "title": "Taman Laut Bunaken, Sulawesi Utara",
        "text": "Kawasan wisata bahari dekat Manado yang terkenal dengan dinding karang vertikal dan keanekaragaman biota laut. Penyelam dan pesnorkel dapat bertemu penyu, ikan karang warna-warni, dan terumbu yang masih terjaga di perairan yang jernih.",
        "category": "pantai",
    },
    {
        "title": "Kepulauan Raja Ampat, Papua Barat",
        "text": "Gugusan pulau karst di ujung barat Papua dengan laguna biru jernih dan kekayaan bawah laut yang termasuk tertinggi di dunia. Pengunjung naik perahu di antara pulau-pulau kecil berhutan, snorkeling bersama ikan pari manta, dan menikmati pemandangan dari puncak Piaynemo.",
        "category": "pantai",
    },
    {
        "title": "Kepulauan Derawan, Kalimantan Timur",
        "text": "Kepulauan tropis di Laut Sulawesi dengan pantai pasir putih, danau ubur-ubur tanpa sengat di Pulau Kakaban, dan penyu hijau yang bertelur di tepi pantai. Suasananya masih alami dan jauh dari keramaian, cocok untuk yang mencari ketenangan di tepi laut.",
        "category": "pantai",
    },
    {
        "title": "Pantai Parangtritis, Yogyakarta",
        "text": "Pantai selatan Yogyakarta dengan ombak besar Samudra Hindia, gumuk pasir, dan legenda Ratu Kidul yang melekat kuat. Pengunjung biasanya menikmati senja, naik delman atau ATV di sepanjang pasir, dan mencicipi jagung bakar dari warung-warung tepi pantai.",
        "category": "pantai",
    },
    {
        "title": "Tanjung Bira, Sulawesi Selatan",
        "text": "Pantai berpasir putih selembut bedak di ujung selatan Sulawesi dengan air laut gradasi biru yang jernih. Dari sini perahu menyeberang ke Pulau Liukang Loe untuk snorkeling, dan sore harinya matahari terbenam terlihat jelas di cakrawala laut lepas.",
        "category": "pantai",
    },
    # ---------------- Budaya & Sejarah (7) ----------------
    {
        "title": "Candi Borobudur, Magelang",
        "text": "Candi Buddha terbesar di dunia dari abad ke-8 di Magelang, Jawa Tengah, berbentuk piramida berundak dengan ribuan panel relief dan stupa berlubang berisi arca Buddha. Pengunjung naik sampai puncak untuk melihat matahari terbit di atas kabut dengan latar gunung-gunung di kejauhan.",
        "category": "budaya-sejarah",
    },
    {
        "title": "Candi Prambanan, Yogyakarta",
        "text": "Kompleks candi Hindu abad ke-9 di perbatasan Yogyakarta dan Jawa Tengah dengan menara-menara runcing menjulang, yang tertinggi didedikasikan untuk Dewa Siwa. Relief Ramayana terpahat di dinding candi, dan pada malam tertentu digelar pertunjukan tari Ramayana di panggung terbuka dengan latar candi yang diterangi lampu.",
        "category": "budaya-sejarah",
    },
    {
        "title": "Keraton Yogyakarta",
        "text": "Istana resmi Kesultanan Yogyakarta yang masih berfungsi sebagai tempat tinggal sultan sekaligus museum budaya Jawa. Pengunjung dapat melihat pendopo, koleksi pusaka dan gamelan, serta menyaksikan pertunjukan tari klasik dan wayang yang digelar berkala oleh abdi dalem.",
        "category": "budaya-sejarah",
    },
    {
        "title": "Kota Tua Jakarta",
        "text": "Kawasan bersejarah peninggalan kolonial Belanda di Jakarta Utara dengan bangunan-bangunan tua, Museum Fatahillah, dan lapangan luas tempat pengunjung menyewa sepeda ontel. Suasana masa lampau terasa dari arsitektur Eropa, kafe bergaya vintage, dan seniman jalanan yang mangkal di sekitar taman.",
        "category": "budaya-sejarah",
    },
    {
        "title": "Tana Toraja, Sulawesi Selatan",
        "text": "Dataran tinggi di Sulawesi Selatan yang terkenal dengan rumah adat tongkonan beratap melengkung dan tradisi pemakaman Rambu Solo yang megah. Tebing-tebing batu menjadi tempat makam gantung kuno, dan budaya leluhur masih dijaga kuat oleh masyarakatnya hingga kini.",
        "category": "budaya-sejarah",
    },
    {
        "title": "Desa Penglipuran, Bali",
        "text": "Desa adat di Bangli, Bali, yang dikenal sebagai salah satu desa terbersih di dunia dengan jalan utama lurus berundak dan rumah-rumah tradisional Bali yang seragam. Warga menjaga aturan adat, hutan bambu di belakang desa, dan keramahan khas pedesaan Bali yang tenang.",
        "category": "budaya-sejarah",
    },
    {
        "title": "Istana Maimun, Medan",
        "text": "Istana Kesultanan Deli di Medan yang dibangun pada akhir abad ke-19 dengan perpaduan arsitektur Melayu, Islam, dan Eropa. Ruangan dalamnya memamerkan singgasana, foto-foto sultan terdahulu, dan ornamen berwarna kuning keemasan khas Melayu.",
        "category": "budaya-sejarah",
    },
    # ---------------- Kuliner (7) ----------------
    {
        "title": "Rendang, Padang",
        "text": "Masakan daging sapi khas Minangkabau, Sumatera Barat, yang dimasak lama dengan santan dan rempah hingga bumbu mengering dan meresap pekat. Rasanya gurih pedas dan kaya rempah, biasanya disantap dengan nasi putih hangat di rumah makan Padang bersama aneka lauk lainnya.",
        "category": "kuliner",
    },
    {
        "title": "Gudeg, Yogyakarta",
        "text": "Masakan nangka muda khas Yogyakarta yang dimasak perlahan dengan santan dan gula aren hingga berwarna cokelat kemerahan dan berasa manis gurih. Disajikan dengan nasi, ayam kampung, telur pindang, sambal krecek pedas, dan areh santan kental.",
        "category": "kuliner",
    },
    {
        "title": "Pempek, Palembang",
        "text": "Olahan ikan tenggiri dan sagu khas Palembang, Sumatera Selatan, yang digoreng lalu disiram kuah cuko asam manis pedas. Variannya beragam mulai dari kapal selam berisi telur, lenjer, adaan, hingga kulit, dan paling nikmat dimakan selagi hangat.",
        "category": "kuliner",
    },
    {
        "title": "Sate Madura",
        "text": "Sate ayam atau kambing dari Madura, Jawa Timur, yang dibakar di atas arang lalu disiram saus kacang kental dan kecap manis. Aroma bakaran dan bumbu kacang yang gurih membuatnya jadi jajanan malam favorit, biasanya ditemani lontong dan acar bawang.",
        "category": "kuliner",
    },
    {
        "title": "Coto Makassar",
        "text": "Sup daging dan jeroan sapi khas Makassar, Sulawesi Selatan, dengan kuah kental berbumbu kacang tanah sangrai dan rempah. Dihidangkan panas-panas bersama ketupat atau buras, ditambah perasan jeruk nipis dan sambal tauco bagi yang suka pedas.",
        "category": "kuliner",
    },
    {
        "title": "Ayam Betutu, Bali",
        "text": "Ayam utuh khas Bali yang dilumuri bumbu base genep lengkap lalu dimasak perlahan hingga empuk dan bumbunya meresap sampai ke tulang. Rasanya pedas gurih dengan aroma rempah yang kuat, biasanya disajikan bersama nasi, sambal matah, dan sayur urap.",
        "category": "kuliner",
    },
    {
        "title": "Papeda, Papua",
        "text": "Makanan pokok masyarakat Papua dan Maluku berupa bubur sagu kental bertekstur kenyal seperti lem, disantap dengan kuah ikan kuning berbumbu kunyit yang asam segar. Cara makannya digulung dengan sumpit kayu lalu dicelupkan ke kuah ikan yang gurih.",
        "category": "kuliner",
    },
]
