#!/usr/bin/env python3
"""Haalt de Albert Heijn-prijzen op uit Checkjebon en schrijft prices.json.

Gebruik:  python3 scripts/update_prices.py [--input supermarkets.json] [--out prices.json]
Zonder --input wordt de dataset van GitHub gedownload (alleen standaardbibliotheek nodig).
Ingrediënten die niet gevonden worden blijven weg. De app valt dan terug op een schatting.
"""
import argparse, json, re, sys, urllib.request, datetime

URL = "https://raw.githubusercontent.com/supermarkt/checkjebon/main/data/supermarkets.json"

# sleutel: (naam-regex, eenheid, min, max)
#  eenheid g/ml/stuks/teentjes rekent de verpakking om naar die eenheid
#  eenheid "each" telt een verpakking als 1 (blik, bloemkool, courgette), min/max in gram
CFG = {
 "pasta": (r"^AH (Macaroni|Penne|Spaghetti|Fusilli)( vlugkokend)?$", "g", 400, 1000),
 "rijst": (r"^AH (Langgraan rijst|Witte snelkook rijst|Witte rijst)$", "g", 400, 1000),
 "aardappelen": (r"^AH Aardappelen? (kruimig|vastkokend|iets kruimig)$", "g", 500, 2000),
 "ui": (r"^AH Gele uien$", "stuks", 3, 30),
 "knoflook": (r"^AH Knoflook$", "teentjes", 1, 100),
 "wortelen": (r"^AH Wortelen$", "g", 300, 1000),
 "tomatenblokjes": (r"^AH (Tomatenblokjes|Tomaten gepeld)$", "each", 350, 450),
 "kidneybonen": (r"^AH Terra Kidneybonen$", "each", 350, 450),
 "kikkererwten": (r"^AH Terra Kikkererwten$", "each", 350, 450),
 "mais": (r"^AH Maiskorrels fris en knapperig$", "each", 300, 450),
 "tonijn": (r"^(AH|Statesman|John West|Princes) Tonijn.* in (water|olie)", "each", 80, 200),
 "linzen": (r"^AH .*rode linzen$", "g", 250, 1000),
 "gehakt": (r"^AH (Gemengd gehakt|Rundergehakt|Half om half gehakt)$", "g", 250, 600),
 "kipfilet": (r"^AH Scharrel (kipfilet( 2 stuks)?|kipdijfilet.*)$", "g", 250, 600),
 "eieren": (r"^AH Scharreleieren( M)?$", "stuks", 6, 12),
 "bloemkool": (r"^AH Bloemkool$", "each", 0, 99999),
 "broccoli": (r"^AH Broccoli$", "each", 300, 600),
 "spinazie": (r"^AH Spinazie$", "g", 300, 800),
 "groentemix": (r"^AH Roerbakgroente (Hollands|Italiaans|Mexicaans)$", "g", 400, 800),
 "courgette": (r"^AH Courgette$", "each", 0, 99999),
 "paprika": (r"^AH Paprika (rood|geel|groen)$", "each", 0, 99999),
 "champignons": (r"^AH (Witte champignons|Champignons)$", "g", 200, 500),
 "spitskool": (r"^AH Spitskool$", "each", 0, 99999),
 "kokosmelk": (r"^(AH Kokosmelk( light)?|Fairtrade Original Kokosmelk( light)?)$", "ml", 150, 600),
 "wraps": (r"^AH Tortilla naturel wraps (large|medium) (\d+) stuks$", "stuks", 4, 20),
 "kaas": (r"^(AH Geraspte kaas.*|De Zaanse Hoeve .* geraspt)$", "g", 100, 400),
 "melk": (r"^AH (Halfvolle|Volle) melk$", "ml", 500, 1500),
 "bloem": (r"^AH Tarwebloem$", "g", 500, 1500),
 "feta": (r"^AH Griekse feta$", "g", 100, 300),
 "zoeteap": (r"^AH Zoete aardappelblokjes$", "g", 300, 700),
 "yoghurt": (r"^AH Yoghurt Griekse stijl( \d+% vet)?$", "g", 400, 700),
 "ketjap": (r"^AH Ketjap manis$", "ml", 200, 1000),
 "couscous": (r"^AH Couscous$", "g", 300, 600),
 "kookroom": (r"^AH Kookroom( 20%)?$", "ml", 150, 300),
 "pesto": (r"^AH (Pesto rosso|Groene pesto)$", "g", 150, 250),
 "mozzarella": (r"^AH Mozzarella$", "g", 100, 300),
 "citroen": (r"^AH Citroen$", "each", 0, 99999),
 "aubergine": (r"^AH Aubergine$", "each", 0, 99999),
 "komkommer": (r"^AH Komkommer$", "each", 0, 99999),
 "cherrytomaten": (r"^AH Cherrytomaten$", "g", 200, 500),
 "noedels": (r"^AH Woknoedels$", "g", 200, 300),
 "gnocchi": (r"^AH Gnocchi$", "g", 400, 600),
}

SIZE = re.compile(r"^(?:ca\.\s*)?([\d.,]+)\s*(kg|g|gram|l|ml|stuks?)$", re.I)

def num(s):
    return float(s.replace(",", "."))

def size_to_unit(name, size, unit):
    """Geeft (aantal in doeleenheid, verpakkingstekst) of None."""
    if unit == "each":
        return (1, size) if size else None
    if unit == "stuks" and re.search(r"(\d+) stuks$", name):
        return (int(re.search(r"(\d+) stuks$", name).group(1)), name.split(" ")[-2] + " stuks")
    if size == "per stuk":
        return (1, "per stuk") if unit in ("stuks", "teentjes") else None
    m = SIZE.match(size.strip())
    if not m:
        return None
    v, u = num(m.group(1)), m.group(2).lower()
    if unit == "g":
        return (v * 1000, size) if u == "kg" else ((v, size) if u in ("g", "gram") else None)
    if unit == "ml":
        return (v * 1000, size) if u == "l" else ((v, size) if u == "ml" else None)
    if unit == "stuks":
        if u.startswith("stuk"): return (v, size)
        if u == "kg": return (v * 8, size)  # ongeveer 8 uien per kilo
    if unit == "teentjes" and u.startswith("stuk"):
        return (v * 10, size)  # een bol heeft ongeveer 10 teentjes
    return None

def in_range(unit, lo, hi, name, size):
    """Controleert de maat voor 'each' en voor eenheden met grenzen."""
    if unit == "each":
        m = SIZE.match((size or "").strip())
        if not m: return size == "per stuk"
        v, u = num(m.group(1)), m.group(2).lower()
        grams = v * 1000 if u in ("kg", "l") else v
        return lo <= grams <= hi
    return True

def build(data):
    ah = next(s for s in data if s["n"] == "ah")["d"]
    out = {}
    for key, (rx, unit, lo, hi) in CFG.items():
        rx = re.compile(rx, re.I)
        opts = {}
        for x in ah:
            if not rx.search(x["n"]): continue
            r = size_to_unit(x["n"], x["s"], unit)
            if not r: continue
            qty, pack = r
            if unit != "each" and not (lo <= qty <= hi): continue
            if not in_range(unit, lo, hi, x["n"], x["s"]): continue
            cur = opts.get(qty)
            if cur is None or x["p"] < cur["p"]:
                opts[qty] = {"n": x["n"], "p": round(x["p"], 2), "pk": qty, "pack": pack, "l": x.get("l", "")}
        if opts:
            lst = sorted(opts.values(), key=lambda o: o["p"] / o["pk"])[:3]
            out[key] = lst
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input")
    ap.add_argument("--out", default="prices.json")
    a = ap.parse_args()
    if a.input:
        data = json.load(open(a.input, encoding="utf-8"))
    else:
        with urllib.request.urlopen(URL, timeout=120) as r:
            data = json.load(r)
    items = build(data)
    if len(items) < 15:
        sys.exit("Te weinig prijzen gevonden (%d). prices.json blijft ongewijzigd." % len(items))
    res = {"updated": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
           "source": "Checkjebon (AH)", "items": items}
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    missing = [k for k in CFG if k not in items]
    print("gevonden:", len(items), "ontbreekt:", ", ".join(missing) or "-")

if __name__ == "__main__":
    main()
