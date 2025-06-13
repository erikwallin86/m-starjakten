Generera sinus-vågor genom
```
 python tokens2.py
```

Flytta de genererade pdf-filerna till mappen 'split'
```
mkdir split
mv *.pdf split/
```

Kör gen4.py för att generera en pdf med token-kort att klippa ut, och en 'facit-grid'
```
python gen4.py
```
Notera att 'version' kan ändras manuellt i gen4, vilket ändrar filnamnet och versionsnummret på token-korten