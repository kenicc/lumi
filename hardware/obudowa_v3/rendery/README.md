# Rendery wariantów kolorystycznych (v3)

Trzy warianty obudowy: **kreda**, **grafit**, **szałwia**, po trzy ujęcia (`front`, `angle`, `side`).
Pliki `wariant-ujecie.webp`, 1200 × 1800 px, przezroczyste tło - do wrzucenia wprost do `public/renders/` strony.

![kreda](kreda-angle.webp)

Generuje je `render.py` z tych samych części, co podgląd 3D (`../podglad3d/czesci.json`). Potrzebuje tylko numpy i Pillow:

```
python3 render.py ../podglad3d/czesci.json .
```

Kolory wariantów i ujęcia są na górze skryptu (`WARIANTY`, `WIDOKI`). Całość trwa ok. 4 min.

To rendery robocze z prostego renderera (bez cieni rzucanych i odbić otoczenia). Do zdjęć produktowych lepszy będzie Blender na tym samym modelu.
