# Augurk

Gratis receptenapp met een weekmenu op budget en AH-prijzen. Werkt als app op je telefoon (PWA).

## Online zetten (eenmalig, ongeveer 5 minuten)

1. Maak op GitHub een nieuwe, lege repository, bijvoorbeeld `augurk`.
2. Upload alle bestanden uit deze map (ook de verborgen map `.github`).
3. Ga naar **Settings > Pages** en kies bij **Source** voor **GitHub Actions**.
4. Ga naar **Actions > Augurk bouwen en publiceren > Run workflow**.
5. Na een minuut staat de app op `https://JOUWNAAM.github.io/augurk/`.

Op Android open je die link in Chrome en kies je **Toevoegen aan startscherm** of **App installeren**.
Na installatie verschijnt Augurk ook in het deelmenu, zodat je een recepttekst vanuit andere apps kunt delen.

## Prijzen

De workflow draait elke dag en haalt de AH-prijzen op uit de open dataset van
[Checkjebon](https://github.com/supermarkt/checkjebon). `scripts/update_prices.py` kiest per ingrediënt
het goedkoopste passende AH-product. Pas de lijst `CFG` bovenin dat script aan om andere producten te kiezen.
Lokaal testen: `python3 scripts/update_prices.py`.

Prijzen komen uit een dataset die niet van AH zelf is en kunnen per winkel en door bonus afwijken.
Je recepten staan in je browser. Gebruik Back-up en herstel in de app om ze te bewaren.
