#!/usr/bin/env python3
"""Esempio di video (Detto vs Dati). Copiare, cambiare testi e numeri, poi:
python3 esempio_video.py preview   -> anteprima
python3 esempio_video.py           -> video finale in OUT
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fic import *

OUT = "/tmp/fic_out/esempio"
H1 = "DETTO VS DATI"

def s1(f):
    f.header(H1); tag(f, "DETTO")
    f.para((90, 440), "“Frase testuale del politico.”", F(BLACK, 88), WHITE, 0.05, lh=1.08)
    f.text((90, 1000), "Nome Cognome", F(SB, 44), ACCENT, 0.6)
    f.text((90, 1060), "Contesto, data", F(REG, 36), GREY, 0.7)
    f.source("Citazione riportata da FONTE, data.", 0.8)

def s2(f):
    f.header(H1); tag(f, "DATI")
    f.para((90, 440), "Il dato ufficiale:", F(XB, 60), WHITE, 0.1)
    bars(f, [("Voce A", 4.6, ACCENT, 0.8), ("Voce B", 2.0, BAR2, 1.6)], 700, 4.6, fmt=lambda v: f"{v:.1f}".replace(".", ",") + " mld")
    f.source("Fonte: ...", 1.0)

def s3(f):
    f.header(H1); tag(f, "VERDETTO")
    f.text((90, 480), "Verdetto breve.", F(BLACK, 88), WHITE, 0.1)
    f.para((90, 900), "Domanda finale? Scrivilo nei commenti.", F(XB, 56), WHITE, 1.5)
    f.text((90, 1250), "Segui @facciamoiconti.italia", F(SB, 40), GREY, 2.2)
    f.source("Dati ufficiali, verdetto nostro. Fatto con l'aiuto di un'AI.", 1.0)

SCENES = [(s1, 6.0), (s2, 7.0), (s3, 6.0)]
if __name__ == "__main__":
    print(video(SCENES, OUT, "esempio.mp4"))
