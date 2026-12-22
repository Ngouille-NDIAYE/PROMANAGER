# ProManager V2 - SQLite

## Présentation

ProManager est une application Python de gestion des demandes.

Ce projet a été réalisé dans le cadre du cours
de Programmation avancée avec Python en Master 2
à MIT University Dakar.

Responsable du cours : Dr Lamine YADE.

## Fonctionnalités

L'application permet de :

- Créer une demande.
- Lister les demandes.
- Rechercher une demande.
- Affecter une demande à un responsable.
- Clôturer une demande.
- Supprimer une demande.
- Conserver les données dans SQLite.

## Architecture

Le projet contient les fichiers suivants :

- modeles.py : classes Utilisateur et Demande.
- base.py : connexion et initialisation SQLite.
- depot.py : opérations sur la base de données.
- console.py : interface utilisateur.

## Technologies

- Python 3
- SQLite
- Git
- Visual Studio Code

## Lancement

Depuis le dossier principal PROMANAGER :

python -m promanager.console

## Base de données

Les données sont enregistrées dans :

promanager.sqlite3

Ce fichier est créé automatiquement au premier lancement.

## Vérifications effectuées

1. Création de la demande Incident réseau.
2. Affectation de la demande à Moussa.
3. Passage du statut Nouvelle à En cours.
4. Clôture de la demande.
5. Refus de réaffectation après clôture.
6. Création et suppression d'une demande de test.

7. Vérification de la persistance après redémarrage.

## Résultat

La demande Incident réseau a été enregistrée
avec le statut Clôturée et le responsable Moussa.

La suppression de la demande de test a également
été vérifiée après redémarrage.

## Limites

L'application utilise deux utilisateurs prédéfinis :
Awa et Moussa.

Elle fonctionne dans une console Python.