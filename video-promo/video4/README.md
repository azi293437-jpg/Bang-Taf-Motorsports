# Video 4: satu kamera, semua kad bersambung

- `v4.js` / `v4.html`: filem. Setiap frame ialah `seek(t)`. `t4.json` ialah masa setiap babak.
- `lines.json`: ayat suara. `voice4.py` susun suara dan tulis `t4.json`.
- `music4.py`: muzik dan bunyi, ikut `sfx4.json` (`node r4.js sfx`).
- `r4.js`: `contact` (semak gambar), `video 0 12 1` (render satu bahagian). `mux4.sh`: cantum dan campur bunyi.
- `cap.js`: ambil gambar skrin sebenar daripada `app.html` (dibuat oleh `../build.sh`) ke folder `a/`.

Tak disimpan di sini: logo brand (`brands_d.js`, lihat `../mkbrands.py`), `app.html`, folder `a/`, fon dan fail suara.
