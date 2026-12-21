# Sanctions Matching Check

Aplikasi Streamlit untuk pemeriksaan kemiripan nama dengan algoritma dan daftar lokal di `Matching_OFAC`.

## Menjalankan

Dari PowerShell:

```powershell
cd "D:\Project Data\Project\BankBRI\Matching_OFAC\App"
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Aplikasi memuat `../Data/dummy_sanctions.csv` dan modul pencocokan dari folder induk. `asset/UI.png` menjadi acuan visual dan `asset/Background.png` dipakai sebagai latar.

Atur filter kandidat, ambang potensi kecocokan, bobot Soundex, dan batas huruf pertama di sidebar. Hasil dapat diunduh sebagai CSV. Semua hasil adalah indikator untuk peninjauan analis.
