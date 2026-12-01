
import random

class Objet:
    def __init__(self, indice, poids, valeur):
        self.indice = indice
        self.poids = poids
        self.valeur = valeur

class SacADos:
    def __init__(self, nombreObjet):
        self.contenu = [0]*nombreObjet
        self.validite = validite

class Probleme:
    def __init__(self, capacite, valeurCible, objets: list[Objet]):
        self.objets = objets.copy()
        self.capacite = capacite
        self.valeurCible = valeurCible
    def valider(self, sac: SacADos):
        poids = 0
        valeurs = 0
        for i, x in enumerate(sac.contenu):
            if x == 1:
                poids += self.objets[i].poids
                valeurs += self.objets[i].valeur
        sac.validite = (
            poids <= self.capacite
            and valeurs >= self.valeurCible
        )
        return sac.validite

def choisir(candidats):
    if not candidats:
        return None
    return random.choice(candidats)

def tentative(p: Probleme):
    sac = SacADos()
    candidats = list(range(len(p.objets)))
    poids_total = 0
    valeur_totale = 0
    while valeur_totale < p.valeurCible:
        candidats_possibles = [
            i for i in candidats
            if poids_total + p.objets[i].poids <= p.capacite
        ]
        if not candidats_possibles:
            break
        indice = choisir(candidats_possibles)
        candidats.remove(indice)
        sac.contenu[indice] = 1
        poids_total += p.objets[indice].poids
        valeur_totale += p.objets[indice].valeur
    p.valider(sac)
    return sac