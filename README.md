# Mästarjakten

| Fil | Innehåll |
|---|---|
| `info.tex` | Beamer-presentation (16:9) att visa på TV:n |
| `utmaningar.tex` | Alla utmaningar (namn, ikon, instruktion) på ett ställe |
| `uppgifter.tex` | En A4-sida per utmaning + finalen, för utskrift |
| `topplista.tex` | A4 med 5-4-3-2-1-poängplatser för alla utmaningar |
| `start.tex` | Stor grön START-knapp, läggs vid knasregel-högen |
| `knasregler.tex` | Knasregel-kort i pokerformat: två ark, fram- och baksidor (dubbelsidigt) |
| `knasregler-a3.tex` | Samma kort på A3: A4-layouten förstorad (3×3 per ark, kort 8,9×12,4 cm) |
| `knasregler-kort.tex` | Knasregel-korten: text, utseende och baksida (delas av A4 och A3) |
| `settings.tex` | Gemensamma inställningar: sekunder mellan lagen vid finalstart, antal kubbar |
| `tokens.py` | Finalkort + facit till finalen |

Bygg allt med `make` (dokument + finalkort i alla storlekar). Dokumenten hamnar som pdf i projektmappen, resten i `build/`:
```
build/finalkort/   a4/, a3/, a4_poker/, a3_poker/ (finalkort + facit per lag)
build/testsida/    testsidor för dubbelsidig utskrift
build/tv/          mastarjakten.pptx (make phone)
build/utskrift_a4_x-2.5_y-3/   allt korrigerat för den lokala A4-skrivaren (make print-a4)
build/utskrift_a3_x1_y2.5/     finalkort korrigerade för A3-skrivaren (make print-a3)
```

## Att skriva ut

Skriv ut i 100 % skala (inte "anpassa till sida") om inget annat står.

| Vad | Fil | Sidor | Papper | Utskrift | Var |
|---|---|---|---|---|---|
| Testsida för dubbelsidigt | `build/testsida/duplex_test_a3.pdf` / `_a4.pdf` (`make calibrate`) | 1–2 | A3 (eller A4) | dubbelsidigt, långsidan | först, för att mäta förskjutning |
| Finalkort, ett ark per lag | `build/finalkort/a3/tokens_newyear36_6x5_a3_v001.pdf` … `v005.pdf` | 1–2 | A3 | dubbelsidigt, långsidan, färg | laminera, klipp ut 30 kort/lag |
| Facit, ett per lag | samma filer | 3 | A3 eller A4 (anpassa) | enkelsidigt, färg | källaren |
| *Alternativ:* finalkort i pokerformat (6,3×8,8 cm, som knasreglerna) | `build/finalkort/a4_poker/…_v00N.pdf` (`make tokens-poker`) | 1–8 (4 ark), facit 9 | A4 | dubbelsidigt, färg | som ovan |
| *Alternativ:* samma på A3 | `build/finalkort/a3_poker/…_v00N.pdf` | 1–4 (2 ark), facit 5 | A3 | dubbelsidigt, färg | som ovan |
| Knasregler | `knasregler.pdf` | 1–4 | A4 | dubbelsidigt, långsidan, färg | klipp ut 18 kort, högen vid START |
| *Alternativ:* knasregler på A3 (större kort) | `knasregler-a3.pdf` | 1–4 | A3 | dubbelsidigt, långsidan, färg | som ovan |
| START-knapp | `start.pdf` | 1 | A4 | enkelsidigt, färg | vid knasregel-högen |
| Topplista | `topplista.pdf` | 1 | A4 | enkelsidigt | på väggen + penna |
| Översiktsbilden som affisch | `oversikt-a3.pdf` | 1 | A3 | enkelsidigt, färg | på väggen |
| Instruktioner, en per utmaning | `info.pdf` | 16–23 | A4 (anpassa, liggande) | enkelsidigt | vid varje utmaning |
| Finalens instruktion | `uppgifter.pdf` | 9 | A4 | enkelsidigt | vid finalbordet |
| TV-presentation | `info.pdf` (eller `build/tv/mastarjakten.pptx`) | 1–15 | – | visas på TV:n | – |

`uppgifter.pdf` sida 1–8 är samma utmaningsinstruktioner som `info.pdf` 16–23, i stående A4-format. Välj den variant du vill.

Totalt: 5 A3-ark dubbelsidigt (finalkort), 5 facit, 2 A4-ark dubbelsidigt (knasregler) och 11 A4 enkelsidigt.

## Att plocka fram

**Förberedelser**
- Laminator + A3-fickor, sax eller skärmaskin (finalkort, knasregler)
- 5 kuvert eller påsar, ett per lag, märkta med lagfärg (lagens 30 finalkort)
- Tejp eller häftmassa, tuschpennor

**START och topplistan**
- Knasregel-korten i en hög + START-knappen
- Topplistan på väggen + penna
- Lagens kuvert med finalkort bredvid topplistan: klarat lag tar 5 kort ur sitt eget kuvert

**Utmaningarna** (instruktionen tejpas upp vid varje)
- Krypa genom A4: en bunt A4-papper (många försök) och 1–2 saxar
- Länder + Tärning: 2 tärningar (gärna två par)
- Balansboll: innebandyboll och en disk/frisbee; trappan mellan våningarna
- Stapla kubb: 10 kubbar och ett plant golv
- Ballongen i luften: ballonger (+ reserv) och en klocka/timer som inte är någons telefon (knasregel!)
- Vänd filten: en filt som hela laget precis får plats på
- Nerf-burkar: nerf-pistol + pilar, 5 tomma burkar, ett bord eller en pall att ställa dem på
- Pricka 30 sekunder: en klocka/timer som inte är någons telefon (knasregel!)

**Kastlinjer** (nerf och finalen): maskeringstejp för tre linjer, ≤7 år, 8–11 år, 12+ och vuxna

**Finalen**
- Källaren: hink, några tennisbollar, kastlinjer, de 5 facit uppsatta åtskilda (eller i plastfickor)
- Vardagsrummet: en yta per lag för en rad med 30 kort (ca 1,4 m med A3-kort), finalens instruktion
- Klocka/timer för starterna var 30:e sekund

**Övrigt**
- TV + dator/HDMI för `info.pdf`, eller `make phone` → `build/tv/mastarjakten.pptx`: ladda upp till Google Drive, öppna i Google Presentationer och tryck Presentera → casta.
- Pris till vinnarlaget (valfritt)

## Finalkort
```
python tokens.py                    # 6x5 nyårssymboler (newyear36) på A4, lag 1-5
python tokens.py --paper a3         # samma på A3 (för laminering)
python tokens.py --version 2        # bara lag 2
python tokens.py --list             # symbol-set: newyear36, newyear, smileys, animals, letters, shapes
```
En version per lag. Versionen är också slumpfrö, så samma version ger samma kort.
Varje lag har en egen färg (ram runt symbolerna och på facit): 1 röd, 2 blå, 3 grön, 4 orange, 5 lila.
`--cols`, `--rows`, `--aspect` (höjd/bredd) och `--width` ändrar grid och kortformat.
`--poker` ger kort i pokerformat (6,3×8,8 cm) uppdelade på flera ark: 3×3 per A4 (3 ark/lag), 4×4 per A3 (2 ark/lag). En rad med 30 kort blir då ca 1,9 m.

Med `python tokens.py` hamnar resultatet i `build/tokens_<set>_<cols>x<rows>_<paper>_v<NNN>.pdf` (eller `--outdir`); `make` lägger dem i `build/finalkort/<papper>/`. Andra rutnät: `make tokens-5x5` (ursprungliga 28 nyårssymboler) och `make tokens-6x6` hamnar i `build/finalkort/<k>x<r>/`.

1. vågsida, 2. symbolsida, 3. facit.

Skriv ut sida 1–2 dubbelsidigt (vänd längs långsidan) i 100 % skala, och facit separat.
Vid självrättningen vänds korten kring långsidan (som en boksida), inte upp och ner, annars sitter vågorna inte ihop.

## Dubbelsidig utskrift: justera baksidan
Skrivare lägger ofta baksidan någon millimeter fel. Mät först:
```
make calibrate                              # build/testsida/duplex_test_a4.pdf och _a3.pdf
```
Skriv ut testsidan dubbelsidigt, håll den mot ljuset med sida 2 mot dig och läs av var de röda kryssen hamnar på linjalerna (mm).
Använd värdena när du genererar korten:
```
python tokens.py --offset-x 1.5 --offset-y -1
```
För knasregel-korten: sätt samma värden i `\backdx` och `\backdy` i `knasregler.tex` (A4) eller `knasregler-a3.tex` (A3). Korten själva finns i `knasregler-kort.tex`.
Kontrollera korrigeringen med en korrigerad testsida, där kryssen ska hamna på 0:
```
python tokens.py --calibrate --offset-x -2.5 --offset-y -3
```
Med `make` sätts värdena med `OFFSET_X`/`OFFSET_Y` (`make tokens OFFSET_X=0 OFFSET_Y=0`, `make calibrate-check`).
Förskjutningen gäller en viss skrivare och pappersstorlek. A3 har egna värden, `A3_OFFSET_X`/`A3_OFFSET_Y` (uppmätt: 1, 2.5).

`make print-a4` lägger korrigerade A4-filer (finalkort lag 1–5 i båda storlekarna, kontrolltestsida, knasregler) i `build/utskrift_a4_x<OFFSET_X>_y<OFFSET_Y>/`.
`make print-a3` lägger korrigerade A3-finalkort (vanliga och poker), knasregler och kontrolltestsida i `build/utskrift_a3_x<A3_OFFSET_X>_y<A3_OFFSET_Y>/`.
