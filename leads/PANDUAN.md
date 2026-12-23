# Sambung borang ke Google Sheet

Sheet **LEAD TRACKER Bang Taf** sudah siap dalam Google Drive. Tinggal satu kerja yang mesti dibuat oleh pemilik akaun Google itu, di laptop:

1. Buka Sheet itu, tekan **Extensions > Apps Script**.
2. Padam kod contoh. Buka `leads/Code.gs` di GitHub, tekan butang salin, tampal, dan simpan (Ctrl+S).
3. Pilih fungsi **setup** di bar atas, tekan **Run**, dan benarkan akses. Kalau Google beri amaran "Google hasn't verified this app", tekan **Advanced > Go to project**; ini kod kau sendiri.
4. Tekan **Deploy > New deployment**, ikon gear, **Web app**.
   - Execute as: **Me**
   - Who has access: **Anyone**. Ini membolehkan website menghantar lead; Sheet kau tetap peribadi.
5. Salin **Web app URL** (berakhir dengan `/exec`) ke `leadEndpoint` dalam `config.js`.
6. Isi satu lead ujian di website. Semak baris baru dalam Sheet dan emel pemberitahuan.

Jangan set Sheet kepada "Anyone with the link", sebab ia menyimpan maklumat pelanggan. Kalau `Code.gs` diubah kemudian: **Deploy > Manage deployments > Edit > New version**, supaya URL kekal sama.

## Cara pantau

- Lead baru masuk dengan status **Baru** (kuning) dan emel terus dihantar kepada kau.
- Tekan pautan dalam lajur **WhatsApp** untuk terus chat.
- **Keutamaan** jadi Hijau bila gaji RM2,000 ke atas dan kerja tetap, Kuning bila perlu semakan lanjut.
- Tukar **Status** dan **Follow-up Seterusnya** selepas setiap langkah. Baris jadi merah bila tarikh follow-up terlepas.
- Tab **RINGKASAN** mengira lead ikut status dan model, dan follow-up yang terlepas.

## Tahu iklan mana yang bawa lead

Guna pautan seperti ini dalam bio atau iklan. Nama kempen masuk ke Sheet:

`https://ALAMAT-LAMAN/?model=x50&utm_source=tiktok&utm_campaign=raya`

Nilai `model`: saga, s70, s70-rs, x50, x70, x90, emas-5, emas-7, emas-7-phev.
