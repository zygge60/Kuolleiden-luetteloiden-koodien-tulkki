# -*- coding: utf-8 -*-
"""Jäsentää digihakemiston käyttäjäindeksin (kuolleiden-hakemisto-raaka.json)
hakukonetta varten: kuolleiden-hakemisto-1955-1965.json ja .csv.

Käyttö:  python3 jasenna_hakemisto.py
"""
import json, re, csv, collections

RAAKA = 'kuolleiden-hakemisto-raaka.json'
ULOS_JSON = 'kuolleiden-hakemisto-1955-1965.json'
ULOS_CSV = 'kuolleiden-hakemisto-1955-1965.csv'
ULOS_RAPORTTI = 'kuolleiden-hakemisto-laaturaportti.txt'

TUNNUKSET = {1955:'K03Ab:487',1956:'K03Ab:488',1957:'K03Ab:489',1958:'K03Ab:490',
             1959:'K03Ab:491',1960:'K03Ab:492',1961:'K03Ab:493',1962:'K03Ab:494',
             1963:'K03Ab:495',1964:'K03Ab:496',1965:'K03Ab:497'}

# Yhdyssukunimien etuliitteet: "Ala-Krekola", "Vähä Koukkula" jne. eivät ole nimivälejä
ETULIITTEET = {'ala','ali','vähä','vaha','iso','uusi','uus','ylä','yla','yli','vanha','keski',
               'etu','taka','sisä','ulko','väli','pikku','suur','pää','yks','von','af','de','van'}

ETUSIVU_SANAT = re.compile(r'kuntaluettelo|tapaturma|ammattiryhmi|väkivaltai|siviilisääty|'
                           r'antoperuste|luokitus|aakkosellinen luettelo|förteckning|^\d{4}$|^►|^--',
                           re.I)
HUOMAUTUKSET = re.compile(r'\b(aakkoset sekaisin|aakkosjärjestyksessä sotkuja|sekaisin|'
                          r'sarakeotsikot(/kolumnrubriker)?|luettelo alkaa\.?|täällä käsin merkityt|'
                          r'puuttuu sivu \d+|\(koodit\)|\(.*?\)|katso .*$|jne\.?|nimiluettelo alkaa,?)', re.I)

def siisti_nimi(s):
    s = s.strip(' .,;:')
    if not s: return ''
    # pienellä alkava -> iso alkukirjain
    if s[0].islower(): s = s[0].upper() + s[1:]
    return s

def nimi_ja_tarkenne(osa):
    """'Sukunimi Etunimi' -> ('Sukunimi','Etunimi'); 'Vähä Sukunimi Etunimi K' -> ('Vähä-Sukunimi','Etunimi K')"""
    osa = osa.strip()
    tok = osa.split()
    if not tok: return '', ''
    # pudota yksittäinen kirjainmerkintä alusta (esim. 'A Ahonen', 'N Nykänen')
    if len(tok) > 1 and len(tok[0]) == 1 and tok[0].isupper() and tok[1][0].isupper():
        tok = tok[1:]
    suku = tok[0]
    i = 1
    if suku.lower() in ETULIITTEET and len(tok) > 1:
        suku = suku + '-' + tok[1]; i = 2
    tarkenne = ' '.join(tok[i:])
    return siisti_nimi(suku), tarkenne.strip(' .')

SUKUNIMIPAATE = re.compile(r"(nen|la|lä|mäki|maki|pää|ranta|niemi|saari|salo|aho|oja|koski|järvi|lahti|son|ström|strom|berg|qvist|kvist|lund|man|holm|fors|vuori|kangas|vaara|talo|maa|ius|us|ell|ér|roos|roth|sten|stedt|blad|felt|gren|dahl|vall|wall|ander|nder|ling|ell)$", re.I)

def erota_viivat(k):
    """Muuttaa nimivälin viivan muotoon ' - ', mutta jättää yhdysnimet ('Ala-Krekola') rauhaan."""
    k = re.sub(r'[–—]', '-', k)
    k = re.sub(r'\s*\.\.\.\s*|\s+\.\s+', ' - ', k)
    def korvaa(m):
        vasen = m.group(1)
        if vasen.lower() in ETULIITTEET:
            return m.group(0)
        return vasen + ' - '
    # sana-sana, kun vasen sana ei ole etuliite; myös 'F-Ahvenainen' (etunimen alkukirjain)
    k = re.sub(r"(?<![A-Za-zÅÄÖåäö'-])([A-ZÅÄÖa-zåäö][a-zåäö']*|[A-ZÅÄÖ]\.?)-(?=([A-ZÅÄÖ][a-zåäö']))", korvaa, k)
    k = re.sub(r'\s+-\s*|\s*-\s+', ' - ', k)
    return k.strip()

# Yhdysnimien aakkostus luetteloissa (havainto indeksistä ja kuvista, ks. laaturaportti):
#  1955–1962: nimi on tulostettu "Ylä Outinen" (1962: käsin lisätty viiva) ja aakkostettu niin,
#             että erotin tulee ennen kirjaimia: Yltiö < Ylä Outinen < Yläinen.
#  1963–1965: nimi on tulostettu yhteen "Yläoutinen" ja aakkostettu koko sanana: Yläinen < Yläoutinen.
YHDYSVIIVA_EROTIN_VIIMEINEN_VUOSI = 1962

# Loppuaakkosten järjestys: normaalisti ... V W Y Z Å Ä Ö. Poikkeukset (indeksin ja kuvien perusteella):
#  1956: Z on ennen Y:tä (kuva 684: Väänänen … Zagurski-Zweigelt, Yhtiö-Ylen)
#  1959: Z ja Å ovat ennen Y:tä (kuvat 746–747: Väätänen, Zamjatnen-Zittling, Åbbans-Åström, Yhtiö-Yli-Keturi;
#        indeksoijan huomautus "Å- katso ennen Y:tä, Z:n jälkeen")
def kirjainjarjestys(s, vuosi):
    if vuosi == 1956:
        s = s.replace('z', 'x~')
    elif vuosi == 1959:
        s = s.replace('z', 'x~1').replace('å', 'x~2')
    return s.replace('å', '{').replace('ä', '|').replace('ö', '}')

def avain(nimi, vuosi=1955):
    """Lajitteluavain suomalaiseen aakkosjärjestykseen (w = v). Yhdysnimen erotin
    vuosikerran käytännön mukaan: <=1962 erotin (välilyönti) lajittuu ennen kirjaimia, >=1963 ohitetaan."""
    s = nimi.lower().replace('w','v').replace("'", '')
    s = s.replace('-', ' ' if vuosi <= YHDYSVIIVA_EROTIN_VIIMEINEN_VUOSI else '')
    return kirjainjarjestys(s, vuosi)

# W:n aakkostus: vuonna 1955 W on oma kirjain V:n (myös Vä-, Vää-) jälkeen ja ennen Y:tä
# ("Väärälä - Wahlström", ..., "Winter - Yli-Kleemola"); 1956–1965 W = V (Wegelius-Weide, Weidenbach-Vellonen).
W_ERILLINEN_VUODET = {1955}

def avain_w(nimi, vuosi=1955):
    """Avain, jossa W on oma kirjain V:n jälkeen ja ennen Y:tä (vuosi 1955)."""
    s = nimi.lower().replace("'", '')
    s = s.replace('-', ' ' if vuosi <= YHDYSVIIVA_EROTIN_VIIMEINEN_VUOSI else '')
    return kirjainjarjestys(s, vuosi).replace('w','v~')

def avain_vuosi(nimi, vuosi):
    return avain_w(nimi, vuosi) if vuosi in W_ERILLINEN_VUODET else avain(nimi, vuosi)

def jasenna_osa(osa):
    """Yksi viivalla erotettu osa: 'Sukunimi, Etunimi' / 'Sukunimi Etunimi' / 'Lindroos, Lindroth' / 'Halme Halonen'.
    Palauttaa listan {nimi, tarkenne}."""
    tulos = []
    palat = [p.strip(' .') for p in re.split(r'\s*,\s*', osa) if p.strip(' .')]
    if not palat: return tulos
    s, t = nimi_ja_tarkenne(palat[0])
    if not s or len(s) < 2: return tulos
    # 'Halme Halonen' / 'Grönlund Grönroos': kaksi sukunimeä ilman viivaa
    if t and ' ' not in t and t[0].isupper() and SUKUNIMIPAATE.search(t) and avain(t) > avain(s):
        tulos.append({'nimi': s, 'tarkenne': ''}); tulos.append({'nimi': siisti_nimi(t), 'tarkenne': ''})
    else:
        tulos.append({'nimi': s, 'tarkenne': t})
    for p in palat[1:]:
        s2, t2 = nimi_ja_tarkenne(p)
        if not s2 or len(s2) < 2: continue
        # 'Sukunimi, Etunimi' -> pilkun jälkeinen on etunimi: aakkosjärjestyksen vastainen tai alkukirjainlyhenne
        if (avain(s2) < avain(tulos[-1]['nimi']) and not tulos[-1]['tarkenne']) or re.search(r'\b[A-ZÅÄÖ]\.?$', p) and not SUKUNIMIPAATE.search(s2):
            tulos[-1]['tarkenne'] = (s2 + ' ' + t2).strip()
        else:
            tulos.append({'nimi': s2, 'tarkenne': t2})
    return tulos

ANNOTAATIO = re.compile(r'sekaisin|sotkuja|sarakeotsik|kolumnrubrik|katso|puuttuu|tyhjä|luettelo alkaa|kuntaluettelo|'
                        r'tapaturma|ammattiryhm|itsemurha|myös |tautiluokitus|numero|käsin merkityt', re.I)

def nimilista_himmeasta(teksti):
    """Poimii «...»-merkinnästä sukunimet (vain tarkkaa hakua varten)."""
    if ANNOTAATIO.search(teksti): return []
    nimet = []
    for pala in re.split(r'\s*,\s*', teksti):
        pala = pala.strip(' .')
        if not pala: continue
        for osa in re.split(r'\s+-\s*|\s*-\s+', pala):
            s, t = nimi_ja_tarkenne(osa)
            if s and s[0].isupper() and len(s) > 1: nimet.append(s)
    return nimet

def jasenna(kuvaus):
    r = {'tyyppi':'nimi','alku':None,'loppu':None,'nimet':[],'mainitut':[],'huom':'','kollaatio':'v=w'}
    k = kuvaus.strip()
    if not k:
        r['tyyppi'] = 'tyhja'; return r
    # «...» = indeksoijan <>-merkintä: ei vaikuta alku/loppu-väliin, mutta nimet otetaan talteen tarkkaa hakua varten
    himmeat = re.findall(r'«(.*?)»', k)
    ulko = re.sub(r'\s+', ' ', re.sub(r'«.*?»', ' ', k)).strip(' .,')
    if himmeat:
        if re.fullmatch(r'[A-ZÅÄÖ]?', ulko) and any(nimilista_himmeasta(h) for h in himmeat):
            # 'S «Salin, Salko, ...»' -> nimilista on varsinainen kuvaus
            k = ', '.join(h for h in himmeat if nimilista_himmeasta(h))
        else:
            k = ulko
            for h in himmeat:
                nimet_h = nimilista_himmeasta(h)
                if nimet_h: r['mainitut'].extend(nimet_h)
                else: r['huom'] = (r['huom'] + '; ' + h.strip()).strip('; ')
        if not k or re.search(r'kuntaluettelo|tapaturma|ammattiryhm', r['huom'], re.I):
            r['tyyppi'] = 'tyhja' if r['huom'].lower() == 'tyhjä' else 'etusivu'; return r
    if re.match(r'kuntaluettelo', k, re.I) or (ETUSIVU_SANAT.search(k) and not re.match(r'^[A-ZÅÄÖ][a-zåäö]+\s?-\s?[A-ZÅÄÖ]', k)):
        r['tyyppi'] = 'etusivu'; return r
    huom = HUOMAUTUKSET.findall(k)
    if huom: r['huom'] = (r['huom'] + '; ' + '; '.join((h[0] if isinstance(h, tuple) else h).strip() for h in huom)).strip('; ')
    k = HUOMAUTUKSET.sub(' ', k)
    k = re.sub(r'\bmyös\b.*$', '', k, flags=re.I).strip()
    k = re.sub(r'\s+', ' ', k).strip(' .,')
    if not k:
        r['tyyppi'] = 'etusivu'; return r
    # 'Y - Z - Å': sivulla on Y:n loppu, Z ja Å:n alku -> väli 'Y:n lopusta' Å:han
    m = re.fullmatch(r'([A-ZÅÄÖ])(?:\s*-\s*([A-ZÅÄÖ]))+', k)
    if m:
        kirjaimet = re.findall(r'[A-ZÅÄÖ]', k)
        r['nimet'] = [{'nimi': c, 'tarkenne': ''} for c in kirjaimet]
        r['alku'], r['loppu'] = kirjaimet[0] + '…', kirjaimet[-1] + '…'
        r['alku_tarkenne'] = r['loppu_tarkenne'] = ''
        r['kirjainvali'] = True
        r['huom'] = (r['huom'] + '; kirjainväli ' + k).strip('; ')
        return r
    k = erota_viivat(k)
    avoin_loppu = k.endswith('-')
    osat = [o for o in k.split(' - ') if o.strip()]
    nimet = []
    for o in osat:
        nimet.extend(jasenna_osa(o))
    if not nimet:
        r['tyyppi'] = 'etusivu'; return r
    # 'Sukunimi Etunimi - Etunimi': loppuosa on pelkkä etunimi
    if len(osat) >= 2 and len(nimet) >= 2 and nimet[0]['tarkenne'] \
       and avain(nimet[-1]['nimi']) < avain(nimet[0]['nimi']) and not SUKUNIMIPAATE.search(nimet[-1]['nimi']):
        nimet[-1] = {'nimi': nimet[0]['nimi'], 'tarkenne': (nimet[-1]['nimi'] + ' ' + nimet[-1]['tarkenne']).strip()}
    r['nimet'] = nimet
    r['alku'] = nimet[0]['nimi']
    r['loppu'] = None if avoin_loppu else nimet[-1]['nimi']
    r['alku_tarkenne'] = nimet[0]['tarkenne']
    r['loppu_tarkenne'] = nimet[-1]['tarkenne'] if r['loppu'] else ''
    return r

def osats(s): return s.strip()


# ---------------------------------------------------------------------------
# Etunimien poisto: julkaistavaan dataan jätetään vain sukunimet. Indeksoijat ovat
# paikoin kirjoittaneet kuvauksiin myös etunimiä ("Sukunimi Etunimi - Sukunimi Etunimi");
# ne korvataan merkillä "…". Haku ei tarvitse etunimiä.
# ---------------------------------------------------------------------------
ETUNIMI_SAILYTA = {'von', 'v', 'af', 'de', 'van', 'ja'}

# Tarkenteessa oleva sana tulkitaan sukunimeksi vain, jos se on riittävän pitkä ja päättyy selvään
# sukunimipäätteeseen (lyhyet tai -us/-man-loppuiset etunimet eivät kelpaa).
TARKENNE_SUKUNIMI = re.compile(r".{3,}(nen|la|lä|mäki|pää|ranta|niemi|saari|salo|aho|oja|koski|järvi|lahti|son|ström|berg|qvist|kvist|lund|holm|fors|vuori|kangas|vaara|talo|maa|roos|roth|stedt|blad|felt|gren|dahl|vall|wall|ander)$", re.I)

def tarkenne_ilman_etunimia(t):
    """'Etunimi' -> '…'; 'Etunimi J' -> '…'; 'Etunimi Toinensukunimi' -> '… Toinensukunimi'; 'von' -> 'von'; '' -> ''"""
    if not t: return ''
    ulos = []
    for tok in t.replace('.', '').split():
        if tok in ETUNIMI_SAILYTA or tok in ('…', '‹'):     # pienellä kirjoitetut von, v, af, de, ja
            ulos.append(tok)
        elif tok[0].isupper() and len(tok) >= 6 and TARKENNE_SUKUNIMI.search(tok):
            ulos.append(tok)          # näyttää sukunimeltä (Palander, Grönroos, Kujanpää)
        elif ulos and ulos[-1] in ('…', '‹'):
            continue
        else:
            ulos.append('…')
    return ' '.join(ulos)

def _pilkku_etunimi(m):
    """'Sukunimi, Etunimi' -> 'Sukunimi ‹' kun pilkun jälkeinen sana on etunimi (ei sukunimipäätettä,
    aakkosissa ennen sukunimeä). Sisäinen merkki ‹ muutetaan lopuksi merkiksi …"""
    suku, etu = m.group(1), m.group(2)
    if SUKUNIMIPAATE.search(etu) or avain(etu) >= avain(suku):
        return m.group(0)
    return suku + ' ‹'

def siivoa_nimiteksti(teksti):
    """Rakentaa nimitekstin uudelleen pelkin sukunimin. Säilyttää muodon 'A - B' / 'A, B, C' / 'A -'.
    Etunimet korvataan merkillä …"""
    t = teksti.strip()
    if not t: return t
    avoin = t.endswith('-')
    t = t.rstrip(' -')
    t = re.sub(r'\s*/\s*', ', ', t)            # 'Zagurski - Zweigelt / Yhtiö - Ylen'
    t = re.sub(r"([A-ZÅÄÖ][a-zåäö'-]+), ([A-ZÅÄÖ][a-zåäö]+)(?: [A-ZÅÄÖ]\.?)*(?=\s*-|,|$)", _pilkku_etunimi, t)
    k = erota_viivat(t)
    ulos_items = []
    for item in k.split(','):
        item = item.strip(' .')
        if not item: continue
        osat = []
        for o in item.split(' - '):
            o = o.strip()
            if not o: continue
            s_, tk = nimi_ja_tarkenne(o)
            if not s_: continue
            tk = tk.replace('.', '').strip()
            # 'Sukunimi Etunimi - Etunimi' / 'Sukunimi Etunimi M - Etunimi A': loppuosa on etunimi, kun edellisellä
            # osalla oli välilyönnillä erotettu etunimi (…), ei pilkulla erotettu (‹)
            if osat and not SUKUNIMIPAATE.search(s_) and re.fullmatch(r'([A-ZÅÄÖ] ?)*', tk) \
               and osat[-1].endswith('…') and avain(s_) < avain(osat[-1].split()[0]):
                osat.append(osat[-1].split()[0] + ' …'); continue
            osat.append((s_ + ' ' + tarkenne_ilman_etunimia(tk)).strip())
        if osat: ulos_items.append(' - '.join(osat))
    r = ', '.join(ulos_items).replace('‹', '…')
    if avoin: r += ' -'
    return r

def siivoa_himmea(h):
    """«...»-merkintä: nimilista -> sukunimet; yksittäinen etunimi -> poistetaan; huomautus -> etunimet pois."""
    h = h.strip()
    if not h: return None
    if ANNOTAATIO.search(h):
        # 'myös Sukunimi Etunimi ja Etunimi' -> 'myös Sukunimi …'
        return re.sub(r'\b([A-ZÅÄÖ][a-zåäö]+) ([A-ZÅÄÖ][a-zåäö]+)(( ja | )[A-ZÅÄÖ][a-zåäö]+)*', r'\1 …', h)
    nimet = nimilista_himmeasta(h)
    if not nimet: return h
    if len(nimet) == 1 and ' ' not in h.strip() and not SUKUNIMIPAATE.search(nimet[0]):
        return None                      # yksittäinen etunimi («Etunimi») -> pois
    return siivoa_nimiteksti(h)

def poista_etunimet(kuvaus):
    """Palauttaa kuvauksen ilman etunimiä. Etusivu- ja tyhjät kuvaukset palautetaan sellaisinaan."""
    k = kuvaus.strip()
    if not k: return kuvaus
    himmeat = re.findall(r'«(.*?)»', k)
    ulko = re.sub(r'\s+', ' ', re.sub(r'«.*?»', ' ', k)).strip(' .,')
    if re.match(r'kuntaluettelo', ulko, re.I) or (ETUSIVU_SANAT.search(ulko) and not re.match(r'^[A-ZÅÄÖ][a-zåäö]+\s?-\s?[A-ZÅÄÖ]', ulko)):
        return kuvaus
    if re.fullmatch(r'([A-ZÅÄÖ])(?:\s*-\s*([A-ZÅÄÖ]))+', ulko):
        return kuvaus                    # 'Y - Z - Å'
    huomat = [(h[0] if isinstance(h, tuple) else h).strip() for h in HUOMAUTUKSET.findall(ulko)]
    nimiosa = HUOMAUTUKSET.sub(' ', ulko)
    nimiosa = re.sub(r'\bmyös\b.*$', '', nimiosa, flags=re.I)
    nimiosa = re.sub(r'\s+', ' ', nimiosa).strip(' .,')
    if re.fullmatch(r'[A-ZÅÄÖ]?', nimiosa):
        uusi = nimiosa                   # 'S «Salin, ...»'
    else:
        uusi = siivoa_nimiteksti(nimiosa)
    if huomat: uusi = (uusi + ' ' + ' '.join(huomat)).strip()
    for h in himmeat:
        sh = siivoa_himmea(h)
        if sh: uusi = (uusi + ' «' + sh + '»').strip()
    return uusi

def siivoa_raaka(d):
    """Poistaa etunimet raakadatasta paikan päällä. Palauttaa muutettujen rivien määrän."""
    n = 0
    for y, v in d['vuodet'].items():
        for r in v['rivit']:
            uusi = poista_etunimet(r['kuvaus'])
            if uusi != r['kuvaus']:
                r['kuvaus'] = uusi; n += 1
            if r.get('sivu') and re.search(r'[A-Za-zåäöÅÄÖ]{2,}', r['sivu']):
                r['sivu'] = ''; n += 1   # sivunumerokenttään kirjoitettu nimi -> pois
    d['etunimet_poistettu'] = True
    d['huom_etunimet'] = 'Kuvauksista on poistettu etunimet ja alkukirjaimet (korvattu merkillä …); vain sukunimet on säilytetty.'
    return n

def main():
    d = json.load(open(RAAKA, encoding='utf-8'))
    muutettu = siivoa_raaka(d)
    for _ in range(5):                       # toista, kunnes tulos ei enää muutu
        lisa = siivoa_raaka(d)
        if not lisa: break
        muutettu += lisa
    if muutettu:
        json.dump(d, open(RAAKA, 'w', encoding='utf-8'), ensure_ascii=False)
        print(f'Etunimet poistettu raakadatasta: {muutettu} riviä muutettu, {RAAKA} kirjoitettu uudelleen.')
    rivit = []; vuodet = {}
    for y, v in sorted(d['vuodet'].items()):
        y = int(y); aid = v['aineistoId']
        vuodet[y] = {'tunnus': TUNNUKSET[y], 'aineistoId': aid, 'kuvia': len(v['rivit']),
                     'w_aakkostus': 'W oma kirjain V:n jälkeen, ennen Y:tä' if y in W_ERILLINEN_VUODET else 'W = V',
                     'yhdysnimet': 'erotin ennen kirjaimia (Ylä Outinen < Yläinen)' if y <= YHDYSVIIVA_EROTIN_VIIMEINEN_VUOSI else 'yhteen kirjoitettuna (Yläinen < Yläoutinen)',
                     'digihakemisto': f'https://digihakemisto.net/aineisto/{aid}',
                     'astia': f'https://astia.narc.fi/uusiastia/kortti_aineisto.html?id={aid}'}
        for r in v['rivit']:
            j = jasenna(r['kuvaus'])
            rivit.append({'vuosi': y, 'jakso': r['jakso'], 'sivu': r['sivu'], 'fileId': r['fileId'],
                          'kuvaus': r['kuvaus'], **j,
                          'digihakemisto': f"https://digihakemisto.net/item/{aid}/{r['fileId']}/{r['jakso']}",
                          'astia': f"https://astia.narc.fi/uusiastia/viewer/?fileId={r['fileId']}&aineistoId={aid}"})
    # avoin loppu ('Hyttinen -') -> seuraavan nimirivin alku
    for i, r in enumerate(rivit):
        if r['tyyppi'] == 'nimi' and r['loppu'] is None:
            for n in rivit[i+1:i+4]:
                if n['vuosi'] == r['vuosi'] and n['tyyppi'] == 'nimi':
                    r['loppu'] = n['alku']; r['huom'] = (r['huom'] + '; loppu päätelty seuraavasta kuvasta').strip('; '); break
            if r['loppu'] is None: r['loppu'] = r['alku']
    for r in rivit:
        if r['tyyppi'] == 'nimi':
            y = r['vuosi']
            r['kollaatio'] = 'w erillinen' if y in W_ERILLINEN_VUODET else 'v=w'
            if r.get('kirjainvali'):
                # 'Y…' = kaikkien Y-nimien jälkeen, 'Å…' = Å-nimien alku
                a = avain_vuosi(r['alku'][0], y) + '~~'; l = avain_vuosi(r['loppu'][0], y)
            else:
                a, l = avain_vuosi(r['alku'], y), avain_vuosi(r['loppu'], y)
            if a > l:
                r['kollaatio'] += ', käännetty'; a, l = l, a
                r['alku'], r['loppu'] = r['loppu'], r['alku']
                r['huom'] = (r['huom'] + '; alku ja loppu vaihdettu (indeksissä väärinpäin)').strip('; ')
            r['alku_avain'] = a; r['loppu_avain'] = l
    ulos = {'meta': {'lahde': d['lahde'], 'haettu': d['haettu'], 'kuvaus':
            'Digihakemiston käyttäjäindeksi: Tilastollinen päätoimisto, aakkosellinen luettelo koko maan kuolleista 1955–1965 (K03Ab:487–497). '
            'Kuvaus-sarake on vapaaehtoisten kirjoittama sukunimiväli; alku/loppu on siitä koneellisesti jäsennetty.'},
            'vuodet': vuodet, 'rivit': rivit}
    json.dump(ulos, open(ULOS_JSON, 'w', encoding='utf-8'), ensure_ascii=False, indent=None, separators=(',',':'))
    with open(ULOS_CSV, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f, delimiter=';')
        w.writerow(['vuosi','jakso','sivu','fileId','tyyppi','alku','loppu','nimet','mainitut','kollaatio','huom','kuvaus','digihakemisto','astia'])
        for r in rivit:
            w.writerow([r['vuosi'], r['jakso'], r['sivu'], r['fileId'], r['tyyppi'], r['alku'] or '', r['loppu'] or '',
                        ' | '.join((n['nimi'] + (' ' + n['tarkenne'] if n['tarkenne'] else '')) for n in r['nimet']),
                        ' | '.join(r.get('mainitut',[])), r.get('kollaatio',''), r['huom'], r['kuvaus'], r['digihakemisto'], r['astia']])
    # laaturaportti
    L = []
    L.append(f"Rivejä yhteensä: {len(rivit)}")
    tyypit = collections.Counter(r['tyyppi'] for r in rivit); L.append(f"Tyypit: {dict(tyypit)}")
    L.append("\nVuosittain (kuvia / nimirivejä / tyhjiä / etusivuja / epäjärjestys):")
    for y in vuodet:
        rr = [r for r in rivit if r['vuosi'] == y]
        nim = [r for r in rr if r['tyyppi'] == 'nimi']
        epaj = sum(1 for a, b in zip(nim, nim[1:]) if b['alku_avain'] < a['alku_avain'])
        L.append(f"  {y}: {len(rr)} / {len(nim)} / {sum(r['tyyppi']=='tyhja' for r in rr)} / {sum(r['tyyppi']=='etusivu' for r in rr)} / {epaj}")
    L.append("\nEsimerkkejä huomautuksellisista riveistä:")
    for r in [r for r in rivit if r['huom']][:15]: L.append(f"  {r['vuosi']} kuva {r['jakso']}: '{r['kuvaus']}' -> {r['alku']} … {r['loppu']} [{r['huom']}]")
    L.append("\nYhdysnimien aakkostus (Ylä-Outinen jne.): 1955–1962 erotin ennen kirjaimia ('Ylä Outinen' < 'Yläinen'; 1962 viiva lisätty käsin), "
             "1963–1965 yhteen kirjoitettuna ja koko sanan mukaan ('Yläinen' < 'Yläoutinen'). Indeksin todisteet: "
             "1955 k.747 'Vähä-Rantala - Vähäkungas' ennen 'Vähälahti'; 1956 k.687 'Ylä Pöntinen' ennen 'Yläjääski'; "
             "1962 k.812–814 'Yli-Kuha', 'Yli-Kulju' ennen 'Ylikoski'; 1965 k.15 lista 'Ala Jakku, Alajoki, Ala Juuma, Alajärvi' (erotin ohitettu).")
    YV = re.compile(r'\b(Ala|Ali|Ylä|Yli|Vähä|Iso|Uusi|Uus|Vanha|Keski) [A-ZÅÄÖ]'); YH = re.compile(r'\b(Ala|Ali|Ylä|Yli|Vähä|Iso|Uusi|Uus|Vanha|Keski)-[A-ZÅÄÖ]')
    L.append("Yhdysnimiesiintymät indeksissä (välilyönnillä / viivalla): " + ', '.join(
        f"{y}: {sum(1 for r in rivit if r['vuosi']==y and YV.search(r['kuvaus']))}/{sum(1 for r in rivit if r['vuosi']==y and YH.search(r['kuvaus']))}" for y in vuodet))
    L.append("Kuvista tarkistettu (22.9.2026): 1955 k.754 V…Vö-nimet, sitten Waarala, Wacklin, Wahlberg (W oma kirjain V:n jälkeen); "
             "1956 k.650 Veilanti, Weinstein, Weissenberg, Veivo (W = V); 1965 k.812 Vest/West vuorottelevat (W = V); "
             "1957 k.783 s.771: Ylivieto, Ylä Ajos, Ylä Herttuala, …, Ylä Outinen, Ylä Peltomaa (erotin ennen kirjaimia); "
             "1964 k.806: Ylänne, Ylänousiala, Yläoutinen (3 riviä), Yläperäinen (yhteen kirjoitettuna, koko sanan mukaan).")
    L.append("Loppuaakkoset: normaalisti V W Y Z Å Ä Ö; 1956 Z ennen Y:tä (k.684); 1959 Z ja Å ennen Y:tä (k.746–747, indeksoijan huomautus). "
             "Ä ja Ö ovat kaikkina vuosina omia kirjaimia Y:n/Å:n jälkeen (Hyvönen … Häkkinen joka vuosi).")
    L.append("\nKollaatiot: " + str(collections.Counter(r['kollaatio'] for r in rivit if r['tyyppi']=='nimi')))
    L.append("\nRivit, joissa alku ja loppu oli väärinpäin (vaihdettu):")
    for r in rivit:
        if 'käännetty' in r.get('kollaatio',''):
            L.append(f"  {r['vuosi']} kuva {r['jakso']}: '{r['kuvaus']}' -> {r['alku']} … {r['loppu']}")
    L.append("\nW:n aakkostus: 1955 W on oma kirjain V:n jälkeen ja ennen Y:tä (kuvat 754–760: 'Väärälä - Wahlström' ... 'Winter - Yli-Kleemola'); "
             "1956–1965 W = V (esim. 1956 'Wegelius-Weide', 'Weidenbach- Vellonen'; 1965 'Vesalainen - Wessman', 'Wessman - Vesterinen').")
    open(ULOS_RAPORTTI, 'w', encoding='utf-8').write('\n'.join(L))
    print('\n'.join(L[:16]))

if __name__ == '__main__':
    main()
