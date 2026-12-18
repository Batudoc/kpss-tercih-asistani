// KPSS tercih simülasyonu: kayıtları okur, ÖSYM'nin puan sırasına göre yerleştirmesini taklit eder.
// Saf fonksiyonlar; tarayıcıda window.KPSSSim, Node'da module.exports olarak kullanılır.
(function (root) {
  'use strict';
  var SURUM = 'v1';
  var DUZEY_KOD = { 'Lisans': 'L', 'Ön Lisans': 'O', 'Ortaöğretim': 'M' };
  var KOD_DUZEY = { L: 'Lisans', O: 'Ön Lisans', M: 'Ortaöğretim' };

  // Basit ve doğru bir CSV ayrıştırıcı (tırnaklı alanlar, satır içi virgül ve satır sonu desteği).
  function csvOku(metin) {
    var satirlar = [], alan = '', satir = [], tirnak = false, i, c;
    for (i = 0; i < metin.length; i++) {
      c = metin[i];
      if (tirnak) {
        if (c === '"') {
          if (metin[i + 1] === '"') { alan += '"'; i++; } else { tirnak = false; }
        } else { alan += c; }
      } else if (c === '"') { tirnak = true; }
      else if (c === ',') { satir.push(alan); alan = ''; }
      else if (c === '\n' || c === '\r') {
        if (c === '\r' && metin[i + 1] === '\n') i++;
        satir.push(alan); satirlar.push(satir); satir = []; alan = '';
      } else { alan += c; }
    }
    if (alan !== '' || satir.length) { satir.push(alan); satirlar.push(satir); }
    return satirlar;
  }

  // Kaydı tek satırlık metne çevirir: v1;L;82.45000;kod-kod-kod;katilimKodu;siralama
  function kayitYaz(duzey, puan, kodlar, katilim, siralama) {
    return [SURUM, DUZEY_KOD[duzey], Number(puan).toFixed(5), kodlar.join('-'), katilim, siralama ? String(siralama) : ''].join(';');
  }

  // Metni doğrular. gecerliKodlar: {duzey: Set(ÖSYM kodları)}. Geçersizse null döner.
  function kayitCoz(metin, gecerliKodlar) {
    var p = String(metin || '').trim().split(';');
    if (p.length < 5 || p[0] !== SURUM) return null;
    var duzey = KOD_DUZEY[p[1]];
    if (!duzey) return null;
    if (!/^\d{1,3}(\.\d{1,5})?$/.test(p[2])) return null;
    var puan = Number(p[2]);
    if (!(puan >= 40 && puan <= 100)) return null;
    if (!/^[A-Za-z0-9]{6,16}$/.test(p[4])) return null;
    var kodlar = p[3].split('-').filter(Boolean);
    if (!kodlar.length || kodlar.length > 30) return null;
    var gorulen = {};
    for (var i = 0; i < kodlar.length; i++) {
      var k = kodlar[i];
      if (!/^\d{9}$/.test(k) || gorulen[k]) return null;
      if (gecerliKodlar && !(gecerliKodlar[duzey] && gecerliKodlar[duzey].has(k))) return null;
      gorulen[k] = 1;
    }
    var sira = p[5] && /^\d{1,9}$/.test(p[5]) ? Number(p[5]) : null;
    return { duzey: duzey, puan: puan, kodlar: kodlar, katilim: p[4], siralama: sira };
  }

  // CSV metninden geçerli kayıtları çıkarır; aynı katılım kodundan yalnızca en son gönderilen kalır.
  function kayitlariTopla(csvMetni, gecerliKodlar) {
    var satirlar = csvOku(csvMetni), sonuc = {}, sirasi = 0, gecersiz = 0;
    for (var i = 1; i < satirlar.length; i++) {
      var s = satirlar[i];
      if (!s || s.length < 2 || (s.length === 1 && s[0] === '')) continue;
      var k = kayitCoz(s[1], gecerliKodlar);
      if (!k) { gecersiz++; continue; }
      k.sira = sirasi++;
      sonuc[k.duzey + '|' + k.katilim] = k; // sonraki satır öncekinin yerini alır
    }
    var liste = Object.keys(sonuc).map(function (x) { return sonuc[x]; });
    return { kayitlar: liste, gecersiz: gecersiz };
  }

  // Yerleştirme: puanı yüksek olan önce; her aday listesindeki ilk boş kontenjanlı kadroya yerleşir.
  // Eşit puanda önce gönderen öne alınır (ÖSYM'nin eşitlik kuralı farklı olabilir; etkisi çok küçüktür).
  // kontenjan: {ösymKodu: adet}
  function yerlestir(kayitlar, kontenjan) {
    var sirali = kayitlar.slice().sort(function (a, b) { return b.puan - a.puan || a.sira - b.sira; });
    var kalan = {}, kod;
    for (kod in kontenjan) kalan[kod] = kontenjan[kod];
    var kadro = {}, adaySonuc = {};
    sirali.forEach(function (a, idx) {
      var yer = null, tercihNo = null;
      for (var i = 0; i < a.kodlar.length; i++) {
        var c = a.kodlar[i];
        if (kalan[c] > 0) { kalan[c]--; yer = c; tercihNo = i + 1; break; }
      }
      adaySonuc[a.katilim] = { yer: yer, tercihNo: tercihNo, sira: idx + 1, toplam: sirali.length, puan: a.puan };
      if (yer) {
        var o = kadro[yer] || (kadro[yer] = { yerlesen: 0, taban: null, tavan: null });
        o.yerlesen++;
        o.taban = o.taban == null ? a.puan : Math.min(o.taban, a.puan);
        o.tavan = o.tavan == null ? a.puan : Math.max(o.tavan, a.puan);
      }
    });
    // Her kadroyu kaç kişinin tercih ettiği
    var talep = {};
    kayitlar.forEach(function (a) { a.kodlar.forEach(function (c) { talep[c] = (talep[c] || 0) + 1; }); });
    return { aday: adaySonuc, kadro: kadro, talep: talep, kalan: kalan, n: sirali.length };
  }

  function katilimKoduUret(rastgele) {
    var harf = 'abcdefghjkmnpqrstuvwxyz23456789', s = '';
    var r = rastgele || function () { return Math.random(); };
    for (var i = 0; i < 10; i++) s += harf[Math.floor(r() * harf.length)];
    return s;
  }

  var api = { csvOku: csvOku, kayitYaz: kayitYaz, kayitCoz: kayitCoz, kayitlariTopla: kayitlariTopla, yerlestir: yerlestir, katilimKoduUret: katilimKoduUret, DUZEY_KOD: DUZEY_KOD };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.KPSSSim = api;
})(this);
