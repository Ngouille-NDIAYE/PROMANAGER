# ProManager V3 — Module 4

Application de gestion des demandes avec FastAPI, SQLite, une console et une page de suivi.

## Installation

Depuis le dossier racine, sous PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install "fastapi>=0.115,<1" "pydantic>=2,<3" uvicorn
```

Python 3.10 ou supérieur est nécessaire. Si l’environnement existe déjà, activez-le sans le recréer.

## Démarrage

```powershell
python -m uvicorn promanager.api:app --reload
```

- Page de suivi : http://127.0.0.1:8000/
- Documentation interactive : http://127.0.0.1:8000/docs
- État du service : http://127.0.0.1:8000/sante

La base `promanager.sqlite3` est initialisée à la racine si nécessaire. La console utilise la même base

```powershell
python -m promanager.console
```

La variable facultative `PROMANAGER_DB` permet de choisir un autre fichier SQLite.

## Fichiers

- `promanager/base.py` ouvre et initialise SQLite.
- `promanager/modeles.py` contient les règles métier de Demande et Utilisateur.
- `promanager/depot.py` lit et enregistre les demandes.
- `promanager/api.py` expose les routes HTTP et valide les entrées.
- `promanager/index.html` affiche la liste et permet son actualisation.
- `promanager/console.py` propose les opérations depuis le terminal.
- `tests/test_module4.py` vérifie les échanges HTTP sur une base temporaire.

## Contrat HTTP

| Méthode et chemin | Résultat |
| --- | --- |
| GET /demandes | Liste des demandes |
| GET /demandes/{numero} | Consultation, 404 si absent |
| POST /demandes | Création, 201 |
| PUT /demandes/{numero}/responsable | Affectation avec responsable_id |
| POST /demandes/{numero}/cloture | Clôture d’une demande en cours |
| DELETE /demandes/{numero} | Suppression, 204 |

Exemple de corps pour la création

```json
{"titre":"Accès plateforme","demandeur_id":1,"priorite":"Haute"}
```

La priorité vaut Normale par défaut. Les entrées invalides produisent 422, les éléments absents 404 et les transitions impossibles 409.

## Vérifications

```powershell
python -m unittest discover -s tests -v
```

Le test lance un serveur local sur un port libre, utilise une base temporaire, puis redémarre le serveur pour vérifier la persistance.

Pour le contrôle manuel, créez une deuxième demande dans /docs, laissez-la Nouvelle, affectez-la au responsable 2 puis cliquez sur Actualiser dans la page de suivi. Le statut doit devenir En cours sans doublon.

## Choix de réalisation

Les règles de transition restent dans le modèle métier afin que la console et l’API les appliquent ensemble. Chaque opération ouvre sa connexion SQLite et la ferme après usage. La page utilise les routes de la même application et recharge la liste à chaque actualisation.

Les utilisateurs de démonstration sont Awa (1) et Moussa (2) lors de la création d’une base vide. Les bases existantes conservent leurs données.

Les fichiers `.venv/`, `__pycache__/` et les bases SQLite de démonstration restent hors des nouveaux commits.

## Résultats observés

Les essais automatisés ont été exécutés sur une base temporaire.

| Manipulation | Code observé | Interprétation |
| --- | --- | --- |
| GET /sante et /demandes | 200 | Service et liste accessibles |
| POST valide | 201 | Demande créée |
| GET numéro absent | 404 | Demande absente |
| GET numéro non numérique | 422 | Paramètre invalide |
| POST titre trop court ou priorité inconnue | 422 | Entrée refusée |
| POST clôture avant affectation | 409 | Transition refusée |
| PUT responsable avec utilisateur 1 | 409 | Rôle incompatible |
| PUT responsable absent | 404 | Utilisateur absent |
| PUT responsable 2 | 200 | Statut En cours |
| GET après redémarrage | 200 | Affectation conservée |
| POST clôture | 200 | Statut Clôturée |
| POST clôture répétée | 409 | Transition refusée |
| DELETE puis GET | 204 puis 404 | Suppression confirmée |
| GET / | 200 | Page de suivi disponible |

La [capture du suivi](docs/capture-suivi.png) montre la deuxième demande après affectation à Moussa et actualisation de la page. Elle a été réalisée dans le navigateur avec une base temporaire.