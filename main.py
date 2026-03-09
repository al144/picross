import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import os

from picross_adat import PicrossAdat
from kep_konverter import kep_betolt_es_atalakit

# főablak meg minden, csak a kép konverter rész van
# a picross megjelenítő ki lett véve mert az másik csapattagnak kell

class FoAblak:
    def __init__(self):
        self.ablak = tk.Tk()
        self.ablak.title("Picross csapat3 - kep konverter")
        self.ablak.geometry("900x650")
        self.ablak.configure(bg="#d9d9d9")  # szürke háttér, nem szép de legalább nem fehér

        self.konvertalt_adat = None  # ide kerül majd a kész pálya
        self.kep_ut = None
        self.elonezet_kep = None  # ezt meg kell tartani különben eltűnik (python szemétgyűjtő probléma)

        self.tartalmat_csinal()
        self.ablak.mainloop()

    def tartalmat_csinal(self):
        # bal oldal: gombok meg beállítások
        bal = tk.Frame(self.ablak, bg="#d9d9d9", width=250)
        bal.pack(side="left", fill="y", padx=8, pady=8)
        bal.pack_propagate(False)

        tk.Label(bal, text="Kep konverter", font=("Arial", 13, "bold"),
                 bg="#d9d9d9").pack(pady=(0, 10))

        # képfájl választó
        tk.Label(bal, text="Kepfajl:", bg="#d9d9d9", anchor="w").pack(fill="x")

        kep_frame = tk.Frame(bal, bg="#d9d9d9")
        kep_frame.pack(fill="x", pady=2)

        self.kep_ut_mezo = tk.Entry(kep_frame, width=18, state="readonly",
                                     readonlybackground="#eeeeee")
        self.kep_ut_mezo.pack(side="left")

        tk.Button(kep_frame, text="...", width=3,
                  command=self.kep_valaszt).pack(side="left", padx=2)

        # előnézet doboz
        tk.Label(bal, text="Elonezet:", bg="#d9d9d9", anchor="w").pack(fill="x", pady=(8, 2))

        self.elonezet_doboz = tk.Label(bal, bg="white", relief="sunken",
                                        width=20, height=8,
                                        text="(nincs kep)")
        self.elonezet_doboz.pack(fill="x")

        # méret
        tk.Label(bal, text="Palya merete:", bg="#d9d9d9", anchor="w").pack(fill="x", pady=(10, 2))

        self.meret_var = tk.StringVar(value="10")
        meret_frame = tk.Frame(bal, bg="#d9d9d9")
        meret_frame.pack(fill="x")

        for m in ["5", "10", "15", "20"]:
            tk.Radiobutton(meret_frame, text=f"{m}x{m}", variable=self.meret_var,
                           value=m, bg="#d9d9d9").pack(side="left")

        # küszöbérték csúszka
        tk.Label(bal, text="Fenyesseg kuszob:", bg="#d9d9d9", anchor="w").pack(fill="x", pady=(10, 2))

        self.kuszob_var = tk.IntVar(value=128)

        kuszob_frame = tk.Frame(bal, bg="#d9d9d9")
        kuszob_frame.pack(fill="x")

        self.kuszob_csuszka = tk.Scale(kuszob_frame, from_=30, to=220,
                                        orient="horizontal", variable=self.kuszob_var,
                                        bg="#d9d9d9", length=170,
                                        command=self.kuszob_valtozas)
        self.kuszob_csuszka.pack(side="left")

        self.kuszob_ertek_label = tk.Label(kuszob_frame, text="128",
                                            bg="#d9d9d9", font=("Arial", 10, "bold"), width=4)
        self.kuszob_ertek_label.pack(side="left")

        tk.Label(bal, text="(alacsony = csak nagyon sotet pixelek)\n(magas = minden sotet lesz)",
                 bg="#d9d9d9", fg="gray", font=("Arial", 8), justify="left").pack(anchor="w")

        tk.Frame(bal, height=2, bg="#aaaaaa").pack(fill="x", pady=10)

        # gombok
        tk.Button(bal, text="Konvertalas!", font=("Arial", 11, "bold"),
                  bg="#4a90d9", fg="white", relief="raised", bd=3,
                  command=self.konvertal,
                  padx=10, pady=5).pack(fill="x", pady=3)

        self.mentes_gomb = tk.Button(bal, text="Mentes .picross fajlba",
                                      bg="#27ae60", fg="white", font=("Arial", 10),
                                      state="disabled", command=self.ment_picross,
                                      pady=4)
        self.mentes_gomb.pack(fill="x", pady=3)

        self.status = tk.Label(bal, text="Kész.", bg="#d9d9d9",
                                fg="#555555", wraplength=230,
                                justify="left", font=("Arial", 9))
        self.status.pack(pady=8, anchor="w")

        # jobb oldal: canvas az eredménynek
        jobb = tk.Frame(self.ablak, bg="white", relief="sunken", bd=1)
        jobb.pack(side="left", fill="both", expand=True, padx=(0, 8), pady=8)

        tk.Label(jobb, text="Konvertalt Picross palya:",
                 font=("Arial", 12, "bold"), bg="white").pack(pady=6)

        canvas_keret = tk.Frame(jobb, bg="white")
        canvas_keret.pack(fill="both", expand=True)

        scroll_y = tk.Scrollbar(canvas_keret, orient="vertical")
        scroll_x = tk.Scrollbar(canvas_keret, orient="horizontal")
        scroll_y.pack(side="right", fill="y")
        scroll_x.pack(side="bottom", fill="x")

        self.canvas = tk.Canvas(canvas_keret, bg="white",
                                 yscrollcommand=scroll_y.set,
                                 xscrollcommand=scroll_x.set)
        self.canvas.pack(fill="both", expand=True)

        scroll_y.config(command=self.canvas.yview)
        scroll_x.config(command=self.canvas.xview)

        self.canvas_info = tk.Label(jobb,
                                     text="Konvertalas utan itt jelenik meg az eredmeny.",
                                     fg="gray", bg="white")
        self.canvas_info.pack(pady=4)

    # =========================================================
    # Logika
    # =========================================================

    def kuszob_valtozas(self, ertek):
        self.kuszob_ertek_label.config(text=str(ertek))

    def kep_valaszt(self):
        ut = filedialog.askopenfilename(
            title="Valassz kepfajlt",
            filetypes=[("Kepfajlok", "*.jpg *.jpeg *.png *.bmp *.gif"), ("Minden", "*.*")]
        )
        if ut:
            self.kep_ut = ut
            self.kep_ut_mezo.config(state="normal")
            self.kep_ut_mezo.delete(0, "end")
            self.kep_ut_mezo.insert(0, os.path.basename(ut))
            self.kep_ut_mezo.config(state="readonly")

            # előnézet
            try:
                kep = Image.open(ut)
                kep.thumbnail((160, 110))  # thumbnail az átméretez de nem torzít
                self.elonezet_kep = ImageTk.PhotoImage(kep)
                self.elonezet_doboz.config(image=self.elonezet_kep, text="")
            except Exception as e:
                messagebox.showerror("Hiba", f"Nem sikerult megnyitni:\n{e}")

            self.status.config(text=f"Betoltve: {os.path.basename(ut)}")

    def konvertal(self):
        if not self.kep_ut:
            messagebox.showwarning("Hiba", "Elobb valassz ki egy kepet!")
            return

        try:
            self.status.config(text="Konvertalas folyamatban...")
            self.ablak.update()  # frissíti az ablakot hogy látsszon a szöveg

            meret = int(self.meret_var.get())
            kuszob = self.kuszob_var.get()

            self.konvertalt_adat = kep_betolt_es_atalakit(self.kep_ut, meret, kuszob)

            # kirajzolja a canvasra
            self.canvas_info.config(text="")
            self.rajzol_canvasra(self.canvas, self.konvertalt_adat)

            self.mentes_gomb.config(state="normal")

            kitoltott = sum(
                1 for i in range(meret) for j in range(meret)
                if self.konvertalt_adat.racs[i][j]
            )
            self.status.config(
                text=f"Kesz! {meret}x{meret}, kitoltott: {kitoltott}/{meret*meret}"
            )

        except Exception as e:
            messagebox.showerror("Hiba", f"Valami nem jott ossze:\n{e}")
            self.status.config(text="Hiba tortent.")

    def ment_picross(self):
        if not self.konvertalt_adat:
            return

        fajlnev = filedialog.asksaveasfilename(
            title="Ments el",
            defaultextension=".picross",
            filetypes=[("Picross fajl", "*.picross"), ("JSON", "*.json")]
        )
        if fajlnev:
            try:
                self.konvertalt_adat.mentés(fajlnev)
                messagebox.showinfo("Siker!", f"El lett mentve:\n{fajlnev}")
                self.status.config(text=f"Elmentve: {os.path.basename(fajlnev)}")
            except Exception as e:
                messagebox.showerror("Hiba", f"Nem sikerult menteni:\n{e}")

    # =========================================================
    # Rajzoló – ez a lényeg, ide rajzoljuk ki a rácsot
    # =========================================================

    def rajzol_canvasra(self, canvas, adat):
        canvas.delete("all")  # töröljük ami volt

        meret = adat.meret

        # cella méret a meret függvényében
        if meret <= 5:
            cella = 44
        elif meret <= 10:
            cella = 32
        elif meret <= 15:
            cella = 24
        else:
            cella = 18

        tipp_ter_bal = cella * 2 + 4    # bal oldali tipp terület
        tipp_ter_fel = cella * 2 + 4    # felső tipp terület (oszlopok)

        teljes_w = tipp_ter_bal + meret * cella + 10
        teljes_h = tipp_ter_fel + meret * cella + 10

        canvas.config(scrollregion=(0, 0, teljes_w, teljes_h))

        # ─── cellák kirajzolása ───
        for i in range(meret):
            for j in range(meret):
                x1 = tipp_ter_bal + j * cella
                y1 = tipp_ter_fel + i * cella
                x2 = x1 + cella
                y2 = y1 + cella

                kitoltott = adat.racs[i][j]
                szin = "#1e1e1e" if kitoltott else "#f0f0f0"

                canvas.create_rectangle(x1, y1, x2, y2,
                                         fill=szin, outline="#bbbbbb",
                                         width=1)

        # ─── vastag vonalak 5-ösönként ───
        for i in range(meret + 1):
            x = tipp_ter_bal + i * cella
            y = tipp_ter_fel + i * cella
            vastagsag = 2 if i % 5 == 0 else 1
            szin_v = "#444444" if i % 5 == 0 else "#cccccc"

            canvas.create_line(x, tipp_ter_fel,
                                x, tipp_ter_fel + meret * cella,
                                fill=szin_v, width=vastagsag)
            canvas.create_line(tipp_ter_bal, y,
                                tipp_ter_bal + meret * cella, y,
                                fill=szin_v, width=vastagsag)

        # ─── sor tippek ───
        if adat.sor_tippek:
            for i in range(meret):
                tipp_szoveg = " ".join(str(x) for x in adat.sor_tippek[i])
                y_kozep = tipp_ter_fel + i * cella + cella // 2
                canvas.create_text(tipp_ter_bal - 5, y_kozep,
                                    text=tipp_szoveg,
                                    anchor="e",
                                    font=("Arial", max(7, cella // 3), "bold"),
                                    fill="#333333")

        # ─── oszlop tippek ───
        if adat.oszlop_tippek:
            for j in range(meret):
                tipp_szoveg = "\n".join(str(x) for x in adat.oszlop_tippek[j])
                x_kozep = tipp_ter_bal + j * cella + cella // 2
                canvas.create_text(x_kozep, tipp_ter_fel - 5,
                                    text=tipp_szoveg,
                                    anchor="s",
                                    font=("Arial", max(7, cella // 3), "bold"),
                                    fill="#333333")


# program indítása
# ezt kell futtatni: python main.py
if __name__ == "__main__":
    FoAblak()
