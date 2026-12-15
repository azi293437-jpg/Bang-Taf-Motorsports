# Senarai Aset: BANG TAF EDUCATION "Kereta Masuk Banjir?"

## Aset milik Bang Taf (dari Google Drive)
| Aset | Sumber | Digunakan di |
|---|---|---|
| Gambar kereta Proton X50 (PNG lutsinar) | Folder Drive "bahan kereta" (`42649902-…F48.png`) | Scene hook, Tip 1, 2, 4 (malam, banjir), Tip 5 (versi berlumpur), cover, infografik |
| Sheet stiker karikatur Bang Taf (12 pose) | Folder Drive "stiker" (`bang_taf_proton_stickers_transparent.png`) | "Presenter" sepanjang video: 12 pose dipotong satu-satu (`assets/img/stickers/`) |
| Logo BT / BANG TAF MOTORSPORT | Folder Drive "logo" (`EA984190-…62E.png`) | Brand bar (watermark), kad penutup, cover, infografik |

## Suara
| Aset | Butiran |
|---|---|
| Voice-over (versi semasa, beremosi) | ElevenLabs, profil suara sedia ada **"Altaf Ai 95"** (cloned, ms-Malaysian), voice ID `yUsWnUaSp4Xrwa6w3M27`, model `eleven_v4` dengan tag emosi: [excited] hook, [serious]/[confidently] Tip 1, [cautiously] Tip 2, [urgently] Tip 3, [concerned] Tip 4, [warmly] Tip 5, [sincerely] penutup, [happy] sign-off. Tiada voice baharu dicipta. 399 kredit. |
| Voice-over (backup, versi pertama) | Suara sama, model `eleven_multilingual_v2`, delivery lebih mendatar: `voiceover/backup_versi_lama_mendatar/`. 341 kredit. |
| Suntingan | Tempo ×0.94 (kelajuan sederhana), EQ kejelasan, kompresor ringan, jeda antara tip disusun semula. Perkataan skrip tidak diubah (hanya "JANGAN" ditekankan dalam Tip 3). |

## Visual yang dijana (kod, bebas hak cipta)
Semua B-roll ialah **motion graphics ilustrasi yang dilukis sendiri dalam kod** (`src/film.js`), bukan stock footage:
1. Hujan lebat di jalan raya waktu malam (lampu jalan, bayang lampu atas jalan basah, latar bangunan)
2. Kereta menghampiri / berada dalam jalan banjir: paras air naik sekitar tayar
3. Air banjir bergerak deras (arus, anak panah arus, kereta bergoyang)
4. Kereta terperangkap dengan air hingga ke paras pintu (Tip 4)
5. Air masuk ke enjin: piktogram enjin dengan titisan air (Tip 3)
6. Lampu amaran enjin, butang ENGINE START/STOP dengan tanda larangan (Tip 3)
7. Kereta selepas banjir dengan kesan lumpur dan garis paras air (Tip 5)
8. Trak tunda membawa kereta rosak (ilustrasi flat, Tip 5)
9. Senarai semak pemeriksaan pusat servis (Tip 5)

Infografik ikon (perisai keselamatan, pintu keluar, telefon 999, sepana, tanda larangan, tanda semak, bookmark/share) semuanya dilukis sendiri.

## Fon
- **Anton** (SIL Open Font License): tajuk
- **Inter** (SIL Open Font License): subtitle & teks UI

## Audio (disintesis dalam kod, bebas hak cipta)
`src/build_audio.py`: muzik latar sinematik (D minor, 96 BPM, auto-duck bawah suara), ambien hujan, bunyi air deras, guruh, whoosh transisi, bunyi amaran, impak, nada dail 999, bunyi "ding" senarai semak.
Master: −14 LUFS.

## Nota
- Logo/lencana Proton hanya muncul pada gambar kereta & baju stiker yang anda bekalkan. Tiada logo Proton rekaan, tiada endorsement atau dakwaan promosi.
- Stock footage Wikimedia Commons dicuba tetapi pelayan menolak (rate-limit 429), jadi semua B-roll dibuat sebagai ilustrasi.
