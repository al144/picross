from PIL import Image  # ezt kellett telepíteni, pip install pillow
from picross_adat import PicrossAdat

# ez a fájl csinálja a képből a picross pályát
# nem tudom pontosan hogyan de valahogy így kell

def kep_betolt_es_atalakit(kep_ut, meret, kuszob=128):
    # kuszob az hogy milyen sötét pixel számít "kitöltöttnek"
    # 128 az a közepe a 0-255 nek szóval remélem ez jó alapérték

    kep = Image.open(kep_ut)  # megnyitjuk a képet

    # átméretezés, ez az ami valójában csinálja a dolgot
    # LANCZOS az egy jó szűrő valamiért, stackoverflow-ról van
    uj_kep = kep.resize((meret, meret), Image.LANCZOS)

    # szürkeárnyalatossá csináljuk mert így könnyebb
    # L az a greyscale pillow-ban, nem tudom miért L betű
    szurke = uj_kep.convert("L")

    adat = PicrossAdat()
    adat.ures_racs_csinal(meret)

    for i in range(meret):
        for j in range(meret):
            pixel_ertek = szurke.getpixel((j, i))  # j,i mert x,y és i,j az sor,oszlop... vagy fordítva? mindig összekeverem
            if pixel_ertek < kuszob:
                adat.racs[i][j] = True  # sötét pixel = kitöltött
            else:
                adat.racs[i][j] = False  # világos = üres

    adat.tippeket_szamol()
    return adat
