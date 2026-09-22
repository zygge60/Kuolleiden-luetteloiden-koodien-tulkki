# -*- coding: utf-8 -*-
"""Sukunimihaku kuolleiden luetteloiden (1955–1965) hakemistodatasta.
Käyttö: python3 hae_sukunimi.py Palmunen [Virtanen ...]

Logiikka (sama toteutetaan hakukoneen JavaScriptiin):
 1. Varma osuma: nimi on kirjoitettu kuvan kuvaukseen.
 2. Aakkosväliosuma: vuosikerran nimirivit muodostavat nousevan jonon alkunimiä.
    Nimi kuuluu kuvaan, jonka alkunimi <= nimi < seuraavan kuvan alkunimi.
    Rivit, joiden alkunimi rikkoo järjestyksen naapureihin nähden (indeksoijan
    virheet, esim. 'Tuosmanen - Kurala' K-nimien keskellä), ohitetaan jonossa.
 3. Osuman ympäriltä näytetään edellinen ja seuraava kuva (myös tyhjät/epäjärjestysrivit).
"""
import json, sys

ETULIITTEET = ('ala','ali','vähä','iso','uusi','uus','ylä','yli','vanha','keski','etu','taka','sisä','ulko','väli','pikku','suur','pää')
EROTIN_VIIMEINEN_VUOSI = 1962   # ks. jasenna_hakemisto.py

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

def avain(n, vuosi=1955):
    s = n.lower().replace('w', 'v').replace("'", '')
    s = s.replace('-', ' ' if vuosi <= EROTIN_VIIMEINEN_VUOSI else '')
    return kirjainjarjestys(s, vuosi)

W_ERILLINEN_VUODET = {1955}   # W oma kirjain V:n jälkeen, ennen Y:tä; muina vuosina W = V

def avain_w(n, vuosi=1955):
    s = n.lower().replace("'", '')
    s = s.replace('-', ' ' if vuosi <= EROTIN_VIIMEINEN_VUOSI else '')
    return kirjainjarjestys(s, vuosi).replace('w', 'v~')

def avain_vuosi(n, vuosi):
    return avain_w(n, vuosi) if vuosi in W_ERILLINEN_VUODET else avain(n, vuosi)

def muunnelmat(nimi):
    """Haettavan nimen kirjoitusasut: 'Ylä-Outinen', 'Ylä Outinen', 'Yläoutinen' käsitellään samana."""
    n = nimi.strip().replace(' ', '-')
    m = {n}
    if '-' in n:
        m.add(n.replace('-', ''))
    else:
        for p in ETULIITTEET:
            if n.lower().startswith(p) and len(n) >= len(p) + 3:
                m.add(n[:len(p)] + '-' + n[len(p):])
    return m

def jono(rivit_vuosi):
    """Palauttaa niiden nimirivien indeksit, jotka muodostavat pisimmän aakkosjärjestyksessä
    nousevan jonon (LIS). Jonon ulkopuolelle jäävät indeksoijan virheelliset rivit
    (esim. 'Tuosmanen - Kurala' K-nimien keskellä tai 'Y - Z - Å')."""
    idx = [i for i, r in enumerate(rivit_vuosi) if r['tyyppi'] == 'nimi']
    A = [rivit_vuosi[i]['alku_avain'] for i in idx]
    n = len(A)
    if n == 0: return set()
    pituus = [1]*n; edellinen = [-1]*n
    for j in range(n):
        for i in range(j):
            if A[i] <= A[j] and pituus[i] + 1 > pituus[j]:
                pituus[j] = pituus[i] + 1; edellinen[j] = i
    j = max(range(n), key=lambda x: pituus[x])
    ok = set()
    while j != -1:
        ok.add(idx[j]); j = edellinen[j]
    return ok

def hae(data, nimi, naapurit=1):
    tulos = {}
    for y in sorted(data['vuodet']):
        y = int(y)
        rv = [r for r in data['rivit'] if r['vuosi'] == y]
        ok = jono(rv)
        okl = sorted(ok)
        vs = muunnelmat(nimi)
        if y <= EROTIN_VIIMEINEN_VUOSI and ('-' in nimi or ' ' in nimi.strip()):
            vs = {v for v in vs if '-' in v}   # <=1962: käyttäjän antama yhdysnimi aakkostetaan erottimen kanssa
        # ilman viivaa annettu nimi (esim. 'Vähäkungas' tai 'Yläoutinen') haetaan <=1962 molemmissa muodoissa
        avaimet = {avain_vuosi(v, y) for v in vs}
        osumat = {}
        # 1. varmat: nimi mainittu kuvauksessa (myös «...»-merkinnöissä)
        for i, r in enumerate(rv):
            if r['tyyppi'] != 'nimi': continue
            mainitut = [n['nimi'] for n in r['nimet']] + r.get('mainitut', [])
            if any(avain_vuosi(m, y) in avaimet for m in mainitut):
                osumat[i] = 'varma'
        # 2. aakkosväli vuosikerran nousevassa jonossa
        for p, i in enumerate(okl):
            r = rv[i]
            kset = avaimet
            alku = r['alku_avain']
            seur = rv[okl[p+1]]['alku_avain'] if p+1 < len(okl) else '\uffff'
            loppu = r['loppu_avain'] if r['loppu_avain'] <= seur else alku
            if any(alku <= kk < seur or alku <= kk <= loppu for kk in kset):
                osumat.setdefault(i, 'väli')
        # 3. naapurit
        nayta = {}
        for i, laji in osumat.items():
            for j in range(i-naapurit, i+naapurit+1):
                if 0 <= j < len(rv):
                    nayta.setdefault(j, 'naapuri')
            nayta[i] = laji
        tulos[y] = [(rv[j], nayta[j]) for j in sorted(nayta)]
    return tulos

if __name__ == '__main__':
    d = json.load(open('kuolleiden-hakemisto-1955-1965.json', encoding='utf-8'))
    for nimi in sys.argv[1:]:
        print(f'##### {nimi}')
        for y, lst in hae(d, nimi).items():
            print(f'== {y}  ({d["vuodet"][str(y)]["tunnus"]})')
            if not lst: print('   ei osumaa')
            for r, laji in lst:
                print(f"   kuva {r['jakso']:>3}  {laji:8} {r['kuvaus'][:50]:50}  {r['digihakemisto']}  |  {r['astia']}")
