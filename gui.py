"""Interface graphique pour le hackathon « sac à dos 0–1 ».

Lancement : ``python main.py`` depuis la racine du dépôt.

L'interface lit les instances JSON du dossier ``instances`` et s'appuie
uniquement sur les fonctions déjà définies dans ``algo.py`` et ``graphic.py``.
"""

import json
import os
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk

import matplotlib

matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from algo import (
    Objet,
    Probleme,
    enregistrer_csv,
    mesurer_succes,
    resoudre_budget,
)
from graphic import calculer_taux_global

DOSSIER_INSTANCES = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "instances"
)
GRAINES = [101, 202, 303]
TEMPERATURES = [0.05, 0.15, 0.30, 0.70, 2.0]
CONFIGURATIONS = [("uniforme", 0), ("densite", 0)] + [
    ("densite", temperature) for temperature in TEMPERATURES
]


def charger_instances(dossier=DOSSIER_INSTANCES):
    """Charge toutes les instances JSON sous forme de problèmes exploitables."""
    instances = {}
    for nom_fichier in sorted(os.listdir(dossier)):
        if not nom_fichier.endswith(".json"):
            continue
        with open(os.path.join(dossier, nom_fichier), encoding="utf-8") as fichier:
            donnees = json.load(fichier)
        objets = [
            Objet(i, poids, valeur)
            for i, (poids, valeur) in enumerate(donnees["objets"])
        ]
        probleme = Probleme(donnees["capacite"], donnees["cible"], objets)
        instances[donnees["nom"]] = {
            "probleme": probleme,
            "description": donnees.get("description", ""),
            "optimum": donnees.get("optimum"),
            "noms": donnees.get("noms", []),
            "famille": donnees.get("famille", ""),
        }
    return instances


class Application(tk.Tk):
    """Fenêtre principale de l'interface graphique."""

    def __init__(self):
        super().__init__()
        self.title("Sac à dos 0–1 — hackathon")
        self.geometry("1000x720")
        self.minsize(880, 620)

        self.instances = charger_instances()
        self.derniers_resultats = []
        self.noms_instances = sorted(self.instances)
        nom_par_defaut = (
            self.noms_instances[0] if self.noms_instances else ""
        )

        self.instance_var = tk.StringVar(value=nom_par_defaut)
        self.strategie_var = tk.StringVar(value="uniforme")
        self.temperature_var = tk.DoubleVar(value=0.0)
        self.graine_var = tk.IntVar(value=101)
        self.tentatives_var = tk.IntVar(value=300)
        self.budget_var = tk.IntVar(value=10)
        self.resume_var = tk.StringVar(value="")
        self.description_var = tk.StringVar(value="")
        self.statut_var = tk.StringVar(value="Prêt")

        self._construire_widgets()
        self._afficher_instance()
        if not self.noms_instances:
            messagebox.showerror(
                "Instances introuvables",
                "Aucun fichier .json n'a été trouvé dans le dossier « instances ».",
            )

    # ------------------------------------------------------------------ widgets

    def _construire_widgets(self):
        principal = ttk.Frame(self, padding=10)
        principal.pack(fill=tk.BOTH, expand=True)

        cadre_instance = ttk.LabelFrame(principal, text="Instance", padding=8)
        cadre_instance.pack(fill=tk.X, pady=(0, 8))
        ttk.Label(cadre_instance, text="Fichier :").grid(row=0, column=0, sticky="w")
        self.combo_instance = ttk.Combobox(
            cadre_instance,
            textvariable=self.instance_var,
            values=self.noms_instances,
            state="readonly",
            width=24,
        )
        self.combo_instance.grid(row=0, column=1, sticky="w", padx=(6, 14))
        self.combo_instance.bind("<<ComboboxSelected>>", self._afficher_instance)
        ttk.Label(cadre_instance, textvariable=self.resume_var).grid(
            row=0, column=2, sticky="w"
        )
        ttk.Label(
            cadre_instance,
            textvariable=self.description_var,
            wraplength=900,
            justify=tk.LEFT,
        ).grid(row=1, column=0, columnspan=3, sticky="w", pady=(6, 0))

        self.notebook = ttk.Notebook(principal)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        self._onglet_mesures()
        self._onglet_compromis()
        self._onglet_solveur()

        ttk.Label(
            principal,
            textvariable=self.statut_var,
            relief=tk.SUNKEN,
            anchor="w",
            padding=(6, 3),
        ).pack(fill=tk.X, pady=(8, 0))

    def _onglet_mesures(self):
        onglet = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(onglet, text="Mesures")

        cadre = ttk.LabelFrame(onglet, text="Réglage d'une mesure", padding=10)
        cadre.pack(fill=tk.X)
        ttk.Label(cadre, text="Stratégie :").grid(row=0, column=0, sticky="w")
        ttk.Combobox(
            cadre,
            textvariable=self.strategie_var,
            values=["uniforme", "valeur", "densite"],
            state="readonly",
            width=12,
        ).grid(row=0, column=1, sticky="w", padx=(6, 16))
        ttk.Label(cadre, text="Température T :").grid(row=0, column=2, sticky="w")
        echelle = ttk.Scale(
            cadre,
            from_=0,
            to=2,
            orient=tk.HORIZONTAL,
            variable=self.temperature_var,
            length=180,
            command=self._maj_temperature,
        )
        echelle.grid(row=0, column=3, sticky="w", padx=6)
        self.temperature_label = ttk.Label(cadre, text="0,00")
        self.temperature_label.grid(row=0, column=4, sticky="w")

        ttk.Label(cadre, text="Graine :").grid(
            row=1, column=0, sticky="w", pady=(10, 0)
        )
        ttk.Spinbox(
            cadre, textvariable=self.graine_var, from_=1, to=999999, width=10
        ).grid(row=1, column=1, sticky="w", padx=(6, 16), pady=(10, 0))
        ttk.Label(cadre, text="Tentatives :").grid(
            row=1, column=2, sticky="w", pady=(10, 0)
        )
        ttk.Spinbox(
            cadre,
            textvariable=self.tentatives_var,
            from_=10,
            to=100000,
            increment=100,
            width=10,
        ).grid(row=1, column=3, sticky="w", padx=6, pady=(10, 0))
        ttk.Button(
            cadre, text="Lancer les mesures", command=self._mesurer
        ).grid(row=1, column=4, sticky="w", padx=(18, 0), pady=(10, 0))

        ttk.Label(onglet, text="Objets de l'instance", font=("TkDefaultFont", 10, "bold")).pack(
            anchor="w", pady=(12, 4)
        )
        self.tableau = ttk.Treeview(
            onglet,
            columns=("indice", "nom", "poids", "valeur", "densite"),
            show="headings",
            height=7,
        )
        for cle, titre, largeur in (
            ("indice", "Indice", 60),
            ("nom", "Nom", 100),
            ("poids", "Poids", 80),
            ("valeur", "Valeur", 80),
            ("densite", "Densité", 90),
        ):
            self.tableau.heading(cle, text=titre)
            self.tableau.column(cle, width=largeur, anchor="center")
        self.tableau.pack(fill=tk.X)

        ttk.Label(onglet, text="Résultat", font=("TkDefaultFont", 10, "bold")).pack(
            anchor="w", pady=(12, 4)
        )
        self.resultats_mesures = scrolledtext.ScrolledText(
            onglet, height=9, wrap=tk.WORD
        )
        self.resultats_mesures.pack(fill=tk.BOTH, expand=True)
        self.resultats_mesures.config(state=tk.DISABLED)

    def _onglet_compromis(self):
        onglet = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(onglet, text="Compromis T")

        cadre = ttk.LabelFrame(
            onglet, text="Expérience : 3 graines × 300 tentatives par réglage", padding=8
        )
        cadre.pack(fill=tk.X)
        ttk.Label(
            cadre,
            text="L'expérience porte sur l'instance sélectionnée ci-dessus.",
        ).pack(side=tk.LEFT)
        ttk.Button(
            cadre, text="Lancer l'expérience", command=self._experience
        ).pack(side=tk.LEFT, padx=(12, 6))
        ttk.Button(
            cadre,
            text="Enregistrer le CSV...",
            command=self._enregistrer_csv,
        ).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(
            cadre,
            text="Enregistrer le PNG...",
            command=self._enregistrer_png,
        ).pack(side=tk.LEFT)

        panneau = ttk.PanedWindow(onglet, orient=tk.HORIZONTAL)
        panneau.pack(fill=tk.BOTH, expand=True, pady=(8, 0))
        gauche = ttk.Frame(panneau)
        droite = ttk.Frame(panneau)
        panneau.add(gauche, weight=1)
        panneau.add(droite, weight=2)

        self.tableau_compromis = ttk.Treeview(
            gauche, columns=("reglage", "taux"), show="headings", height=9
        )
        self.tableau_compromis.heading("reglage", text="Réglage")
        self.tableau_compromis.heading("taux", text="Taux")
        self.tableau_compromis.column("reglage", width=190, anchor="w")
        self.tableau_compromis.column("taux", width=80, anchor="center")
        self.tableau_compromis.pack(fill=tk.BOTH, expand=True)

        self.figure = Figure(figsize=(6, 4), dpi=100)
        self.axes = self.figure.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.figure, master=droite)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        self._dessiner_courbe({})

    def _onglet_solveur(self):
        onglet = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(onglet, text="Solveur budget")

        cadre = ttk.LabelFrame(
            onglet, text="Résolution à budget fixé (tentative uniforme)", padding=10
        )
        cadre.pack(fill=tk.X)
        ttk.Label(cadre, text="Budget :").grid(row=0, column=0, sticky="w")
        ttk.Spinbox(
            cadre, textvariable=self.budget_var, from_=1, to=100000, width=10
        ).grid(row=0, column=1, sticky="w", padx=(6, 16))
        ttk.Label(cadre, text="Graine :").grid(row=0, column=2, sticky="w")
        ttk.Spinbox(
            cadre, textvariable=self.graine_var, from_=1, to=999999, width=10
        ).grid(row=0, column=3, sticky="w", padx=6)
        ttk.Button(cadre, text="Résoudre", command=self._resoudre).grid(
            row=0, column=4, sticky="w", padx=(18, 0)
        )

        self.resultats_solveur = scrolledtext.ScrolledText(
            onglet, height=14, wrap=tk.WORD
        )
        self.resultats_solveur.pack(fill=tk.BOTH, expand=True, pady=(8, 0))
        self.resultats_solveur.config(state=tk.DISABLED)

    # ------------------------------------------------------------------- actions

    def _maj_temperature(self, valeur):
        self.temperature_label.config(text=f"{float(valeur):.2f}")

    def _probleme_courant(self):
        nom = self.instance_var.get()
        if nom not in self.instances:
            raise ValueError("Sélectionnez une instance valide.")
        return self.instances[nom]["probleme"], self.instances[nom]

    def _ecrire(self, widget, texte):
        widget.config(state=tk.NORMAL)
        widget.delete("1.0", tk.END)
        widget.insert(tk.END, texte)
        widget.config(state=tk.DISABLED)

    def _afficher_instance(self, evenement=None):
        nom = self.instance_var.get()
        infos = self.instances.get(nom)
        if infos is None:
            return
        probleme = infos["probleme"]
        self.resume_var.set(
            f"K = {probleme.capacite}   ·   Cible = {probleme.valeurCible}   ·   "
            f"Optimum = {infos['optimum']}   ·   {len(probleme.objets)} objets"
        )
        self.description_var.set(infos["description"])

        for ligne in self.tableau.get_children():
            self.tableau.delete(ligne)
        noms = infos["noms"]
        for i, objet in enumerate(probleme.objets):
            nom_objet = noms[i] if i < len(noms) else f"Objet {i}"
            densite = objet.valeur / objet.poids if objet.poids else 0
            self.tableau.insert(
                "",
                tk.END,
                values=(i, nom_objet, objet.poids, objet.valeur, f"{densite:.3f}"),
            )
        self.statut_var.set(f"Instance « {nom} » chargée")

    def _mesurer(self):
        try:
            probleme, _ = self._probleme_courant()
            tentatives = int(self.tentatives_var.get())
            graine = int(self.graine_var.get())
            temperature = float(self.temperature_var.get())
            strategie = self.strategie_var.get()
            succes, taux = mesurer_succes(
                probleme, tentatives, graine, strategie, temperature
            )
        except Exception as erreur:
            messagebox.showerror("Erreur", str(erreur))
            return

        texte = (
            f"Instance : {self.instance_var.get()}\n"
            f"Stratégie : {strategie}   ·   T = {temperature:.2f}\n"
            f"Graine : {graine}   ·   Tentatives : {tentatives}\n\n"
            f"Succès : {succes} / {tentatives}\n"
            f"Taux de succès : {taux:.4f}  ({taux:.2%})\n"
        )
        self._ecrire(self.resultats_mesures, texte)
        self.statut_var.set(f"Mesure terminée — taux = {taux:.2%}")

    def _experience(self):
        try:
            probleme, _ = self._probleme_courant()
            resultats = []
            for strategie, temperature in CONFIGURATIONS:
                for graine in GRAINES:
                    succes, taux = mesurer_succes(
                        probleme, 300, graine, strategie, temperature
                    )
                    resultats.append(
                        {
                            "strategie": strategie,
                            "temperature": temperature,
                            "graine": graine,
                            "tentatives": 300,
                            "succes": succes,
                            "taux_succes": taux,
                        }
                    )
            taux = calculer_taux_global(resultats)
            self.derniers_resultats = resultats
        except Exception as erreur:
            messagebox.showerror("Erreur", str(erreur))
            return

        for ligne in self.tableau_compromis.get_children():
            self.tableau_compromis.delete(ligne)
        for (strategie, temperature), valeur in sorted(
            taux.items(), key=lambda element: (element[0][0], element[0][1])
        ):
            self.tableau_compromis.insert(
                "",
                tk.END,
                values=(f"{strategie} (T={temperature:g})", f"{valeur:.4f}"),
            )

        self._dessiner_courbe(taux)
        meilleur = max(taux.items(), key=lambda element: element[1])
        self.statut_var.set(
            f"Expérience terminée — meilleur : {meilleur[0][0]} "
            f"T={meilleur[0][1]:g} ({meilleur[1]:.2%})"
        )

    def _enregistrer_csv(self):
        """Écrit dans un CSV les résultats de la dernière expérience."""
        if not self.derniers_resultats:
            messagebox.showwarning(
                "Aucune donnée",
                "Lancez d'abord l'expérience avant d'enregistrer le CSV.",
            )
            return
        chemin = filedialog.asksaveasfilename(
            title="Enregistrer les résultats (CSV)",
            defaultextension=".csv",
            filetypes=[("Fichiers CSV", "*.csv"), ("Tous les fichiers", "*.*")],
            initialdir=os.path.dirname(os.path.abspath(__file__)),
            initialfile=f"resultats_{self.instance_var.get()}.csv",
        )
        if not chemin:
            return
        try:
            enregistrer_csv(self.derniers_resultats, chemin)
        except Exception as erreur:
            messagebox.showerror("Erreur", str(erreur))
            return
        self.statut_var.set(f"CSV enregistré : {chemin}")
        messagebox.showinfo(
            "CSV enregistré",
            f"{len(self.derniers_resultats)} lignes écrites dans :\n{chemin}",
        )

    def _enregistrer_png(self):
        """Exporte en PNG la courbe actuellement affichée."""
        if not self.derniers_resultats:
            messagebox.showwarning(
                "Aucune courbe",
                "Lancez d'abord l'expérience avant d'exporter le graphique.",
            )
            return
        chemin = filedialog.asksaveasfilename(
            title="Enregistrer le graphique (PNG)",
            defaultextension=".png",
            filetypes=[("Images PNG", "*.png"), ("Tous les fichiers", "*.*")],
            initialdir=os.path.dirname(os.path.abspath(__file__)),
            initialfile=f"courbe_{self.instance_var.get()}.png",
        )
        if not chemin:
            return
        try:
            self.figure.savefig(chemin, dpi=300)
        except Exception as erreur:
            messagebox.showerror("Erreur", str(erreur))
            return
        self.statut_var.set(f"Graphique PNG enregistré : {chemin}")
        messagebox.showinfo(
            "Graphique enregistré", f"Image PNG écrite dans :\n{chemin}"
        )

    def _dessiner_courbe(self, taux):
        self.axes.clear()
        if not taux:
            self.axes.text(
                0.5,
                0.5,
                "Lancez l'expérience pour tracer la courbe",
                ha="center",
                va="center",
                transform=self.axes.transAxes,
            )
            self.canvas.draw()
            return

        temperatures = sorted(
            t for strategie, t in taux if strategie == "densite" and t > 0
        )
        if temperatures:
            self.axes.plot(
                temperatures,
                [taux[("densite", t)] for t in temperatures],
                marker="o",
                label="Softmax densité",
            )
        if ("uniforme", 0) in taux:
            self.axes.axhline(
                y=taux[("uniforme", 0)],
                linestyle="--",
                label="Sélection uniforme",
            )
        if ("densite", 0) in taux:
            self.axes.axhline(
                y=taux[("densite", 0)], linestyle=":", label="Glouton densité"
            )
        self.axes.set_xlabel("Température T")
        self.axes.set_ylabel("Taux de succès")
        self.axes.set_title(f"Influence de T sur « {self.instance_var.get()} »")
        self.axes.set_ylim(0, 1)
        self.axes.grid(True)
        self.axes.legend()
        self.figure.tight_layout()
        self.canvas.draw()

    def _resoudre(self):
        try:
            probleme, infos = self._probleme_courant()
            budget = int(self.budget_var.get())
            graine = int(self.graine_var.get())
            reponse, sac = resoudre_budget(probleme, budget, graine)
        except Exception as erreur:
            messagebox.showerror("Erreur", str(erreur))
            return

        lignes = [
            f"Instance : {self.instance_var.get()}",
            f"Budget : {budget}   ·   Graine : {graine}",
            f"Réponse : {reponse}",
        ]
        if sac is not None:
            noms = infos["noms"]
            choisis = [
                noms[i] if i < len(noms) else f"Objet {i}"
                for i, x in enumerate(sac.contenu)
                if x
            ]
            poids = sum(
                objet.poids for objet, x in zip(probleme.objets, sac.contenu) if x
            )
            valeur = sum(
                objet.valeur for objet, x in zip(probleme.objets, sac.contenu) if x
            )
            lignes += [
                "",
                "Témoin trouvé :",
                f"  Objets : {', '.join(choisis) if choisis else '(aucun)'}",
                f"  Poids emporté : {poids} / {probleme.capacite}",
                f"  Valeur emportée : {valeur} / {probleme.valeurCible}",
            ]
        else:
            lignes += [
                "",
                "Aucun témoin trouvé dans le budget.",
                "« INCONNU » signifie seulement que la recherche a échoué :",
                "cela ne prouve pas que le problème est impossible.",
            ]
        self._ecrire(self.resultats_solveur, "\n".join(lignes) + "\n")
        self.statut_var.set(f"Solveur terminé — réponse : {reponse}")


def main():
    """Lance l'interface graphique."""
    Application().mainloop()


if __name__ == "__main__":
    main()
