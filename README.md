# POS Kedai Kopi Mahasiswa — Website

Versi web Streamlit dari program Python terminal yang dikirimkan.

## Isi folder
- `app.py` — aplikasi website.
- `requirements.txt` — pustaka yang dibutuhkan.
- `.streamlit/config.toml` — tema visual.

## Jalankan di komputer
1. Install Python 3.10 atau lebih baru.
2. Buka terminal/CMD di folder ini.
3. Jalankan:
   ```bash
   pip install -r requirements.txt
   streamlit run app.py
   ```
4. Buka alamat lokal yang muncul, biasanya `http://localhost:8501`.

## Publikasikan dengan Streamlit Community Cloud
1. Upload seluruh isi folder ini ke sebuah repository GitHub milik akun Anda.
2. Pastikan `app.py` dan `requirements.txt` berada di root repository yang dipilih.
3. Buka https://share.streamlit.io dan masuk menggunakan GitHub.
4. Pilih **Create app**.
5. Pilih repository, branch `main`, dan file utama `app.py`.
6. Klik **Deploy**. Setelah selesai, Streamlit memberikan alamat `*.streamlit.app`.

## Catatan penting tentang data
Aplikasi ini menyimpan transaksi ke `transaksi_pos.json` di folder aplikasi. Penyimpanan file lokal pada layanan hosting gratis tidak boleh dianggap sebagai penyimpanan permanen; file dapat hilang saat aplikasi dibangun ulang atau lingkungan hosting diganti. Untuk pemakaian transaksi sungguhan, pindahkan penyimpanan ke database cloud (misalnya Supabase) dan lakukan uji coba serta backup terlebih dahulu.

## Akses repository
Repository GitHub asal pada contoh pengguna terlihat berstatus **Private** dan dimiliki akun lain. Streamlit Community Cloud membutuhkan izin admin pada repository untuk deployment. Pilihan yang aman adalah meminta pemilik memberi izin yang diperlukan atau membuat repository baru di akun GitHub sendiri lalu mengunggah folder proyek ini. Jangan membagikan password atau token GitHub kepada siapa pun.
