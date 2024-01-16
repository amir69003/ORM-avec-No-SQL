from microblog.database import db
from sqlalchemy.orm import relationship


class User(db.Model):
    __tablename__ = "users"
    email = db.Column(db.String, primary_key=True)
    pseudo = db.Column(db.String)


class Categorie(db.Model):
    __tablename__ = "categorie"
    id_cat = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String)
    # association bi-directionnelle Categorie <-> Billet
    billets = relationship("Billet", back_populates="categorie")


class Billet(db.Model):
    __tablename__ = "billet"
    titre = db.Column(db.String, primary_key=True)

    # Contrairement à Java/JPA, on gère explicitement le champs de clé étrangère ici
    # La gestion de la clé primaire composite se fait simplement en ajoutant primary_key=True
    # Sur plusieurs colonnes
    id_cat = db.Column(
        db.Integer,
        db.ForeignKey(Categorie.id_cat),
        primary_key=True,
        autoincrement=False,
    )
    contenu = db.Column(db.String)
    # Clé étrangère vers le User
    user_email = db.Column(db.String, db.ForeignKey(User.email))

    # Références vers les objets désignés par les clé étrangère déclarée ci-dessus
    categorie = relationship(Categorie, back_populates="billets")
    user = relationship(User)
