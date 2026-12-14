# Mustajab - Amalan Harian

App Streamlit: deteksi waktu sekarang, rekomendasi amalan, jadwal shalat, waktu mustajab, doa dan zikir.

## Jalankan
```
pip install -r requirements.txt
streamlit run app.py
```
Buka di HP: pakai alamat "Network URL" yang muncul di terminal (HP dan laptop di Wi-Fi yang sama).

## Catatan
- Jadwal diambil dari API Aladhan (metode Kemenag RI). Kalau API gagal, app otomatis pakai perhitungan offline.
- Akun disimpan di users.json (password di-hash). Di Streamlit Cloud file ini bisa hilang saat app restart.
- Konten doa dan zikir ada di content.py, bisa ditambah sendiri.
