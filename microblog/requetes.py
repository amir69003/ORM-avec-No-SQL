from microblog.modeles import db, User, Categorie, Billet
from sqlalchemy import select
from flask import current_app

# Contantes servant de bouche-trou en attendant l'implémentation des fonction de requêtes

USER_B = User()
USER_B.email = "rien_u@rien.org"
USER_B.pseudo = "rien_u"

CATEGORIE_B = Categorie()
CATEGORIE_B.billets = []
CATEGORIE_B.nom = "rien_c"

BILLET_B = Billet()
BILLET_B.titre = "rien_b"
BILLET_B.contenu = "rien_b_c"
BILLET_B.user = USER_B
BILLET_B.categorie = CATEGORIE_B

CATEGORIE_B.billets.append(BILLET_B)

# Attention, on est dans flask-sqlalchemy, donc on utilisera db.session
# et pas un objet session créé pour l'occasion

def get_user_by_email(email):
    """Récupère un utilisateur à partir d'un email
    Args:
        email (str): email de l'utilisateur recherché

    Returns:
        User: instance d'utilisateur, ou None
    """
    # Email est la clé primaire de user on peut donc utiliser session.get(class,pk)
    return db.session.get(User, email)


def create_user(email, pseudo):
    # On créée l'objet, on l'ajoute et on commit. Rmq: pas forcément pertinent de
    # faire le commit dans cette fonction, on pourrait en laisser le soin aux
    # fonctions appelantes
    user = User(email=email, pseudo=pseudo)
    db.session.add(user)
    db.session.commit()
    return user


def get_all_users():
    # Retourne le pseudo et email de tous les utilisateurs
    return db.session.query(User).all()


def get_all_categories():
    # On récupère toutes les catégories avec session.execute(select(class)).all()
    # select(class) <-> select * from class
    # session.execute fournit un cursor sur la requête
    # all() met le résultat dans une list
    return db.session.query(Categorie).all()


def get_or_create_categorie(nom):
    # Attention, le nom n'est pas la clé primaire, donc on ne peut pas utiliser session.get
    # On va donc passer par query et first pour récupérer
    categorie = db.session.execute(
        select(Categorie).filter(Categorie.nom == nom)
    ).first()  # attention first renvoie un tuple
    if categorie is None:
        categorie = Categorie(nom=nom)
        db.session.add(categorie)
        db.session.commit()
    else:
        categorie = categorie[0]  # premier elt du tuple
    return categorie


def get_all_billets():
    # Retourne les informations sur les tous les billets
    return db.session.query(Billet).all()


def get_billet(titre, categorie):
    # On récupère d'abord la catégorie avec son nom
    cat = db.session.execute(
        select(Categorie).filter(Categorie.nom == categorie)
    ).first()
    if cat is None:
        current_app.logger.warning("Categorie non trouvée: %s", categorie)
        return None  # La catégorie et donc le billet n'existent pas
    else:
        cat = cat[0]
    # Clé composite, on peut utiliser un dict ou un tuple dans session.get
    # Ici on a choisi le dict pour être plus explicite
    result = db.session.get(Billet, {"titre": titre, "id_cat": cat.id_cat})
    return result


def create_billet(titre, contenu, nom_categorie, email_utilisateur):
    cat = get_or_create_categorie(nom_categorie)
    user = get_user_by_email(email_utilisateur)
    if user is None:
        return None  # ou lancer une exception sur l'inexistance de l'utilisateur
    billet = Billet(
        titre=titre, id_cat=cat.id_cat, contenu=contenu, user_email=user.email
    )
    db.session.add(billet)
    db.session.commit()
    return billet


def update_billet(titre, nom_categorie, nouveau_contenu):
    billet = get_billet(titre, nom_categorie)
    billet.contenu = nouveau_contenu
    db.session.commit()
    return billet
