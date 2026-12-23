/**
 * Terima lead dari website Bang Taf dan simpan dalam Google Sheet.
 * Cara pasang: leads/PANDUAN.md
 */
const TAB = 'LEADS WEBSITE';
const COLS = ['Tarikh', 'Status', 'Keutamaan', 'Nama', 'Telefon', 'WhatsApp', 'Model', 'Varian', 'Warna', 'Ansuran', 'Kiraan',
  'Gaji kasar', 'Kerja', 'Trade-in', 'Bila nak', 'Follow-up Seterusnya', 'Catatan', 'Sumber', 'Kempen', 'Persetujuan', 'ID'];
const STATUS = ['Baru', 'Dah WhatsApp', 'Tunggu dokumen', 'Submit bank', 'Lulus', 'Booking', 'Delivered', 'Tak layak', 'Senyap'];

/** Jalankan sekali untuk beri kebenaran. Kalau tab belum ada, ia dibuat dan diformat. */
function setup() {
  MailApp.getRemainingDailyQuota(); // minta kebenaran emel sekarang, bukan masa lead pertama masuk
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  ss.setSpreadsheetTimeZone('Asia/Kuala_Lumpur'); ss.setSpreadsheetLocale('en_GB'); // tarikh hari/bulan/tahun
  if (ss.getSheetByName(TAB)) return;
  const sh = sheet_(), n = sh.getMaxRows() - 1, st = COLS.indexOf('Status') + 1, fu = COLS.indexOf('Follow-up Seterusnya') + 1;
  sh.getRange(2, st, n).setDataValidation(SpreadsheetApp.newDataValidation().requireValueInList(STATUS, true).build());
  sh.getRange(2, 1, n).setNumberFormat('dd/mm/yyyy hh:mm');
  sh.getRange(2, fu, n).setNumberFormat('dd/mm/yyyy');
  const col = letter_(fu), s = letter_(st);
  sh.setConditionalFormatRules([
    SpreadsheetApp.newConditionalFormatRule()
      .whenFormulaSatisfied('=AND($' + col + '2<>"",$' + col + '2<TODAY(),$' + s + '2<>"Delivered",$' + s + '2<>"Tak layak",$' + s + '2<>"Senyap")')
      .setBackground('#f8c9c4').setRanges([sh.getRange(2, 1, n, COLS.length)]).build(),
    SpreadsheetApp.newConditionalFormatRule().whenTextEqualTo('Baru').setBackground('#ffe680').setRanges([sh.getRange(2, st, n)]).build()
  ]);
}

function doPost(e) {
  try {
    const raw = e && e.postData && e.postData.contents || '';
    if (raw.length > 5000) return out_({ ok: false, error: 'terlalu besar' });
    const d = JSON.parse(raw);
    if (d.web) return out_({ ok: true }); // perangkap bot
    if (!/^[\w-]{20,40}$/.test(d.id || '')) return out_({ ok: false, error: 'id' });
    if (d.step !== 2 && (!clean_(d.nama) || !/^601\d{8,9}$/.test(d.telefon || '') || d.setuju !== true)) return out_({ ok: false, error: 'maklumat tak lengkap' });
    if (busy_()) return out_({ ok: false, error: 'cuba sebentar lagi' });

    const lock = LockService.getScriptLock();
    lock.waitLock(15000);
    let isNew = false;
    try {
      const sh = sheet_(), row = find_(sh, d.id);
      if (d.step === 2) {
        if (!row) return out_({ ok: false, error: 'lead tak dijumpai' });
        put_(sh, row, { 'Gaji kasar': d.gaji, 'Kerja': d.kerja, 'Trade-in': d.trade, 'Bila nak': d.bila, 'Keutamaan': priority_(d) });
      } else if (!row) { // hantar dua kali tidak buat baris berganda
        const now = new Date(), v = {
          'Tarikh': now, 'Status': 'Baru', 'Keutamaan': 'Belum lengkap', 'Nama': clean_(d.nama), 'Telefon': d.telefon,
          'WhatsApp': 'https://wa.me/' + d.telefon, 'Model': clean_(d.model), 'Varian': clean_(d.varian), 'Warna': clean_(d.warna),
          'Ansuran': clean_(d.ansuran), 'Kiraan': clean_(d.kiraan), 'Follow-up Seterusnya': now,
          'Sumber': clean_(d.sumber), 'Kempen': clean_(d.kempen), 'Persetujuan': 'Ya', 'ID': d.id
        };
        sh.appendRow(COLS.map(c => v[c] === undefined ? '' : v[c]));
        isNew = true;
      }
      SpreadsheetApp.flush();
    } finally { lock.releaseLock(); }
    if (isNew) try { notify_(d); } catch (x) { console.error(x); } // lead tetap tersimpan walaupun emel gagal
    return out_({ ok: true });
  } catch (x) { console.error(x); return out_({ ok: false, error: 'ralat' }); }
}

/** Ikut checklist pre-screening: gaji RM2k ke atas dan kerja tetap = hijau. */
function priority_(d) {
  if (!d.gaji || !d.kerja) return 'Belum lengkap';
  return d.gaji !== 'Bawah RM2,000' && /^Tetap/.test(d.kerja) ? 'Hijau' : 'Kuning';
}
function notify_(d) {
  MailApp.sendEmail(Session.getEffectiveUser().getEmail(), 'Lead baru: ' + String(d.nama).slice(0, 60) + ', ' + String(d.model).slice(0, 30),
    ['Nama: ' + d.nama, 'Kereta: ' + d.pilihan, 'Anggaran: ' + d.ansuran + ' sebulan', 'Sumber: ' + d.sumber, '',
      'WhatsApp: https://wa.me/' + d.telefon, 'Sheet: ' + SpreadsheetApp.getActiveSpreadsheet().getUrl()].join('\n'));
}
/** Buang ruang lebih dan halang teks pelanggan dibaca sebagai formula. */
function clean_(s) {
  s = String(s === undefined || s === null ? '' : s).replace(/\s+/g, ' ').trim().slice(0, 120);
  return /^[=+\-@]/.test(s) ? "'" + s : s;
}
function put_(sh, row, o) { Object.keys(o).forEach(k => sh.getRange(row, COLS.indexOf(k) + 1).setValue(clean_(o[k]))); }
function find_(sh, id) {
  const n = sh.getLastRow(); if (n < 2) return 0;
  const i = sh.getRange(2, COLS.indexOf('ID') + 1, n - 1).getValues().findIndex(r => r[0] === id);
  return i < 0 ? 0 : i + 2;
}
function sheet_() {
  const ss = SpreadsheetApp.getActiveSpreadsheet(); let sh = ss.getSheetByName(TAB);
  if (!sh) { sh = ss.insertSheet(TAB); sh.appendRow(COLS); sh.getRange(1, 1, 1, COLS.length).setFontWeight('bold'); sh.setFrozenRows(1); }
  return sh;
}
function busy_() { const c = CacheService.getScriptCache(), k = 'm' + Math.floor(Date.now() / 60000), n = +(c.get(k) || 0) + 1; c.put(k, String(n), 120); return n > 40; }
function letter_(n) { return String.fromCharCode(64 + n); }
function out_(o) { return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON); }
