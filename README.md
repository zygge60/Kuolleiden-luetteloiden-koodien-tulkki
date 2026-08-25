# Kuolleiden luetteloiden koodien tulkki (1955–1965)

Selaimessa toimiva työkalu, joka kääntää Tilastollisen päätoimiston *Aakkosellisissa luetteloissa koko maan kuolleista* (1955–1965) käytetyt numerokoodit selväkielelle. Työkalu on tarkoitettu erityisesti sukututkijoille ja historiantutkijoille, jotka tulkitsevat digitoituja kuolleiden luetteloita.

Digitoidut luettelot ovat selattavissa Digihakemistossa: <https://digihakemisto.net/aineisto/1093476813>

## Käyttö

Ohjelma on yksi HTML-tiedosto eikä vaadi asennusta, palvelinta tai verkkoyhteyttä – kaikki koodistot on upotettu tiedostoon.

1. Avaa `index.html` selaimessa (tai käytä [GitHub Pages -sivua](https://zygge60.github.io/Suomalaisten-kuolinsyytilastojen-koodien-tulkki/)).
2. Valitse tilaston vuosi. Koodien merkitys ja rivin rakenne vaihtelevat vuosittain, joten vuosi on valittava ensin.
3. Syötä koodit joko **koko rivin tulkintaan** tai yksittäisiin hakukenttiin.

## Ominaisuudet

**Koko rivin tulkinta.** Valitun vuoden mukaan ohjelma näyttää lukuohjeen ja rivimallin sekä rakentaa segmentoidut syöttökentät, jotka vastaavat luettelon rivin rakennetta. Voit syöttää yksittäisen kentän tai koko rivin kerralla, ja ohjelma tulkitsee kaikki kentät taulukoksi. Kentät, joiden koodien merkitystä ei tunneta (esim. juoksevat numerot), on merkitty ohitettaviksi.

**Yksittäiset haut:**

- **Paikkakunta** – kuntakoodi tai kunnan nimi. Nimellä haettaessa näytetään kunnan kaikki koodit eri vuosina; koodilla haettaessa tulos suhteutetaan valittuun vuoteen. Kuntakoodien muoto vaihtelee vuosittain (4–6 merkkiä, vuosina 1964–1965 ensimmäinen merkki voi olla kirjain).
- **Kuolinsyy** – ICD-7-tautiluokituksen mukainen peruskuolemansyy (esim. 002 = keuhkotuberkuloosi). Vuosikohtaiset muodot huomioidaan, mm. puuttuvat etunollat (1959) ja nelimerkkiset koodit (1963–1965, esim. 410X tai 410*).
- **Tapaturmakoodi** – käytetään, kun kuolinsyy on tapaturma (N-koodit 800–999). Ohjelma tuntee kolme eri järjestelmää: vuosien 1955–1958 tyyppi+paikka-koodit, vuoden 1959 oman nelinumeroisen järjestelmän sekä ICD-7:n E-koodit (1960–1965).

Rivin tulkinnassa selviävät lisäksi sukupuoli, siviilisääty ja syntyperä, uskontokunta, ammatti ja ammattiasema, kuolintodistuksen antoperuste, kuolinpäivä ja -kuukausi sekä syntymävuosi. Kaksinumeroisesta syntymävuodesta ohjelma päättelee todennäköisen vuosisadan (1800/1900) mm. siviilisäätykoodin avulla ja laskee vainajan iän.

## Koodistot

Tiedostoon upotetut aineistot:

| Koodisto | Määrä |
|---|---|
| Kuolinsyykoodit (ICD-7) | 802 |
| Tapaturmien E-koodit | 172 |
| Vuoden 1959 tapaturmakoodit | 124 |
| Tapaturmatyypit 1955–1958 | 32 |
| Kuntakoodit | 2 948 |

Lisäksi vuosikohtaiset koodistot sukupuolelle, siviilisäädylle, uskontokunnalle, ammatille ja antoperusteelle.

## Vuosien väliset erot

Luetteloiden rivirakenne muuttui lähes vuosittain: kenttien järjestys, pituudet ja koodijärjestelmät vaihtelevat. Ohjelma sisältää jokaiselle vuodelle 1955–1965 oman rivimallin ja tulkintasäännöt. Joidenkin kenttien (esim. juokseva numero, kuolinpaikka, peruste) koodien merkitystä ei tunneta, ja ne ohitetaan tulkinnassa.

## Tekniikka

Yksi itsenäinen HTML-tiedosto: HTML + CSS + vanilla JavaScript, ei riippuvuuksia. Koodistot ovat tiedostoon upotettuna JSON-rakenteena.

## Lähteet

- Tuomas Salsteen sivu [Kuolleiden luettelot 1955–1970](https://www.tuomas.salste.net/suku/kuolleet.html)
- Tilastollinen päätoimisto: Aakkosellinen luettelo koko maan kuolleista, 1955–1965
- Kuolinsyykoodit perustuvat ICD-7-tautiluokitukseen
