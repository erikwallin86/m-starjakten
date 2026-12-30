# Mästarjakten

| Fil | Innehåll |
|---|---|
| `info.tex` | Beamer-presentation (16:9) att visa på TV:n |
| `utmaningar.tex` | Alla utmaningar (namn, emoji, platser, instruktion) på ett ställe |
| `uppgifter.tex` | En A4-sida per utmaning + finalen, för utskrift |
| `topplista.tex` | A4 med 5-4-3-2-1-poängplatser för alla utmaningar |
| `start.tex` | Stor grön START-knapp, läggs vid knasregel-högen |
| `knasregler.tex` | Knasregel-kort i pokerformat: sida 1 framsidor, sida 2 baksidor (dubbelsidigt) |
| `settings.tex` | Gemensamma inställningar: sekunder mellan lagen vid finalstart, antal kubbar |
| `tokens.py` | Finalkort + facit till finalen |

Kompilera dokumenten:
```
latexmk -pdf info.tex uppgifter.tex topplista.tex knasregler.tex start.tex
```

## Finalkort
```
python tokens.py                    # 5x5 nyårssymboler på A4, lag 1-5
python tokens.py --paper a3         # samma på A3 (för laminering)
python tokens.py --version 2        # bara lag 2
python tokens.py --list             # symbol-set: newyear, smileys, animals, letters, shapes
```
En version per lag. Versionen är också slumpfrö, så samma version ger samma kort.
Varje lag har en egen färg (ram runt symbolerna och på facit): 1 röd, 2 blå, 3 grön, 4 orange, 5 lila.
`--cols`, `--rows`, `--aspect` (höjd/bredd) och `--width` ändrar grid och kortformat.

Resultatet hamnar i `build/tokens_<set>_<cols>x<rows>_<paper>_v<NNN>.pdf`:
1. vågsida, 2. symbolsida, 3. facit.

Skriv ut sida 1–2 dubbelsidigt (vänd längs långsidan) i 100 % skala, och facit separat.
Vid självrättningen vänds korten kring långsidan (som en boksida), inte upp och ner, annars sitter vågorna inte ihop.

## Dubbelsidig utskrift: justera baksidan
Skrivare lägger ofta baksidan någon millimeter fel. Mät först:
```
python tokens.py --calibrate                # build/duplex_test_a4.pdf (--paper a3 för A3)
```
Skriv ut testsidan dubbelsidigt, håll den mot ljuset med sida 2 mot dig och läs av var de röda kryssen hamnar på linjalerna (mm).
Använd värdena när du genererar korten:
```
python tokens.py --offset-x 1.5 --offset-y -1
```
För knasregel-korten: sätt samma värden i `\backdx` och `\backdy` i `knasregler.tex`.
