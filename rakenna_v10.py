# -*- coding: utf-8 -*-
"""Rakentaa julkaistavan sivun (index.html): v9-koodien kääntäjä + erillinen sivuhaku sukunimellä.
Lähteet: v9 HTML ja kuolleiden-hakemisto-1955-1965.json (jasenna_hakemisto.py:n tuottama).
Käyttö: python3 rakenna_v10.py [lähde-html] [kohde-html]
        oletus: lähde 'Kuolleiden luetteloiden koodien kääntäjä v9 (1955–1965).html', kohde 'index.html'"""
import json, re, html, sys

V9 = sys.argv[1] if len(sys.argv) > 1 else 'Kuolleiden luetteloiden koodien kääntäjä v9 (1955–1965).html'
ULOS = sys.argv[2] if len(sys.argv) > 2 else 'index.html'
D = json.load(open('kuolleiden-hakemisto-1955-1965.json', encoding='utf-8'))

import jasenna_hakemisto as J
import hae_sukunimi as H

# --- tiivis hakemistodata ---
rivit = []
for y in sorted(D['vuodet']):
    rv = [r for r in D['rivit'] if r['vuosi'] == int(y)]
    ok = H.jono(rv)
    for i, r in enumerate(rv):
        yv = int(y)
        na = sorted({J.avain_vuosi(n['nimi'], yv) for n in r['nimet']} | {J.avain_vuosi(m, yv) for m in r.get('mainitut', [])}) if r['tyyppi'] == 'nimi' else []
        rivit.append([yv, r['jakso'], r['sivu'], r['fileId'], {'nimi':'n','tyhja':'t','etusivu':'e'}[r['tyyppi']],
                      r.get('alku_avain', ''), r.get('loppu_avain', ''), 1 if i in ok else 0, r['kuvaus'], na, r['huom']])
vuodet = {y: {'tunnus': v['tunnus'], 'aineistoId': v['aineistoId'], 'kuvia': v['kuvia'],
              'w': v['w_aakkostus'], 'yhdys': v['yhdysnimet']} for y, v in D['vuodet'].items()}
DATA_JS = json.dumps({'vuodet': vuodet, 'rivit': rivit}, ensure_ascii=False, separators=(',', ':'))

CSS = '''
/* v10: kaksi erillistä työkalua välilehtinä */
.tyokalut { display: flex; gap: 6px; margin: 14px 0 0 0; border-bottom: 3px double #8a6a4a; }
.tyokalut button { font-size: 1.05em; padding: 10px 18px; border: 1px solid #b59a6e; border-bottom: none;
  border-radius: 8px 8px 0 0; background: #e8dfcc; color: #4a2e1b; cursor: pointer; }
.tyokalut button.aktiivinen { background: #fff; font-weight: bold; }
.tyokalut button:hover { background: #fff8e8; }
.tyokalu-kuvaus { font-size: 0.9em; color: #666; margin: 6px 0 0 0; }
#osio-haku .lomake input.sukunimi { width: 260px; font-family: inherit; }
.vuosivalinta { display: flex; flex-wrap: wrap; gap: 6px 12px; margin: 10px 0; }
.vuosivalinta label { font-weight: normal; font-size: 0.95em; margin: 0; white-space: nowrap; }
#haku-vuodet input[type=checkbox] { width: auto; margin-right: 4px; }
.vuosivalinta .pikanapit { width: 100%; font-size: 0.85em; }
.vuosivalinta .pikanapit a { margin-right: 12px; color: #6e533a; }
.varoitus { background: #fff3d6; border-left: 4px solid #c98a2e; padding: 10px 14px; border-radius: 4px; font-size: 0.93em; margin: 10px 0; }
.hakutila { margin-top: 10px; font-size: 0.92em; color: #5a3d24; min-height: 1.3em; }
'''

HAKU_HTML = '''
<div id="osio-haku" class="piilossa">
<div class="varoitus">
<b>Huomaa aineiston luonne.</b> Luettelot on aakkostettu <b>sukunimen</b> mukaan; aakkostus ei ulotu systemaattisesti etunimiin,
joten saman sukunimen henkilöt voivat olla millä tahansa sivulla sukunimen alueella. Alkuperäisessä aakkostuksessa ja
indeksissä on virheitä ja epäsäännöllisyyksiä (nimiä väärässä kohdassa, sivuja ilman indeksointia, vuosittain vaihtelevat
käytännöt W:n, Å:n ja yhdysnimien kuten Ylä-Outinen aakkostuksessa). Siksi kannattaa <b>selata kuvia ja luetteloa laajemmin</b>
kuin katsomalla vain yksi todennäköisin sivu – tulos näyttää aina myös viereiset kuvat.
</div>
<div class="lomake">
  <h3>Sukunimi</h3>
  <p class="ohje">Kirjoita sukunimi (esim. <i>Palmunen</i>, <i>Ylä-Outinen</i>, <i>Wahlström</i>). V ja W sekä yhdysnimen eri kirjoitusasut
  (Ylä-Outinen, Ylä Outinen, Yläoutinen) käsitellään samana. Etunimiä ei voi hakea. Haku perustuu digihakemisto.net-palvelun
  vapaaehtoisten tekemään indeksiin, jossa jokaisesta kuvasta on kirjattu sivun ensimmäinen ja viimeinen sukunimi.
  Tulos avautuu uuteen välilehteen, ja sen kuvalinkit avautuvat edelleen omiin välilehtiinsä, joten tämä sivu jää aina käyttöön uusia hakuja varten.</p>
  <input type="text" id="haku-sukunimi" class="sukunimi" placeholder="Sukunimi" autocomplete="off">
  <button type="button" onclick="suoritaSivuhaku()">Hae sivut</button>
  <button type="button" onclick="tyhjennaSivuhaku()">Tyhjennä</button>
  <h3 style="margin-top:16px">Vuodet</h3>
  <p class="ohje">Oletuksena haetaan kaikkien vuosien luetteloista. Jos kuolinvuosi on tiedossa, rajaa haku siihen.</p>
  <div class="vuosivalinta" id="haku-vuodet">
    <span class="pikanapit"><a href="#" onclick="valitseVuodet(true);return false;">kaikki vuodet</a>
    <a href="#" onclick="valitseVuodet(false);return false;">ei mitään</a></span>
  </div>
  <label style="font-weight:normal;font-size:0.95em">Näytä osuman ympäriltä
    <select id="haku-naapurit"><option value="0">ei viereisiä kuvia</option><option value="1" selected>1 kuva kumpaankin suuntaan</option>
    <option value="2">2 kuvaa kumpaankin suuntaan</option><option value="3">3 kuvaa kumpaankin suuntaan</option></select></label>
  <div class="hakutila" id="haku-tila">&nbsp;</div>
</div>
<p class="tyokalu-kuvaus">Kun olet löytänyt henkilön rivin kuvasta, siirry <a href="#" onclick="naytaTyokalu('koodit');return false;">Koodien tulkinta</a>
-välilehdelle, valitse sama vuosi ja syötä rivin koodit.</p>
</div>
'''

HAKU_JS = r'''
// ===================== v10: SIVUHAKU SUKUNIMELLÄ =====================
const HAKEMISTO = __DATA__;
const HAKU_ETULIITTEET = ['ala','ali','vähä','iso','uusi','uus','ylä','yli','vanha','keski','etu','taka','sisä','ulko','väli','pikku','suur','pää'];
const HAKU_EROTIN_VUOSI = 1962;      // <=1962 yhdysnimen erotin lajittuu ennen kirjaimia, >=1963 ohitetaan
const HAKU_W_ERILLINEN = [1955];     // W oma kirjain V:n jälkeen; muina vuosina W = V

function hakuKirjainjarjestys(s, v) {
  if (v === 1956) s = s.replace(/z/g, 'x~');
  else if (v === 1959) s = s.replace(/z/g, 'x~1').replace(/å/g, 'x~2');
  return s.replace(/å/g, '{').replace(/ä/g, '|').replace(/ö/g, '}');
}
function hakuAvain(n, v) {
  let s = n.toLowerCase().replace(/'/g, '');
  s = s.replace(/-/g, v <= HAKU_EROTIN_VUOSI ? ' ' : '');
  if (HAKU_W_ERILLINEN.includes(v)) return hakuKirjainjarjestys(s, v).replace(/w/g, 'v~');
  return hakuKirjainjarjestys(s.replace(/w/g, 'v'), v);
}
function hakuMuunnelmat(nimi) {
  const n = nimi.trim().replace(/\s+/g, '-');
  const m = new Set([n]);
  if (n.includes('-')) m.add(n.replace(/-/g, ''));
  else for (const p of HAKU_ETULIITTEET) if (n.toLowerCase().startsWith(p) && n.length >= p.length + 3) m.add(n.slice(0, p.length) + '-' + n.slice(p.length));
  return [...m];
}
// rivi: [vuosi, jakso, sivu, fileId, tyyppi, alkuAvain, loppuAvain, jono, kuvaus, nimiAvaimet, huom]
const HAKU_VUOSIRIVIT = {};
for (const r of HAKEMISTO.rivit) (HAKU_VUOSIRIVIT[r[0]] = HAKU_VUOSIRIVIT[r[0]] || []).push(r);

function haeSivut(nimi, vuodet, naapurit) {
  const tulos = {};
  for (const y of vuodet) {
    const rv = HAKU_VUOSIRIVIT[y] || [];
    let vs = hakuMuunnelmat(nimi);
    if (y <= HAKU_EROTIN_VUOSI && /[- ]/.test(nimi.trim())) vs = vs.filter(v => v.includes('-'));
    const avaimet = new Set(vs.map(v => hakuAvain(v, y)));
    const osumat = new Map();
    rv.forEach((r, i) => { if (r[4] === 'n' && r[9].some(a => avaimet.has(a))) osumat.set(i, 'varma'); });
    const okl = []; rv.forEach((r, i) => { if (r[4] === 'n' && r[7]) okl.push(i); });
    okl.forEach((i, p) => {
      const r = rv[i], alku = r[5];
      const seur = p + 1 < okl.length ? rv[okl[p + 1]][5] : '￿';
      const loppu = r[6] <= seur ? r[6] : alku;
      for (const kk of avaimet) if ((alku <= kk && kk < seur) || (alku <= kk && kk <= loppu)) { if (!osumat.has(i)) osumat.set(i, 'väli'); break; }
    });
    const nayta = new Map();
    for (const [i, laji] of osumat) {
      for (let j = i - naapurit; j <= i + naapurit; j++) if (j >= 0 && j < rv.length && !nayta.has(j)) nayta.set(j, 'naapuri');
      // osuman jälkeiset indeksoimattomat kuvat kuuluvat samaan nimialueeseen
      for (let j = i + 1; j < rv.length && j <= i + 4 && rv[j][4] === 't'; j++) if (!nayta.has(j) || nayta.get(j) === 'naapuri') nayta.set(j, 'tyhjä');
    }
    for (const [i, laji] of osumat) nayta.set(i, laji);
    tulos[y] = [...nayta.keys()].sort((a, b) => a - b).map(j => ({ r: rv[j], laji: nayta.get(j) }));
  }
  return tulos;
}

function hakuEsc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }

function rakennaTulossivu(nimi, tulos, vuodet, naapurit) {
  const LAJI = { varma: ['Varma: nimi mainittu indeksissä', '#dfeedc'], 'väli': ['Aakkosväli: nimi osuu sivun nimialueeseen', '#f0ead8'],
                 naapuri: ['Viereinen kuva', '#f7f5ef'], 'tyhjä': ['Kuvaa ei ole indeksoitu – voi kuulua samaan nimialueeseen', '#fbf3e3'] };
  let osumia = 0;
  let h = `<!DOCTYPE html><html lang="fi"><head><meta charset="utf-8"><title>Sivuhaku: ${hakuEsc(nimi)}</title>
<style>body{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif;max-width:1000px;margin:0 auto;padding:20px;background:#f5f3ee;color:#222;line-height:1.45}
h1{color:#4a2e1b;border-bottom:3px double #8a6a4a;padding-bottom:8px;font-size:1.5em}h2{color:#5a3d24;font-size:1.15em;margin:22px 0 6px 0}
.varoitus{background:#fff3d6;border-left:4px solid #c98a2e;padding:10px 14px;border-radius:4px;font-size:0.93em}
table{border-collapse:collapse;width:100%;background:#fff;font-size:0.93em}th,td{border:1px solid #d0c4a8;padding:5px 8px;text-align:left;vertical-align:top}
th{background:#efe9dd;color:#4a2e1b}td.kuva{white-space:nowrap}a{color:#6e533a}.eiosumaa{color:#888;font-style:italic}
.selite{font-size:0.88em;color:#555;margin:8px 0 18px 0}.selite span{display:inline-block;padding:1px 8px;margin-right:8px;border:1px solid #d0c4a8;border-radius:3px}
.vuosiotsikko a{font-size:0.85em;font-weight:normal;margin-left:10px}</style></head><body>
<h1>Sivuhaku: ${hakuEsc(nimi)}</h1>
<div class="varoitus">Luettelot on aakkostettu sukunimen mukaan, ei systemaattisesti etunimiin. Aakkostuksessa ja indeksissä on virheitä ja
epäsäännöllisyyksiä, joten selaa kuvia laajemmin kuin vain todennäköisin sivu: käytä kuvaselaimen Edellinen/Seuraava-painikkeita.
Kuvalinkit avautuvat uusiin välilehtiin; hakusivu jää auki.</div>
<p class="selite">`;
  for (const k of ['varma', 'väli', 'naapuri', 'tyhjä']) h += `<span style="background:${LAJI[k][1]}">${LAJI[k][0]}</span>`;
  h += `</p>`;
  for (const y of vuodet) {
    const v = HAKEMISTO.vuodet[y], lst = tulos[y] || [];
    h += `<h2 class="vuosiotsikko">${y} – ${hakuEsc(v.tunnus)} <a href="https://digihakemisto.net/aineisto/${v.aineistoId}" target="_blank" rel="noopener">koko vuoden hakemisto</a></h2>`;
    if (!lst.length) { h += `<p class="eiosumaa">Ei osumaa indeksistä. Tarkista vuoden hakemistosta viereiset kirjaimet – nimi voi olla indeksoimattomalla sivulla.</p>`; continue; }
    h += `<table><tr><th>Kuva</th><th>Sivu</th><th>Indeksin kuvaus (sivun nimialue)</th><th>Osuma</th><th>Avaa kuva</th></tr>`;
    for (const { r, laji } of lst) {
      if (laji === 'varma' || laji === 'väli') osumia++;
      const dh = `https://digihakemisto.net/item/${v.aineistoId}/${r[3]}/${r[1]}`;
      const as = `https://astia.narc.fi/uusiastia/viewer/?fileId=${r[3]}&aineistoId=${v.aineistoId}`;
      const kuvaus = r[8] ? hakuEsc(r[8]) : '<i>(ei indeksoitu)</i>';
      const huom = r[10] ? `<br><small style="color:#777">Indeksoijan huomautus: ${hakuEsc(r[10])}</small>` : '';
      h += `<tr style="background:${LAJI[laji][1]}"><td class="kuva">${r[1]}</td><td>${hakuEsc(r[2] || '')}</td><td>${kuvaus}${huom}</td><td>${LAJI[laji][0].split(':')[0]}</td>
<td class="kuva"><a href="${dh}" target="_blank" rel="noopener">Digihakemisto</a> · <a href="${as}" target="_blank" rel="noopener">Astia</a></td></tr>`;
    }
    h += `</table>`;
  }
  h += `<p style="margin-top:24px;font-size:0.85em;color:#666">Indeksi: digihakemisto.net, K03Ab:487–497 (Tilastollisen päätoimiston tilastoarkisto, Kansallisarkisto), käyttäjien tekemä indeksointi. Kuvauksessa «…» on indeksoijan lisämerkintä (esim. aakkosjärjestyksestä poikkeava nimi).
Haku tehty ${new Date().toLocaleDateString('fi-FI')}. Vuosikohtaiset aakkostussäännöt: W oma kirjain vain 1955; yhdysnimet 1955–1962 "Ylä Outinen" (erotin ennen kirjaimia), 1963–1965 "Yläoutinen"; 1956 Z ennen Y:tä; 1959 Z ja Å ennen Y:tä.</p>
</body></html>`;
  return { html: h, osumia };
}

function valitutVuodet() {
  return [...document.querySelectorAll('#haku-vuodet input[type=checkbox]')].filter(c => c.checked).map(c => parseInt(c.value, 10));
}
function valitseVuodet(kaikki) { document.querySelectorAll('#haku-vuodet input[type=checkbox]').forEach(c => c.checked = kaikki); }
function tyhjennaSivuhaku() { document.getElementById('haku-sukunimi').value = ''; document.getElementById('haku-tila').innerHTML = '&nbsp;'; valitseVuodet(true); }
function suoritaSivuhaku() {
  const nimi = document.getElementById('haku-sukunimi').value.trim();
  const tila = document.getElementById('haku-tila');
  if (!/^[A-Za-zÅÄÖåäöÉéÜü' -]{2,}$/.test(nimi)) { tila.textContent = 'Kirjoita sukunimi (vähintään kaksi kirjainta, ei numeroita).'; return; }
  const vuodet = valitutVuodet();
  if (!vuodet.length) { tila.textContent = 'Valitse vähintään yksi vuosi.'; return; }
  const naapurit = parseInt(document.getElementById('haku-naapurit').value, 10);
  const tulos = haeSivut(nimi, vuodet, naapurit);
  const { html, osumia } = rakennaTulossivu(nimi, tulos, vuodet, naapurit);
  const w = window.open('', '_blank');
  if (!w) { tila.textContent = 'Selain esti uuden välilehden avaamisen. Salli ponnahdusikkunat tälle sivulle ja yritä uudelleen.'; return; }
  w.document.open(); w.document.write(html); w.document.close();
  tila.textContent = `Tulokset avattiin uuteen välilehteen: ${osumia} osumaa ${vuodet.length} vuoden luetteloista. Voit tehdä tässä uuden haun.`;
}
(function alustaSivuhaku() {
  const box = document.getElementById('haku-vuodet');
  for (const y of Object.keys(HAKEMISTO.vuodet)) {
    const l = document.createElement('label');
    l.innerHTML = `<input type="checkbox" value="${y}" checked> ${y}`;
    box.appendChild(l);
  }
  document.getElementById('haku-sukunimi').addEventListener('keydown', e => { if (e.key === 'Enter') suoritaSivuhaku(); });
})();

// ===================== v10: välilehdet =====================
function naytaTyokalu(mika) {
  document.getElementById('osio-koodit').classList.toggle('piilossa', mika !== 'koodit');
  document.getElementById('osio-haku').classList.toggle('piilossa', mika !== 'haku');
  document.getElementById('nappi-koodit').classList.toggle('aktiivinen', mika === 'koodit');
  document.getElementById('nappi-haku').classList.toggle('aktiivinen', mika === 'haku');
  try { history.replaceState(null, '', mika === 'haku' ? '#sivuhaku' : '#koodit'); } catch (e) {}
  window.scrollTo(0, 0);
}
naytaTyokalu(location.hash === '#koodit' ? 'koodit' : 'haku');
'''

src = open(V9, encoding='utf-8').read()
# otsikko ja versio
src = src.replace('<title>Kuolleiden luetteloiden koodien kääntäjä v9 (1955–1965)', '<title>Kuolleiden luetteloiden koodien kääntäjä ja sivuhaku v10 (1955–1965)')
src = src.replace('<h1>Kuolleiden luetteloiden koodien kääntäjä (1955–1965)<span class="versio">v9</span></h1>',
'''<h1>Kuolleiden luettelot 1955–1965: sivuhaku ja koodien kääntäjä<span class="versio">v10</span></h1>
<p class="ingressi">
Tässä ohjelmassa on kaksi erillistä työkalua Tilastollisen päätoimiston kuolleiden luetteloiden (1955–1965) tutkimiseen:
<b>Sivuhaku</b> auttaa löytämään, minkä vuoden luettelossa ja millä kuvalla sukunimi on.
<b>Koodien tulkinta</b> kääntää luettelon rivin numerokoodit selväkielelle.
Luettelot löydät täältä:
<a href="https://digihakemisto.net/aineisto/1093476813" target="_blank" rel="noopener">https://digihakemisto.net/aineisto/1093476813</a>
</p>
<div class="tyokalut">
  <button type="button" id="nappi-haku" class="aktiivinen" onclick="naytaTyokalu('haku')">Sivuhaku sukunimellä</button>
  <button type="button" id="nappi-koodit" onclick="naytaTyokalu('koodit')">Koodien tulkinta</button>
</div>
<div id="osio-koodit" class="piilossa">''')
src = src.replace('Valitse vuosi, jotta ohjelma osaa tulkita koodit oikein.', 'Valitse tilaston vuosi, jotta ohjelma osaa tulkita koodit oikein. Syötä sitten koodit sopiviin kenttiin.')
# poista v9:n oma ingressi (uusi teksti on yllä)
src = re.sub(r'<p class="ingressi">\s*Tämä ohjelma kääntää Tilastollisen.*?</p>\s*', '', src, count=1, flags=re.S)
# CSS
src = src.replace('</style>', CSS + '</style>', 1)
# sulje osio-koodit ennen footeria ja lisää hakuosio
src = src.replace('\n<footer>', '\n</div><!-- /osio-koodit -->\n' + HAKU_HTML + '\n<footer>', 1)
# JS ennen </script>
i = src.rindex('</script>')
src = src[:i] + HAKU_JS.replace('__DATA__', DATA_JS) + '\n' + src[i:]
open(ULOS, 'w', encoding='utf-8').write(src)
print('kirjoitettu', ULOS, len(src), 'merkkiä;', len(rivit), 'hakemistoriviä')
