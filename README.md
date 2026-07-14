# Šifrovací principy

Terminálový trenažér klasických šifrovacích principů z českých šifrovaček
(morseovka, semafor, vlajková abeceda, braille, číselná abeceda,
binární a ternární čísla, polský kříž, klávesnice, čtverec 25 písmen, …).

Funguje podobně jako trenažéry psaní všemi deseti: každý princip má 100
úrovní a písmena se přidávají postupně — začíná se na třech
nejjednodušších a zhruba každá třetí úroveň (do úrovně 75) představí
jedno nové písmeno. Každá úroveň má viditelný typ:

- **nové písmeno** — úvodní karta ukáže písmeno, jeho kód a vedle něj
  snadno zaměnitelná už naučená písmena pro porovnání; úlohy pak nové
  písmeno silně upřednostňují,
- **procvičování** — naposledy přidaná písmena se objevují častěji,
  prokládaná vším naučeným,
- **opakování** — všechno naučené rovnoměrně; od úrovně 40 se místo
  jednotlivých slov luští dvouslovná a od úrovně 70 tříslovná spojení,
- **slabá místa** — úlohy míří na písmena, která ti aktuálně dělají
  největší potíže.

Úlohy jsou od začátku skutečná česká slova, jakmile je naučená podmnožina
umí poskládat (slovník se předzpracuje při startu aplikace); dokud jich
podmnožina umí méně než 20, doplní se zásoba krátkými náhodnými
skupinami písmen, aby se prvních pár slov nedokola neopakovalo. Už
použitá slova v kole ztrácejí přednost a stejná úloha nikdy nepřijde
dvakrát po sobě. Delší slova přicházejí, hned jak to písmena dovolí. S úrovní roste požadovaná
rychlost. Když kolo (10 úloh) zvládneš dost rychle a přesně, postoupíš
o úroveň. Nikdy nesestupuješ automaticky; úroveň lze ručně snížit nebo
vynulovat.

Implementované principy: **morseovka, braille, semafor, vlajková
abeceda, polský kříž, číselná abeceda, binární a ternární čísla,
čtverec 25 písmen, klávesnice**.

## Spuštění

```sh
uv run sifry
```

## Ovládání

- **přehled**: šipky + Enter otevřou trénink, `m` přepíná směr
  (luštění/šifrování), `+`/`-` ruční změna úrovně, `r` vynulování
  postupu, `s` statistiky (odehraná kola, nejlepší čas, chybovost po
  písmenech), `n` nastavení (délka kola, potřebná úspěšnost), `q` konec
- **trénink (luštění)**: napiš rozluštěný text — jednoslovná úloha se
  vyhodnotí sama, jakmile napíšeš poslední písmeno (Enter není potřeba);
  víceslovná spojení potvrď Enterem; diakritika se nerozlišuje
  (`kun` = `kůň`); po chybě se ukáže správné řešení a pokračuje se až
  Enterem (čas na prohlédnutí se nepočítá); Esc vrátí na přehled
- **trénink (šifrování)**: zobrazí se slovo, napiš jeho zašifrovanou
  podobu; na mezerách kolem oddělovačů nezáleží (`.-/....` = `.- / ....`);
  vlajková abeceda se šifrovat nedá (barvy se nedají napsat)

Oba směry mají oddělený postup. Úlohy se přiklánějí k písmenům, která
ti dělají potíže — chybovost písmene se počítá po dnech a aktuální
skóre je vážený průměr posledních dní (novější dny a dny s více pokusy
mají větší váhu), takže staré chyby postupně vyblednou. Postup se
ukládá do
`~/.local/share/sifry/progress.json`; záloha jde udělat přes
`sifry --export zaloha.json` a obnovit přes `sifry --import zaloha.json`.

## Vývoj

```sh
uv run pytest     # testy
uv run ty check   # typová kontrola
```
