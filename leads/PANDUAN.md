# Sambung borang ke Google Sheet

Buat sekali sahaja, di laptop, guna akaun Google yang patut terima lead.

1. Buka Google Sheet LEAD TRACKER kau (atau Sheet baru). Jangan set Sheet ini kepada "Anyone with the link", sebab ia menyimpan maklumat pelanggan.
2. Tekan **Extensions > Apps Script**. Padam kod contoh, tampal semua isi `Code.gs`, dan simpan.
3. Pilih fungsi **setup**, tekan **Run**, dan benarkan akses. Tab `LEADS WEBSITE` akan muncul dalam Sheet.
4. Tekan **Deploy > New deployment**, pilih jenis **Web app**.
   - Execute as: **Me**
   - Who has access: **Anyone**. Ini membolehkan website menghantar lead; Sheet kau tetap peribadi.
5. Salin **Web app URL** (berakhir dengan `/exec`) ke `leadEndpoint` dalam `config.js`.
6. Isi satu lead ujian di website. Semak baris baru dalam Sheet dan emel pemberitahuan.

Kalau `Code.gs` diubah kemudian: **Deploy > Manage deployments > Edit > New version**, supaya URL kekal sama.

## Cara pantau

- Lead baru masuk dengan status **Baru** (kuning) dan emel terus dihantar kepada kau.
- Tekan pautan dalam lajur **WhatsApp** untuk terus chat.
- **Keutamaan** jadi Hijau bila gaji RM2,000 ke atas dan kerja tetap, Kuning bila perlu semakan lanjut.
- Tukar **Status** dan **Follow-up Seterusnya** selepas setiap langkah. Baris jadi merah bila tarikh follow-up terlepas.

## Tahu iklan mana yang bawa lead

Guna pautan seperti ini dalam bio atau iklan. Nama kempen masuk ke Sheet:

`https://ALAMAT-LAMAN/?model=x50&utm_source=tiktok&utm_campaign=raya`

Nilai `model`: saga, s70, s70-rs, x50, x70, x90, emas-5, emas-7, emas-7-phev.
