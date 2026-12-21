# Dokumentasi OFAC-Inspired Name Matching

Aplikasi ini menyaring nama transaksi terhadap daftar lokal, menghitung skor kemiripan, dan mengurutkan kandidat untuk ditinjau. Skor adalah indikator untuk pemeriksaan analis; skor tidak mengonfirmasi bahwa seseorang atau entitas terkena sanksi.

## Data

`main.py` selalu membaca data dari `Data/dummy_sanctions.csv` menggunakan Pandas. Tidak ada permintaan ke situs OFAC saat pencarian dijalankan.

Kolom yang wajib tersedia:

| Kolom | Kegunaan |
| --- | --- |
| `entity_id` | ID record yang dikembalikan |
| `primary_name` | Nama utama untuk pencocokan |
| `alias_names` | Alias untuk pencocokan; pisahkan beberapa alias dengan titik koma (`;`) |
| `entity_type` | Jenis entitas |
| `sanctions_list` | Nama daftar sanksi |

Kolom data tambahan akan dipertahankan saat data dimuat, tetapi tidak ditampilkan dalam hasil.

## Persiapan

Jalankan perintah dari folder `Matching_OFAC`:

```powershell
cd "D:\Project Data\Project\BankBRI\Matching_OFAC"
```

Pastikan Python dan Pandas tersedia:

```powershell
python -m pip install pandas
```

## Menjalankan dari PowerShell

Berikan nama transaksi sebagai argumen. Gunakan tanda kutip untuk nama yang berisi spasi:

```powershell
python main.py "Hohammad Ali Hassan"
```

Opsi yang dapat diatur:

```powershell
python main.py "Hohammad Ali Hassan" --min-edit-similarity 50 --match-threshold 70 --phonetic-weight 0.15
```

- `--min-edit-similarity`: ambang edit-distance kandidat, default `50`.
- `--match-threshold`: ambang `final_score` untuk `is_match`, default `70`.
- `--phonetic-weight`: bobot Soundex pada skor komponen, default `0.15`.
- `--require-first-letter`: aktifkan syarat huruf awal. Opsi ini dapat mengurangi recall.

PowerShell menggunakan backtick (`` ` ``) untuk melanjutkan perintah ke baris berikutnya. Cara paling sederhana adalah menjalankan perintah dalam satu baris.

## Menjalankan notebook

Buka `main.ipynb` dari folder `Matching_OFAC`. Sel kode menampilkan hasil screening penuh dari CSV untuk kandidat dengan `final_score > 80`. Sel kode kedua menjalankan alur OFAC-inspired secara eksplisit dengan filter huruf awal dan edit-distance minimal 50%, lalu kedua teknik pencocokan. Ubah `transaction_name` dan ambang di awal sel.

## Cara pencocokan

1. Setiap record diperiksa menggunakan `primary_name` dan setiap nilai pada `alias_names`.
2. Kandidat lolos jika kemiripan edit-distance atau kemiripan edit per komponen mencapai ambang filter. Pemeriksaan huruf awal bersifat opsional dan nonaktif secara default.
3. Nama lengkap dibandingkan dengan Jaro-Winkler.
4. Komponen nama dibandingkan dengan Jaro-Winkler dan Soundex melalui pencocokan satu-ke-satu, agar satu komponen kandidat tidak dipakai berulang.
5. Skor komposit komponen adalah rata-rata dari pencocokan terbaik, dengan bobot default 85% Jaro-Winkler dan 15% indikator kecocokan Soundex.
6. `final_score` adalah nilai tertinggi dari skor nama lengkap dan skor komposit. Kandidat diurutkan dari skor tertinggi.

Rumus komposit tersebut adalah pilihan implementasi yang transparan dan dapat diatur, bukan rumus resmi OFAC.

## Bentuk hasil CLI

Program mencetak JSON dengan `transaction_name` dan daftar `results`. Setiap hasil berisi nama kandidat, metadata entitas, status potensial `is_match`, bukti filter, skor kedua teknik, skor akhir, dan teknik dengan skor tertinggi. Jika tidak ada kandidat melewati filter, `results` bernilai `[]`.

`is_match: true` berarti skor akhir mencapai `--match-threshold`; hasil tetap memerlukan peninjauan manusia.

## Modul

| File | Tanggung jawab |
| --- | --- |
| `main.py` | Membaca CSV, menjalankan filter dan teknik pencocokan, mengurutkan kandidat, mencetak JSON |
| `candidateFiltering.py` | Normalisasi nama, edit distance, filter awal dan pemilihan kandidat |
| `algJaroWinkler.py` | Jaro-Winkler untuk nama lengkap dan komponen |
| `algSoundex.py` | Pembuatan dan perbandingan kode Soundex |
| `main.ipynb` | Antarmuka tabel notebook dengan filter skor akhir lebih dari 80 |
