# Mästarjakten

| Fil | Innehåll |
|---|---|
| `info.tex` | Beamer-presentation (16:9) att visa på TV:n |
| `uppgifter.tex` | En sida per utmaning + finalen |
| `topplista.tex` | A4 med 5-4-3-2-1-poängplatser för alla utmaningar |
| `knasregler.tex` | Knasregel-kort att klippa ut |
| `settings.tex` | Gemensamma inställningar: sekunder per poäng, max försprång, tider |
| `tokens.py` | Token-kort + facit till finalen |

Kompilera dokumenten:
```
latexmk -pdf info.tex uppgifter.tex topplista.tex knasregler.tex
```

## Token-kort
```
python tokens.py --list                                   # symbol-set: newyear (default), smileys, animals, letters, shapes
python tokens.py --paper a3 --version 1 2 3 4               # 5x5 är default; --cols/--rows/--aspect finns
```
En version per lag. Versionen är också slumpfrö, så samma version ger samma kort.
Resultatet hamnar i `build/tokens_<set>_<cols>x<rows>_<paper>_v<NNN>.pdf`:
1. vågsida, 2. symbolsida, 3. facit.

Skriv ut sida 1–2 dubbelsidigt (vänd längs långsidan) i 100 % skala, och facit separat.
Korten ska vändas åt sidan (som en boksida) för att vågorna ska sitta ihop.
