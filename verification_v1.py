from modeles import Utilisateur
from gestionnaire import Gestionnaire


def refuse(action):
    try:
        action()
    except ValueError:
        return

    raise AssertionError(
        "Une ValueError était attendue"
    )


g = Gestionnaire()

a = Utilisateur(1, "Awa")

r = Utilisateur(2, "Moussa", "responsable")

d = g.creer("Incident réseau", a, "Haute")

assert d.id == 1
assert d.statut == "Nouvelle"

refuse(lambda: g.creer("", a))

e = g.creer("Ampoule défectueuse", a)

assert e.id == 2

refuse(lambda: g.obtenir(99))

refuse(lambda: g.affecter(1, a))

refuse(lambda: g.cloturer(1))

g.affecter(1, r)

assert d.responsable is r
assert d.statut == "En cours"

g.cloturer(1)

assert d.statut == "Clôturée"

refuse(lambda: g.cloturer(1))

refuse(lambda: g.affecter(1, r))

refuse(
    lambda: setattr(d, "priorite", "Urgente")
)

assert len(g.filtrer("Haute")) == 1

assert len(Gestionnaire().lister()) == 0

print("Tous les contrôles V1 réussissent")
