# Kuolleiden luetteloiden koodien tulkki ja sivuhaku (1955–1965)

Selaimessa toimiva työkalu Tilastollisen päätoimiston *Aakkosellisten luetteloiden koko maan kuolleista* (1955–1965) tutkimiseen. Työkalu on tarkoitettu erityisesti sukututkijoille, ja siinä on kaksi erillistä osaa:

- **Sivuhaku sukunimellä** auttaa löytämään, minkä vuoden luettelossa ja millä kuvalla (sivulla) haettu sukunimi on. Haku tulostaa uuteen välilehteen kaikkien valittujen vuosien osumat linkkeineen sekä Digihakemistoon että Kansallisarkiston Astia-palveluun. *(Uutta versiossa 10.)*
- **Koodien tulkinta** kääntää luettelon rivin numerokoodit selväkielelle.

Digitoidut luettelot ovat selattavissa Digihakemistossa: <https://digihakemisto.net/aineisto/1093476813>

## Käyttö

Ohjelma on yksi HTML-tiedosto eikä vaadi asennusta, palvelinta tai verkkoyhteyttä – koodistot ja sivuhakemisto on upotettu tiedostoon (kuvalinkkien avaaminen vaatii tietysti verkkoyhteyden).

1. Avaa `index.html` selaimessa tai käytä [GitHub Pages -sivua](https://zygge60.github.io/Kuolleiden-luetteloiden-koodien-tulkki). Sivu avautuu sivuhakuun; osoitteen perään lisätty `#koodit` avaa suoraan koodien tulkinnan.
2. **Sivuhaku:** kirjoita sukunimi, rajaa tarvittaessa vuodet ja paina *Hae sivut*. Tulokset avautuvat uuteen välilehteen, ja niiden kuvalinkit avautuvat edelleen omiin välilehtiinsä, joten ohjelma jää aina käyttöön uusia hakuja varten.
3. **Koodien tulkinta:** valitse tilaston vuosi ja syötä koodit joko koko rivin tulkintaan tai yksittäisiin hakukenttiin.

## Sivuhaku sukunimellä

### Mihin haku perustuu

Haku perustuu digihakemisto.net-palvelun vapaaehtoisten tekemään indeksiin, jossa jokaisesta luettelon kuvasta on kirjattu tyypillisesti sivun ensimmäinen ja viimeinen sukunimi (esim. "Turunen - Tykkyläinen"). Indeksi on kerätty vuosikerroista K03Ab:487–497 (yhteensä 8 728 kuvaa) ja upotettu ohjelmaan; ohjelma ei hae mitään verkosta hakua tehdessään.

Sukunimelle etsitään kunakin vuonna kuva kolmella tavalla:

1. **Varma osuma:** nimi on kirjoitettu kuvan kuvaukseen.
2. **Aakkosväliosuma:** vuosikerran kuvien alkunimet muodostavat aakkosjärjestyksessä nousevan jonon, ja nimi kuuluu kuvaan, jonka alkunimi on pienempi tai yhtä suuri kuin haettu nimi ja seuraavan kuvan alkunimi suurempi. Jonosta ohitetaan rivit, jotka rikkovat aakkosjärjestyksen (indeksoijan virheet); tämä tehdään pisimmän nousevan osajonon avulla.
3. **Viereiset kuvat** näytetään osuman ympäriltä (oletuksena yksi kumpaankin suuntaan), ja osuman jälkeiset indeksoimattomat kuvat otetaan mukaan, koska nimialue voi jatkua niillä.

### Aineiston erityispiirteet, jotka haku ottaa huomioon

Nämä on selvitetty indeksistä ja tarkistettu alkuperäisistä kuvista (ks. `kuolleiden-hakemisto-laaturaportti.txt`):

- **V ja W.** Vuonna 1955 W on oma kirjaimensa kaikkien V-alkuisten (myös Vä-, Vö-) jälkeen ja ennen Y:tä. Vuosina 1956–1965 W ja V on aakkostettu samana kirjaimena (Vest, West, Vest, West …). Haku rinnastaa V:n ja W:n, joten "Wahlström" ja "Vahlström" antavat saman tuloksen.
- **Yhdysnimet** (Ylä-Outinen, Ala-Krekola, Vähä-Heikkilä …). Vuosina 1955–1962 nimi on luettelossa muodossa "Ylä Outinen" ja aakkostettu niin, että erotin tulee ennen kirjaimia (Yltiö < Ylä Outinen < Yläinen). Vuosina 1963–1965 nimi on kirjoitettu yhteen ("Yläoutinen") ja aakkostettu koko sanana (Yläinen < Yläoutinen). Haku käsittelee kirjoitusasut Ylä-Outinen, Ylä Outinen ja Yläoutinen samana ja käyttää vuosikohtaista aakkostusta.
- **Loppuaakkoset.** Yleensä järjestys on V W Y Z Å Ä Ö, mutta vuonna 1956 Z on ennen Y:tä ja vuonna 1959 sekä Z että Å ovat ennen Y:tä.
- **Indeksoijan `< >`-merkinnät** (Digihakemistossa himmennettynä näkyvä teksti) eivät vaikuta sivun nimialueeseen, mutta niissä mainitut sukunimet löytyvät tarkalla haulla.

### Aineiston rajoitukset

Luettelot on aakkostettu sukunimen mukaan, eikä aakkostus ulotu systemaattisesti etunimiin. Alkuperäisessä aakkostuksessa ja indeksissä on virheitä ja epäsäännöllisyyksiä, ja noin 350 kuvaa on kokonaan ilman indeksointia (eniten vuosina 1958–1963; usein kyse on sivuista, joilla sama sukunimi vain jatkuu). Siksi hakutulos on todennäköisin sivu, ei varma sijainti, ja kuvia kannattaa selata laajemmin kuvaselaimen *Edellinen*/*Seuraava*-painikkeilla. Ohjelma muistuttaa tästä käyttöliittymässä.

## Koodien tulkinta

**Koko rivin tulkinta.** Valitun vuoden mukaan ohjelma näyttää lukuohjeen ja rivimallin sekä rakentaa segmentoidut syöttökentät, jotka vastaavat luettelon rivin rakennetta. Voit syöttää yksittäisen kentän tai koko rivin kerralla, ja ohjelma tulkitsee kaikki kentät taulukoksi. Kentät, joiden koodien merkitystä ei tunneta (esim. juoksevat numerot), on merkitty ohitettaviksi.

**Yksittäiset haut:**

- **Paikkakunta** – kuntakoodi tai kunnan nimi. Nimellä haettaessa näytetään kunnan kaikki koodit eri vuosina; koodilla haettaessa tulos suhteutetaan valittuun vuoteen. Kuntakoodien muoto vaihtelee vuosittain (4–6 merkkiä, vuosina 1964–1965 ensimmäinen merkki voi olla kirjain).
- **Kuolinsyy** – ICD-7-tautiluokituksen mukainen peruskuolemansyy (esim. 002 = keuhkotuberkuloosi). Vuosikohtaiset muodot huomioidaan, mm. puuttuvat etunollat (1959) ja nelimerkkiset koodit (1963–1965, esim. 410X tai 410*).
- **Tapaturmakoodi** – käytetään, kun kuolinsyy on tapaturma (N-koodit 800–999). Ohjelma tuntee kolme eri järjestelmää: vuosien 1955–1958 tyyppi+paikka-koodit, vuoden 1959 oman nelinumeroisen järjestelmän sekä ICD-7:n E-koodit (1960–1965).

Rivin tulkinnassa selviävät lisäksi sukupuoli, siviilisääty ja syntyperä, uskontokunta, ammatti ja ammattiasema, kuolintodistuksen antoperuste, kuolinpäivä ja -kuukausi sekä syntymävuosi. Kaksinumeroisesta syntymävuodesta ohjelma päättelee todennäköisen vuosisadan (1800/1900) mm. siviilisäätykoodin avulla ja laskee vainajan iän.

### Koodistot

Tiedostoon upotetut aineistot:

| Koodisto | Määrä |
|---|---|
| Kuolinsyykoodit (ICD-7) | 802 |
| Tapaturmien E-koodit | 172 |
| Vuoden 1959 tapaturmakoodit | 124 |
| Tapaturmatyypit 1955–1958 | 32 |
| Kuntakoodit | 2 948 |
| Sivuhakemiston rivit (kuvat) | 8 728 |

Lisäksi vuosikohtaiset koodistot sukupuolelle, siviilisäädylle, uskontokunnalle, ammatille ja antoperusteelle.

### Vuosien väliset erot

Luetteloiden rivirakenne muuttui lähes vuosittain: kenttien järjestys, pituudet ja koodijärjestelmät vaihtelevat. Ohjelma sisältää jokaiselle vuodelle 1955–1965 oman rivimallin ja tulkintasäännöt. Joidenkin kenttien (esim. juokseva numero, kuolinpaikka, peruste) koodien merkitystä ei tunneta, ja ne ohitetaan tulkinnassa.

## Tiedostot

| Tiedosto | Tarkoitus |
|---|---|
| `index.html` | Julkaistava ohjelma (versio 10): koodien tulkinta + sivuhaku. Yksi itsenäinen tiedosto. |
| `Kuolleiden luetteloiden koodien kääntäjä v9 (1955–1965).html` | Edellinen versio (vain koodien tulkinta). Toimii `rakenna_v10.py`:n lähtökohtana. |
| `kuolleiden-hakemisto-raaka.json` | Digihakemistosta kerätty indeksi: vuosi, kuvan numero (jakso), sivunumero, Astian tiedostotunnus (fileId) ja indeksoijan kuvaus. `< >`-merkinnät on merkitty `«…»`. Kuvauksista on poistettu etunimet (ks. alla). |
| `kuolleiden-hakemisto-1955-1965.json` | Jäsennetty hakemisto: edellisten lisäksi rivin tyyppi (nimi / tyhjä / etusivu), jäsennetty alku- ja loppunimi, kuvauksessa mainitut nimet, lajitteluavaimet, huomautukset sekä valmiit Digihakemisto- ja Astia-linkit. Tämä data on upotettu `index.html`-tiedostoon. |
| `kuolleiden-hakemisto-1955-1965.csv` | Sama jäsennetty hakemisto taulukkona (puolipiste-eroteltu, UTF-8; avautuu Excelissä). |
| `kuolleiden-hakemisto-laaturaportti.txt` | Jäsennyksen laaturaportti: rivimäärät vuosittain, tyhjät ja etusivukuvat, epäjärjestyksessä olevat rivit, aakkostuskäytäntöjen perustelut ja kuvista tehdyt tarkistukset. |
| `keraa_hakemisto_selaimessa.js` | Selaimen konsolissa ajettava skripti, joka kerää indeksin digihakemisto.net-palvelusta ja tallentaa raakadatan. |
| `jasenna_hakemisto.py` | Jäsentää raakadatan hakemistoksi (JSON + CSV) ja kirjoittaa laaturaportin. |
| `hae_sukunimi.py` | Sivuhaun logiikka Pythonina komentoriviltä käytettäväksi; sama algoritmi kuin `index.html`:n JavaScriptissä. |
| `rakenna_v10.py` | Kokoaa `index.html`:n v9-sivusta ja jäsennetystä hakemistosta. |

### Henkilötiedot: vain sukunimiä

Digihakemiston indeksoijat ovat paikoin kirjoittaneet kuvauksiin sukunimen lisäksi vainajien etunimiä tai niiden alkukirjaimia. Tähän repoon julkaistuista tiedostoista (`index.html`, JSON, CSV, raakadata, laaturaportti) **etunimet ja alkukirjaimet on poistettu** ja korvattu merkillä `…` (esim. `Sukunimi … - Sukunimi …`), jotta koneluettavassa muodossa ei julkaista kokonimiä. Haku ei tarvitse etunimiä, sillä se toimii pelkillä sukunimillä. Poiston tekee `jasenna_hakemisto.py` (funktio `poista_etunimet`) heti raakadatan luettuaan, ja se kirjoittaa siivotun raakadatan takaisin tiedostoon `kuolleiden-hakemisto-raaka.json`. Jos indeksi kerätään uudelleen, sama vaihe toistuu automaattisesti; alkuperäistä etunimellistä raakadataa ei pidä viedä repoon. Poistoheuristiikka tunnistaa etunimen sukunimen jälkeisenä sanana, jolla ei ole sukunimipäätettä; harvinaisessa tapauksessa se voi pudottaa nimilistasta myös aidon sukunimen, mikä ei vaikuta aakkosvälihakuun.

### Linkkien muoto

Jokaisen kuvan tunnistaa Astian `aineistoId`- ja `fileId`-tunnuksista, joista linkit muodostetaan:

- Digihakemisto: `https://digihakemisto.net/item/{aineistoId}/{fileId}/{jakso}`
- Astia: `https://astia.narc.fi/uusiastia/viewer/?fileId={fileId}&aineistoId={aineistoId}`

Vuosikertojen tunnukset: 1955 = 1094354175 (K03Ab:487), 1956 = 1094397511, 1957 = 1094431442, 1958 = 1094475046, 1959 = 1094518641, 1960 = 1094545868, 1961 = 1094574819, 1962 = 1094589872, 1963 = 1094629217, 1964 = 1094666345, 1965 = 1094711825 (K03Ab:497).

### Hakemiston päivittäminen

Hakemisto on tallennettu ohjelmaan kiinteästi, joten Digihakemiston indeksin myöhemmät muutokset eivät vaikuta julkaistuun sivuun. Jos hakemisto halutaan kerätä uudelleen (Python 3, ei ulkoisia kirjastoja):

1. Aja `keraa_hakemisto_selaimessa.js` selaimen konsolissa sivulla <https://digihakemisto.net/aineisto/1093476813>. Selain lataa tiedoston `kuolleiden-hakemisto-raaka.json`; siirrä se tähän kansioon.
2. `python3 jasenna_hakemisto.py` – poistaa etunimet raakadatasta ja tuottaa `kuolleiden-hakemisto-1955-1965.json`, `.csv` ja laaturaportin. **Lue laaturaportti ennen julkaisua**: siitä näkee rivimäärät, tyhjien kuvien määrän ja epäjärjestyksessä olevat rivit, eli sen, ovatko indeksin muutokset parantaneet vai heikentäneet aineistoa.
3. `python3 hae_sukunimi.py Palmunen Ylä-Outinen` – koeajo komentoriviltä; tulostaa osumat ja linkit.
4. `python3 rakenna_v10.py` – kokoaa uuden `index.html`:n (lähteenä v9-tiedosto, kohteena `index.html`; molemmat voi antaa parametreina).

Aakkostuskäytäntöjä koskevat säännöt ovat vakioina `jasenna_hakemisto.py`:n ja `hae_sukunimi.py`:n alussa sekä `rakenna_v10.py`:n JavaScript-osassa (`HAKU_EROTIN_VUOSI`, `HAKU_W_ERILLINEN`, `hakuKirjainjarjestys`).

## Tekniikka

Yksi itsenäinen HTML-tiedosto: HTML + CSS + vanilla JavaScript, ei riippuvuuksia. Koodistot ja sivuhakemisto ovat tiedostoon upotettuna JSON-rakenteena. Sivuhaun tulossivu luodaan selaimessa ja avataan uuteen välilehteen (`window.open`), joten selaimen ponnahdusikkunoiden esto voi vaatia sallimisen tälle sivulle.

## Lähteet

- Tuomas Salsteen sivu [Kuolleiden luettelot 1955–1970](https://www.tuomas.salste.net/suku/kuolleet.html)
- Tilastollinen päätoimisto: Aakkosellinen luettelo koko maan kuolleista, 1955–1965 (Tilastollisen päätoimiston tilastoarkisto, Kansallisarkisto, K03Ab:487–497)
- Sivuhakemisto: digihakemisto.net-palvelun käyttäjien tekemä indeksointi (kerätty 22.9.2026)
- Kuolinsyykoodit perustuvat ICD-7-tautiluokitukseen

## Versiohistoria

- **v10** (2026-09): Sivuhaku sukunimellä; hakemistodata (vain sukunimet), keruu- ja jäsennysskriptit julkaistu.
- **v9**: Koodien tulkinta (koko rivin tulkinta, paikkakunta, kuolinsyy, tapaturmakoodi).


Tekijä: Jari Aro
Sähköposti jari.t.aro@gmail.com
