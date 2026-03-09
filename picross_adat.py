import json

# ez itt a picross adatokat tarolja el valahogy
# nem tudom pontosan mi kell de remelem jo lesz

class PicrossAdat:
    def __init__(self):
        self.meret = 10  # ekkora legyen a tabla, nem tudom kell e
        self.racs = []   # ide kerulnek a dolgok
        self.sor_tippek = []
        self.oszlop_tippek = []

    def ures_racs_csinal(self, meret):
        # csinál egy üres rácsot, nem tudom kell-e de biztos jobb ha van
        self.meret = meret
        self.racs = []
        for i in range(meret):
            sor = []
            for j in range(meret):
                sor.append(False)  # False = üres, True = teli, remélem ez jó
            self.racs.append(sor)

    def tippeket_szamol(self):
        # ez kiszámolja azokat a számokat amik a picrossban vannak
        # nem vagyok 100% biztos hogy jól csinálja de működni látszik
        self.sor_tippek = []
        self.oszlop_tippek = []

        for i in range(self.meret):
            szam = 0
            tipp = []
            for j in range(self.meret):
                if self.racs[i][j] == True:
                    szam = szam + 1
                else:
                    if szam > 0:
                        tipp.append(szam)
                        szam = 0
            if szam > 0:
                tipp.append(szam)
            if len(tipp) == 0:
                tipp.append(0)  # ha üres a sor akkor 0, nem tudom kell e
            self.sor_tippek.append(tipp)

        for j in range(self.meret):
            szam = 0
            tipp = []
            for i in range(self.meret):
                if self.racs[i][j] == True:
                    szam = szam + 1
                else:
                    if szam > 0:
                        tipp.append(szam)
                        szam = 0
            if szam > 0:
                tipp.append(szam)
            if len(tipp) == 0:
                tipp.append(0)
            self.oszlop_tippek.append(tipp)

    def mentés(self, fajlnev):
        # elmentjük a fájlba, json formátumban mert azt tudtam
        # a racs-ot át kell alakítani mert a json nem tudja a 2d listát... vagy tudja? nem tudom
        racs_lapos = []
        for i in range(self.meret):
            sor = []
            for j in range(self.meret):
                sor.append(self.racs[i][j])
            racs_lapos.append(sor)

        adat = {
            "meret": self.meret,
            "racs": racs_lapos,
            "sor_tippek": self.sor_tippek,
            "oszlop_tippek": self.oszlop_tippek
        }

        with open(fajlnev, "w") as f:
            json.dump(adat, f)  # ez menti ki, azt hiszem

    def betoltes(self, fajlnev):
        # beolvassuk a fájlból
        with open(fajlnev, "r") as f:
            adat = json.load(f)

        self.meret = adat["meret"]
        self.sor_tippek = adat["sor_tippek"]
        self.oszlop_tippek = adat["oszlop_tippek"]

        # visszarakjuk a rácsot
        self.racs = []
        for i in range(self.meret):
            sor = []
            for j in range(self.meret):
                sor.append(adat["racs"][i][j])
            self.racs.append(sor)
