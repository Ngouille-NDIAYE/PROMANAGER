"""Tests HTTP du module 4 sur une base SQLite temporaire."""
import json
import os
import socket
import tempfile
import threading
import time
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import uvicorn


class TestModule4(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dossier = tempfile.TemporaryDirectory()
        cls.ancien_chemin = os.environ.get("PROMANAGER_DB")
        os.environ["PROMANAGER_DB"] = os.path.join(cls.dossier.name, "test.sqlite3")
        from promanager.api import app
        cls.app = app
        cls.demarrer()

    @classmethod
    def demarrer(cls):
        cls.sock = socket.socket()
        cls.sock.bind(("127.0.0.1", 0))
        cls.url = "http://127.0.0.1:" + str(cls.sock.getsockname()[1])
        cls.serveur = uvicorn.Server(uvicorn.Config(cls.app, log_level="error"))
        cls.thread = threading.Thread(target=cls.serveur.run, kwargs={"sockets": [cls.sock]}, daemon=True)
        cls.thread.start()
        for _ in range(200):
            if cls.serveur.started:
                return
            if not cls.thread.is_alive():
                break
            time.sleep(.05)
        raise RuntimeError("Le serveur de test n’a pas démarré")

    @classmethod
    def arreter(cls):
        cls.serveur.should_exit = True
        cls.thread.join(10)
        cls.sock.close()

    @classmethod
    def tearDownClass(cls):
        cls.arreter()
        cls.dossier.cleanup()
        if cls.ancien_chemin is None:
            os.environ.pop("PROMANAGER_DB", None)
        else:
            os.environ["PROMANAGER_DB"] = cls.ancien_chemin

    def requete(self, methode, chemin, corps=None):
        donnees = None if corps is None else json.dumps(corps).encode("utf-8")
        requete = Request(self.url + chemin, data=donnees, method=methode,
                          headers={"Content-Type": "application/json"})
        try:
            with urlopen(requete, timeout=5) as reponse:
                contenu = reponse.read()
                return reponse.status, contenu
        except HTTPError as exc:
            with exc:
                return exc.code, exc.read()

    def test_parcours_complet(self):
        def verifier(methode, chemin, attendu, corps=None):
            code, contenu = self.requete(methode, chemin, corps)
            print(f"{methode} {chemin} → {code}")
            self.assertEqual(code, attendu, contenu)
            return contenu

        verifier("GET", "/sante", 200)
        verifier("GET", "/demandes", 200)
        creee = json.loads(verifier("POST", "/demandes", 201, {
            "titre": "Accès plateforme", "demandeur_id": 1, "priorite": "Haute"
        }))
        n = creee["id"]
        chemin = f"/demandes/{n}"
        self.assertEqual(creee["statut"], "Nouvelle")
        verifier("GET", "/demandes/999999", 404)
        verifier("GET", "/demandes/abc", 422)
        verifier("POST", "/demandes", 422, {"titre": "VPN", "demandeur_id": 0, "statut": "Clôturée"})
        verifier("POST", "/demandes", 422, {"titre": "Autre demande", "demandeur_id": 1, "priorite": "Urgente"})
        verifier("POST", chemin + "/cloture", 409)
        verifier("PUT", chemin + "/responsable", 409, {"responsable_id": 1})
        verifier("PUT", chemin + "/responsable", 404, {"responsable_id": 999999})
        self.assertEqual(json.loads(verifier("GET", chemin, 200))["statut"], "Nouvelle")
        affectee = json.loads(verifier("PUT", chemin + "/responsable", 200, {"responsable_id": 2}))
        self.assertEqual(affectee["statut"], "En cours")
        self.assertEqual(affectee["responsable"], "Moussa")
        verifier("GET", "/", 200)
        # Une nouvelle instance du serveur relit la même base.
        self.arreter()
        self.demarrer()
        self.url = type(self).url
        self.assertEqual(json.loads(verifier("GET", chemin, 200))["statut"], "En cours")
        cloturee = json.loads(verifier("POST", chemin + "/cloture", 200))
        self.assertEqual(cloturee["statut"], "Clôturée")
        verifier("POST", chemin + "/cloture", 409)
        verifier("DELETE", chemin, 204)
        verifier("GET", chemin, 404)


if __name__ == "__main__":
    unittest.main(verbosity=2)
