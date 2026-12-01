# Sac à dos 0–1 — compte rendu

**Groupe :** TOKANA 
**Mention et niveau :**IGGLIA M1

| Membre (NOM, prénom)| Compte GitHub|
|---|---|
|ANDRIAMAMPIADANARIVO Manohisoa Fanamperana|@ManohisoaFanamperana|

| | |
|---|---|
| **Dépôt** | https://github.com/ManohisoaFanamperana/Knapsack.git |
| **Adresse renseignée dans le [formulaire de rendu](https://docs.google.com/forms/d/e1FAIpQLSfdw0EA7a1sWar1eDTjVG7BGPA1To9a1hycb2p0MtQXJVK3vQ/viewform)** | Oui |
| **Date du dernier commit** | Mardi 11 décembre 2026, 23:42 |

Sujet : [github.com/AndryRAB/algo-m1-knapsack-softmax](https://github.com/AndryRAB/algo-m1-knapsack-softmax.git) · ISPM — [www.ispm-edu.com](https://www.ispm-edu.com)

---

## 0. Reproduire nos résultats

|| |
|---|---|
| **Langage et version** | Python 3.10 |
| **Bibliothèques utilisées** (et pourquoi) | random(générateur aléatoire), matplotlib(graphique), json et csv(pour manipuler respectivement des fichiers json et csv), math(fonction exponentielle) |
| **Générateur pseudo-aléatoire** | random.Random |
| **Graines** | 101,202,303 |
| **Tentatives par graine et par réglage** | 300 tentative |

Commandes pour relancer chaque expérience, depuis la racine du dépôt :

python main.py
Cette commande ouvre l'interface graphique (Tkinter) : sélection d'une instance, mesures,
expérience « compromis T » avec courbe, export CSV/PNG, et solveur à budget fixé.

Organisation du dépôt (un mot par fichier ou dossier) :

- `algo.py` — algorithmes et mesures
- `graphic.py` — agrégation des taux et tracé matplotlib
- `gui.py` — interface graphique Tkinter
- `main.py` — point d'entrée
- `instances/` — instances JSON

Format de nos fichiers CSV (une ligne par réglage et par graine) : colonnes et sens de chacune.
stratégie: uniforme, densité, ...
temperature: temperature utilise pour le tirage
graine: graine utilisé
tentatives: nombre de tentative executés
succes: nombre de tentative réussies
taux_succes: taux de reussite des tentatives
## 1. Partie 1 — valider et construire une tentative uniforme

### Question 1 — à la main, sur `cours_3` (K = 6, V = 10)

| Décision x | Ensemble | Poids emporté Σ wᵢxᵢ | Valeur emportée Σ vᵢxᵢ | Verdict du validateur (et raison) |
|---|---|---|---|---|
| (1, 1, 0) | {A, B} | 7 | 12 | Non, capacité dépassé |
| (1, 0, 0) | {A} | 4 | 7 | Non, valeur cible non atteinte |
| (0, 1, 1) | {B, C} | 6 | 10 | Valide, capacité respecté et valeur max |

**Prédiction** de la probabilité de succès d'une tentative uniforme, avec le raisonnement :
La probabilité de succès est d'environ 66 %.
En effet, trois objets sont disponibles :
    _Si l'objet A est choisi en premier, son poids est de 4. Il reste une capacité de 2, donc aucun autre objet ne peut être ajouté. Attention : dans ce cas, la tentative échoue. chance environ 33 %.
    _Si l'objet B ou C est choisi en premier, l'autre objet de poids 3 peut encore être sélectionné. Leur poids total est de 6 et leur valeur totale est de 10. La tentative réussit. chance environ 66 %.


### Questions 2 et 3 — nos choix d'implémentation

- Représentation des objets, d'une décision x et d'un témoin : 
Nous avons utilisé une classe Objet contenant trois attributs :
    _indice : position de l'objet.
    _poids : poids de l'objet.
    _valeur : valeur de l'objet.
La décision est représentée par une liste binaire dans la classe SacADos. Chaque position correspond à un objet : 1 signifie que l'objet est sélectionné et 0 qu'il ne l'est pas.
Un témoin est un sac à dos dont la sélection respecte les contraintes du problème et atteint la valeur cible.
- Ce que vérifie notre fonction de validation, dans quel ordre : 
La méthode valider() de la classe Probleme effectue les vérifications suivantes :
    1.Vérifier que la longueur de la décision correspond au nombre d'objets.
    2.Vérifier que chaque élément de la décision est égal à 0 ou 1.
    3.Calculer le poids total des objets sélectionnés.
    4.Calculer la valeur totale des objets sélectionnés.
    5.Vérifier que le poids total ne dépasse pas la capacité.
    6.Vérifier que la valeur totale atteint ou dépasse la valeur cible.
    7.La méthode retourne True si toutes les conditions sont satisfaites, sinon False.
- Comment notre tentative liste les candidats (xⱼ = 0 et wⱼ + Σ wᵢxᵢ ≤ K) et s'arrête : 
La fonction tentative() commence par créer un sac vide et une liste contenant les indices de tous les objets disponibles.
À chaque étape, elle construit une liste d'objets admissibles. Un objet est admissible lorsque :
    _Il n'a pas encore été sélectionné.
    _Son ajout ne dépasse pas la capacité maximale.
La condition utilisée est : poids_total + objet.poids <= probleme.capacite
Un objet est ensuite sélectionné aléatoirement parmi les candidats admissibles.
Après sa sélection, il est retiré de la liste des candidats et les poids et valeurs totaux sont actualisés.
La tentative s'arrête lorsque la valeur cible est atteinte ou lorsqu'il n'existe plus aucun objet admissible.
Enfin, le sac est transmis au validateur.
### Premier contrôle

| Instance | Graine | Tentatives | Succès | Taux |
|---|---|---|---|---|
| `cours_3` | 101 | 300 | 188 | 62% |
| `cours_3` | 202 | 300 | 206 | 68% |
| `cours_3` | 303 | 300 | 208 | 69% |
| **Total** |     | 900 | 602 | 66% |

Écart entre notre prédiction et notre mesure, et explication :
On est assez proche de la valeur théorique de réussite
Notre solveur à budget sur `cours_3` et sur `impossible_3` (budget utilisé, réponse obtenue, témoin éventuel) :
Le solveur réussit à trouver un témoin pour cours_3 mais pas pour impossible_3
**Pourquoi le solveur renvoie-t-il `INCONNU` quand toutes les tentatives échouent ? Que peut-on conclure, et que ne peut-on pas conclure ?**
Le solveur retourne INCONNU du fait qu'il s'agit d'un algorithme aléatoire. On peut en conclure que l'algorithme n'a pas trouvé de résultat mais ne prouve pas son inexistance
---

## 2. Partie 2 — du score au tirage

### `qualite_6` : prévision AVANT exécution

- Premier choix du glouton par valeur : séléction de l'objet 0 qui a la plus haute valeurs; conséquence sur le remplissage : le sac est direct remplie et n'a plus 1 de capacité
- Premier choix du glouton par densité : une meilleure choix ; conséquence sur le remplissage : le sac sera remplis parfaitement

### Question 4 — notre tirage pondéré

Comment nous calculons les probabilités, le cumul et le cas où les arrondis empêchent tout dépassement :
Nous utilisons la formule
P=exp((qi-qmax)/T)/somme(exp((qi-qmax)/T))

### Question 5 — calcul à la main (`cours_3`, densités brutes, T = 0,10)

| Objet | Densité qᵢ | aᵢ | Pᵢ | Cumul |
|---|---|---|---|---|
| A | 1,75 | 1 | 0,5350 | 0,5350 |
| B | 1,67 | 0,43 | 0,2325 | 0,7675 |
| C | 1,67 | 0,43 | 0,2325 | 1 |

Somme des probabilités : 1· Objet tiré pour u = 0,60 : 

### Question 6 — vérification et mesures

Vérification du tirage pondéré sur une liste fixe (nombre de tirages, fréquences observées et probabilités attendues) :

| Objet | Probabilité attendue | Fréquence observée |
|---|---|---|
| A | 53,50% | 41% |
| B | 23,25% | 59% |
| C | 23,25% | 59% |

Mesures sur `qualite_6` (scores normalisés) :

| Politique | Succès / tentatives | Taux |
|---|---|---|
| Uniforme | 252/300 | 84% |
| Glouton par valeur | 0/300 | 0% |
| Glouton par densité | 300/300 | 100% |

Les gloutons se sont-ils comportés comme prévu ? Comparaison des deux qualités :
Oui, la qualité par valeurs favorise les objets à forte valeurs, la qualité par densité favorise les objets avec une meilleure densité

---

## 3. Partie 3 — trouver un réglage et le justifier

Avant de mesurer, sur `compromis_10` : que se passe-t-il si le tirage favorise presque toujours le plus grand score ? Et si les dix objets sont presque équiprobables ?
Si le tirage favorise presque toujours le plus grand score, l'objet A est sélectionné en priorité. Il possède une densité de 7/4 = 1,75.
Cependant, son poids de 4 ne permet ensuite d'ajouter aucun objet de poids 3, puisque la capacité est limitée à 6. La tentative échoue.
Si les dix objets sont presque équiprobables, le tirage explore davantage de possibilités. Il peut notamment sélectionner B et C, qui permettent d'atteindre exactement la capacité de 6 et la valeur cible de 10.

### Question 7 — mesures (graines 101, 202, 303 ; 300 tentatives par graine)

| Réglage | Succès / tentatives (total des 3 graines) | Taux |
|---|---|---|
| Uniforme | 20/900 | 2,22% |
| Glouton par densité (T = 0) | 0/900 | 0% |
| T = 0,05 | 341/900 | 37,89% |
| T = 0,15 | 503/900 | 55,89% |
| T = 0,30 | 390/900 | 43,33% |
| T = 0,70 | 121/900 | 13,44% |
| T = 2 | 42/900 | 4,67% |

### Question 8 — courbe et analyse

![Taux de succès en fonction de T](./courbe_compromis_10.png)

**Meilleur réglage essayé :** T=0,15

**Explication de sa position** (rôle du premier choix, objets encore admissibles au deuxième tirage) :
Lorsque la température est trop faible, le tirage privilégie fortement les objets ayant les meilleurs scores. Il sélectionne alors trop souvent l'objet A, qui empêche d'atteindre la valeur cible.
Lorsque la température est trop élevée, les probabilités deviennent presque uniformes. Le tirage perd alors une partie de l'avantage apporté par les scores.
À T = 0,15, le système conserve une préférence pour les objets intéressants sans éliminer complètement les autres possibilités.
Cette température favorise notamment la sélection successive des objets B et C, qui constituent une solution valide.

--

## 4. Approfondissement (facultatif)

Tableau ou fichier CSV de référence : …

1. Deux cibles sur la même instance : …
2. Les trois tailles à fraction d'optimum fixée : …
3. Comparaison des deux familles : …
4. Effet de la taille, conclusion : …
5. Comment interpréter un taux mesuré de 0 % : …

---

## 5. Lien avec l'IA

En deux phrases : quelle partie du tirage serait réutilisable pour choisir le prochain token d'un modèle de langage, et d'où proviendraient alors les scores ?
Le tirage pondéré par softmax peut être réutilisé pour sélectionner le prochain token dans un modèle de langage. Les scores proviendraient alors des logiques calculés par le réseau neuronal pour chaque token possible, et la température contrôlerait le degré d'aléatoire dans la génération.
---

## 6. Conclusion

Quelle stratégie trouve le plus souvent une solution avec un budget fixé, et dans quelles conditions ? Appuyez chaque affirmation sur un chiffre mesuré.
La meilleure méthode varie d'un test à l'autre
compromis_10: à T=0,15 avec environ 55% de réussite 
qualite_6: à réussi avec qualité de densité
---

## 7. Transparence sur l'usage de l'IA

> Les outils d'IA sont **autorisés**, à condition d'être **déclarés ici en totalité**. Un usage non déclaré est sanctionné. Une déclaration honnête n'est jamais pénalisée en elle-même. Chaque membre doit pouvoir expliquer à l'oral tout le code rendu, y compris celui produit avec une IA.

Cochez une case :

- [ ] Aucun membre du groupe n'a utilisé d'outil d'IA pour ce hackathon.
- [X] Un ou plusieurs membres ont utilisé des outils d'IA, détaillés ci-dessous.

### Outils utilisés

| Membre | Outil (nom, version ou modèle) | Usage (comprendre, concevoir, coder, déboguer, rédiger, traduire…) | Parties concernées (fichiers, fonctions, questions) |
|---|---|---|---|
| ANDRIAMAMPIADANARIVO Manohisoa Fanamperana | GPT-6 | Comprendre les consignes, concevoir les algorithmes, analyser les résultats et aider à la rédaction | Classes, fonctions de validation, tirage pondéré, softmax, expériences, graphique et compte rendu |

### Principales invites (prompts)

Copiez les invites les plus importantes, telles qu'elles ont été écrites, en indiquant le membre concerné. Ajoutez le lien de partage de la conversation si l'outil le permet.

1. Analyse-moi ce sujet. Pédagogique, sujet complet. Contente de me dire ce que le sujet me demande de faire à chaque étape.
2. Aide moi à réddiger ce README

### Ce que nous avons fait des réponses

| Partie | Repris tel quel | Modifié (comment, pourquoi) | Rejeté (pourquoi) |
|---|---|---|---|
| Conception | Certaines explications des concepts | Adaptation des classes et des fonctions au projet | Les propositions incompatibles avec notre architecture |
| Algorithmes | Certaines idées de validation et de sélection | Implémentation et adaptation en Python | Les solutions non adaptées aux contraintes du sujet |
| Expériences | Explications des mesures statistiques | Adaptation aux graines et aux températures choisies | Les résultats non vérifiés |
| README | Structure et explications | Adaptation aux résultats et au code du projet | Les informations non vérifiables |
### Comment nous avons vérifié

Tests, calculs à la main, comparaison avec la théorie… Indiquez au moins une erreur ou limite repérée dans une réponse d'IA, ou dites qu'il n'y en a pas eu.
Les réponses ont été confronté à des verifications manuelles
L'IA crée souvent des classes et méthodes superflus au réel besoin du travail
---

## 8. Répartition du travail

| Membre | Contributions principales (parties, fichiers, fonctions) |
|---|---|
| ANDRIAMAMPIADANARIVO Manohisoa Fanamperana | Conception, programmation Python, validation, algorithmes de sélection, expériences statistiques, graphiques et rédaction du compte rendu |
---

## 9. Autres aides

Personnes consultées hors du groupe, sites, documentation, livres :
Documentation officielle Python : https://docs.python.org/3.10/
Documentation officielle Matplotlib : https://matplotlib.org/
Documentation GitHub : https://docs.github.com/
Sujet du hackathon : https://github.com/AndryRAB/hackathon-sac-a-dos
ChatGPT GPT-6 : aide à la compréhension, à la conception et à la vérification du projet.
---
Nous certifions que ce compte rendu décrit fidèlement le travail du groupe, que la section 7 est complète et que chacun de nous peut expliquer tout le code rendu.

| Membre | Date |
|---|---|
| ANDRIAMAMPIADANARIVO Manohisoa Fanamperana | Mardi 01 décembre 2026 |
