import matplotlib.pyplot as plt

def calculer_taux_global(resultats):
    groupes = {}
    for resultat in resultats:
        strategie = resultat["strategie"]
        temperature = resultat["temperature"]
        cle = (strategie, temperature)
        if cle not in groupes:
            groupes[cle] = {
                "succes": 0,
                "tentatives": 0
            }
        groupes[cle]["succes"] += resultat["succes"]
        groupes[cle]["tentatives"] += resultat["tentatives"]
    taux = {}
    for cle, valeurs in groupes.items():
        taux[cle] = (
            valeurs["succes"] /
            valeurs["tentatives"]
        )
    return taux

def tracer_compromis(resultats, chemin):
    taux = calculer_taux_global(resultats)
    temperatures = sorted([
        temperature
        for strategie, temperature in taux
        if strategie == "densite" and temperature > 0
    ])
    taux_softmax = [
        taux[("densite", temperature)]
        for temperature in temperatures
    ]
    taux_uniforme = taux[("uniforme", 0)]
    taux_glouton = taux[("densite", 0)]
    plt.figure(figsize=(9, 5))
    plt.plot(
        temperatures,
        taux_softmax,
        marker="o",
        label="Softmax densité"
    )
    plt.axhline(
        y=taux_uniforme,
        linestyle="--",
        label="Sélection uniforme"
    )
    plt.axhline(
        y=taux_glouton,
        linestyle=":",
        label="Glouton densité"
    )
    plt.xlabel("Température")
    plt.ylabel("Taux de succès")
    plt.title("Influence de la température sur le succès")
    plt.ylim(0, 1)
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.savefig(chemin, dpi=300)
    plt.show()