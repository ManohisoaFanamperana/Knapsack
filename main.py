import random
import math
import csv

class Objet:
    def __init__(self, indice, poids, valeur):
        self.indice = indice
        self.poids = poids
        self.valeur = valeur

class SacADos:
    def __init__(self, nombreObjet):
        self.contenu = [0] * nombreObjet
        self.validite = False

class Probleme:
    def __init__(self, capacite, valeurCible, objets):
        self.capacite = capacite
        self.valeurCible = valeurCible
        self.objets = objets.copy()
        self.qualite_valeur = normaliser(
            qualites(self.objets, "valeur")
        )
        self.qualite_densite = normaliser(
            qualites(self.objets, "densite")
        )
    def valider(self, sac):
        if len(sac.contenu) != len(self.objets):
            return False
        if any(x not in (0, 1) for x in sac.contenu):
            return False
        poids = 0
        valeur = 0
        for i, x in enumerate(sac.contenu):
            if x == 1:
                poids += self.objets[i].poids
                valeur += self.objets[i].valeur
        sac.validite = (
            poids <= self.capacite
            and valeur >= self.valeurCible
        )
        return sac.validite

def qualites(objets, critere):
    scores = []
    for objet in objets:
        if critere == "valeur":
            score = objet.valeur
        elif critere == "densite":
            score = objet.valeur / objet.poids
        else:
            raise ValueError("Critère inconnu")
        scores.append(score)
    return scores

def normaliser(scores):
    minimum = min(scores)
    maximum = max(scores)
    if maximum == minimum:
        return [1] * len(scores)
    return [
        (score - minimum) / (maximum - minimum)
        for score in scores
    ]

def probabilites_softmax(candidats, scores, temperature):
    if temperature == 0:
        meilleur = max(scores[i] for i in candidats)
        gagnants = [
            i for i in candidats
            if scores[i] == meilleur
        ]
        return {
            i: 1 / len(gagnants)
            if i in gagnants else 0
            for i in candidats
        }
    maximum = max(scores[i] for i in candidats)
    poids = {
        i: math.exp((scores[i] - maximum) / temperature)
        for i in candidats
    }
    total = sum(poids.values())
    return {
        i: poids[i] / total
        for i in candidats
    }
def choisir(candidats, scores, temperature, rng):
    probabilites = probabilites_softmax(
        candidats,
        scores,
        temperature
    )
    u = rng.random()
    cumul = 0
    for i in candidats:
        cumul += probabilites[i]
        if cumul > u:
            return i
    return candidats[-1]

def tentative(probleme, rng, strategie="uniforme",
              temperature=0):
    sac = SacADos(len(probleme.objets))
    poids_total = 0
    valeur_totale = 0
    candidats = list(range(len(probleme.objets)))
    if strategie == "uniforme":
        scores = [1] * len(probleme.objets)
    elif strategie == "valeur":
        scores = probleme.qualite_valeur
    elif strategie == "densite":
        scores = probleme.qualite_densite
    else:
        raise ValueError("Stratégie inconnue")
    while candidats:
        admissibles = [
            i for i in candidats
            if poids_total + probleme.objets[i].poids
            <= probleme.capacite
        ]
        if not admissibles:
            break
        indice = choisir(
            admissibles,
            scores,
            temperature,
            rng
        )
        objet = probleme.objets[indice]
        sac.contenu[indice] = 1
        poids_total += objet.poids
        valeur_totale += objet.valeur
        candidats.remove(indice)
        if valeur_totale >= probleme.valeurCible:
            break
    if probleme.valider(sac):
        return sac
    return None

def mesurer_succes(probleme, nombre_tentatives,
                   graine, strategie="uniforme",
                   temperature=0):
    rng = random.Random(graine)
    succes = 0
    for _ in range(nombre_tentatives):
        resultat = tentative(
            probleme,
            rng,
            strategie,
            temperature
        )
        if resultat is not None:
            succes += 1
    taux = succes / nombre_tentatives
    return succes, taux

def resoudre_budget(probleme, budget, graine=101):

    rng = random.Random(graine)

    for _ in range(budget):

        resultat = tentative(probleme, rng)

        if resultat is not None:
            return "OUI", resultat

    return "INCONNU", None

def creer_cours_3():
    objets = [
        Objet(0, 4, 7),
        Objet(1, 3, 5),
        Objet(2, 3, 5)
    ]
    return Probleme(6, 10, objets)

def creer_impossible_3():
    objets = [
        Objet(0, 4, 7),
        Objet(1, 3, 5),
        Objet(2, 3, 5)
    ]
    return Probleme(6, 11, objets)

def creer_qualite_6():
    objets = [
        Objet(0, 9, 19)
    ]
    for i in range(1, 6):
        objets.append(Objet(i, 2, 5))
    return Probleme(10, 25, objets)

def creer_compromis_10():
    objets = [
        Objet(0, 4, 7),
        Objet(1, 3, 5),
        Objet(2, 3, 5)
    ]
    for i in range(3, 10):
        objets.append(Objet(i, 3, 1))
    return Probleme(6, 10, objets)

def experimenter_compromis():
    probleme = creer_compromis_10()
    graines = [101, 202, 303]
    temperatures = [0.05, 0.15, 0.30, 0.70, 2]
    resultats = []
    configurations = [
        ("uniforme", 0),
        ("densite", 0)
    ]
    for temperature in temperatures:
        configurations.append(("densite", temperature))
    for strategie, temperature in configurations:
        for graine in graines:
            succes, taux = mesurer_succes(
                probleme,
                300,
                graine,
                strategie,
                temperature
            )
            resultats.append({
                "strategie": strategie,
                "temperature": temperature,
                "graine": graine,
                "tentatives": 300,
                "succes": succes,
                "taux_succes": taux
            })
    return resultats

def enregistrer_csv(resultats, chemin):
    champs = [
        "strategie",
        "temperature",
        "graine",
        "tentatives",
        "succes",
        "taux_succes"
    ]
    with open(chemin, "w", newline="", encoding="utf-8") as fichier:

        writer = csv.DictWriter(
            fichier,
            fieldnames=champs
        )
        writer.writeheader()
        writer.writerows(resultats)