# Het Spookhuis

[![Een spookhuis met verlichte ramen voor een grote volle maan](lobby/img/spookhuis.jpg)](https://7ucardie.github.io/Games/)

**[Ga naar binnen](https://7ucardie.github.io/Games/)**. Het spookhuis is de lobby van al deze games: achter elke deur in de hal zit er een. Pas op, het huis leeft. Het ademt, knippert en kijkt je na.

[![De hal met deuren, kaarsen en portretten](lobby/img/hal.jpg)](https://7ucardie.github.io/Games/#hal)

## Games

| Game | Map | Direct spelen |
|---|---|---|
| Can We Fix This? | `can-we-fix-this` | [Start](https://7ucardie.github.io/Games/can-we-fix-this/) |

## Besturing van de lobby

- **Buiten:** tik op het huis of op "Ga naar binnen".
- **In de hal:** sleep omhoog of omlaag, scroll, of gebruik W/S om te lopen. Sleep opzij of gebruik A/D om rond te kijken.
- **Spelen:** tik op een deur of op de naam onderaan, en kies "Speel". Met de terugknop van je browser kom je weer in de hal.

## Een game toevoegen

1. Maak een nieuwe map met een unieke naam, in kleine letters met streepjes. Bestaat de naam al, voeg dan een kenmerk toe. Overschrijf nooit een bestaande map.
2. Zet `index.html` direct in die map en gebruik alleen relatieve paden.
3. Gebruik voor opgeslagen scores een sleutel met de mapnaam erin: alle games delen hetzelfde webadres.
4. Voeg een blok toe aan `games.json`. De deur verschijnt dan vanzelf en de gang wordt zo nodig langer.
5. Voeg een regel toe aan de tabel hierboven.

```json
{
  "map": "naam-van-de-map",
  "naam": "Naam op de deur",
  "tekst": "Eén zin over de game.",
  "kleur": "#6fb7ff",
  "plaatje": "lobby/img/naam-van-de-map.jpg"
}
```

`plaatje` mag je weglaten; dan komt de eerste letter van de naam op de deur.

## Lokaal draaien

Start in deze map `python3 -m http.server 8000` en open `http://localhost:8000`. Dubbelklikken op `index.html` werkt niet. Er is geen buildstap.
