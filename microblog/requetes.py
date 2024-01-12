from microblog.modeles import db, User, Categorie, Billet
from sqlalchemy import select

# Contantes servant de bouche-trou en attendant l'implémentation des fonction de requêtes

USER_B = User()
USER_B.email = "faux-email@rien.org"
USER_B.pseudo = "faux-user"

CATEGORIE_B = Categorie()
CATEGORIE_B.billets = []
CATEGORIE_B.nom = "fausse-categorie"

BILLET_B = Billet()
BILLET_B.titre = "faux-titre-billet"
BILLET_B.contenu = "faux contenu"
BILLET_B.user = USER_B
BILLET_B.categorie = CATEGORIE_B

CATEGORIE_B.billets.append(BILLET_B)

# Attention, on est dans flask-sqlalchemy, donc on utilisera db.session
# et pas un objet session créé pour l'occasion


def get_user_by_email(email):
    # TODO: changer pour requêter la base de données
    return USER_B


def create_user(email, pseudo):
    # TODO: faire l'insersion
    return USER_B  # remplacer par l'utilisateur créé

def get_all_users():
    # Retourne le pseudo et email de tous les utilisateurs
    # TODO: changer pour requêter la base de données
    return [USER_B]

def get_all_categories():
    # TODO: modifier la fonction pour retourner toutes les catégories
    # TODO: changer pour requêter la base de données
    return [CATEGORIE_B]

def get_all_billets():
    # TODO: modifier la fonction pour retourner tous les billets
    return [BILLET_B]

def get_or_create_categorie(nom):
    # Attention, le nom n'est pas la clé primaire, donc on ne peut pas utiliser session.get
    # On va donc passer par query et first pour récupérer
    # TODO: changer pour requêter la base de données et éventuellement ajouter une categorie
    return CATEGORIE_B


def get_billet(titre, categorie):
    # TODO: changer pour requêter la base de données
    return BILLET_B


def create_billet(titre, contenu, nom_categorie, email_utilisateur):
    # TODO: faire l'insersion en base
    return BILLET_B  # remplacer par le billet créé


def update_billet(titre, nom_categorie, nouveau_contenu):
    # TODO: faire la modification en base
    return BILLET_B  # remplacer par le billet modifié
