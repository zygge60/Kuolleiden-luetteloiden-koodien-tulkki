// Kerää digihakemisto.net-palvelun käyttäjäindeksin vuosikerroista K03Ab:487–497 (1955–1965)
// ja tallentaa sen tiedostoksi kuolleiden-hakemisto-raaka.json.
//
// Käyttö: avaa selaimessa https://digihakemisto.net/aineisto/1093476813, avaa selaimen
// kehittäjätyökalujen konsoli (F12 → Console), liitä tämä koodi ja paina Enter.
// Selain lataa tiedoston Lataukset-kansioon. Kopioi se samaan kansioon jasenna_hakemisto.py:n kanssa.
//
// Indeksoijan < >-merkinnät näkyvät sivulla himmennettynä (span.himmea); ne merkitään «...».
(async () => {
  const vols = {1955:1094354175,1956:1094397511,1957:1094431442,1958:1094475046,1959:1094518641,1960:1094545868,
                1961:1094574819,1962:1094589872,1963:1094629217,1964:1094666345,1965:1094711825};
  const out = {haettu: new Date().toISOString(), lahde: 'https://digihakemisto.net/aineisto/1093476813',
               huom: 'Indeksoijan <>-merkinnät (digihakemistossa himmennettynä näkyvä teksti) on merkitty «...»', vuodet: {}};
  const conv = el => { if (!el) return '';
    el.querySelectorAll('span.himmea').forEach(s => s.replaceWith('«' + s.textContent + '»'));
    return el.textContent.replace(/\s+/g, ' ').trim(); };
  for (const [y, id] of Object.entries(vols)) {
    const html = await fetch('/aineisto/' + id).then(r => r.text());
    const doc = new DOMParser().parseFromString(html, 'text/html');
    const rivit = [...doc.querySelectorAll('tr.searchrow')].map(r => {
      const a = r.querySelector('a.aineisto'); const td = r.querySelectorAll('td');
      const h = (a?.getAttribute('href') || '').split('/');   // /item/{aineistoId}/{fileId}/{jakso}
      return {jakso: +td[0]?.textContent.trim(), sivu: conv(td[1]), fileId: h[3] || '', kuvaus: conv(td[2])};
    });
    out.vuodet[y] = {aineistoId: id, rivit};
    console.log(y, rivit.length, 'riviä');
  }
  const blob = new Blob([JSON.stringify(out)], {type: 'application/json'});
  const a = document.createElement('a'); a.href = URL.createObjectURL(blob);
  a.download = 'kuolleiden-hakemisto-raaka.json'; document.body.appendChild(a); a.click();
})();
