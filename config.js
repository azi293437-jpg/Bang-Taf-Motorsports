// UBAH DI SINI: semua maklumat bengkel ada dalam fail ini.
// Biarkan "" kalau belum ada; laman akan tunjuk "Akan dikemas kini".
window.SITE = {
  whatsapp: "",   // nombor antarabangsa tanpa + atau ruang, cth. kod negara 60 di depan
  address: "",
  hours: "",
  // Senarai servis ini DRAF. Buang atau tambah ikut apa yang bengkel memang buat.
  services: [
    { name: "Servis berkala", text: "Minyak enjin, penapis, plag dan pemeriksaan am ikut jadual kereta." },
    { name: "Brek", text: "Periksa dan tukar pad, cakera serta minyak brek." },
    { name: "Suspensi", text: "Absorber, spring dan bush, untuk kegunaan harian atau setup lebih rendah." },
    { name: "Enjin dan prestasi", text: "Intake, ekzos dan tuning, selepas keadaan enjin diperiksa." },
    { name: "Diagnostik", text: "Baca kod ralat dan cari punca lampu amaran sebelum tukar apa-apa." },
    { name: "Rim dan tayar", text: "Pilih saiz yang muat dan sesuai dengan cara kereta digunakan." }
  ],
  // Lima model pertama ada di laman Proton (Disember 2026); Persona dan Iriz untuk pemilik sedia ada.
  models: [
    { name: "Saga", body: "sedan" }, { name: "S70", body: "sedan" },
    { name: "X50", body: "suv" }, { name: "X70", body: "suv" }, { name: "X90", body: "suv" },
    { name: "Persona", body: "sedan" }, { name: "Iriz", body: "hatch" }
  ]
};
