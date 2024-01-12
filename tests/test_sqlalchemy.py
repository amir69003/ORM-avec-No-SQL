from pytest import fixture
from flask import Flask
import sqlalchemy
from sqlalchemy import delete, func
from microblog import create_app
from microblog.modeles import db, User, Categorie, Billet
from microblog.requetes import *


@fixture
def app():
    yield create_app()


@fixture
def app_ctx(app: Flask):
    with app.app_context():
        yield


@fixture
def user1(app_ctx):
    db.session.query(User).filter(User.email == "user1@example.org").delete()
    db.session.commit()
    user = User(email="user1@example.org", pseudo="user1")
    db.session.add(user)
    db.session.commit()
    yield user
    db.session.delete(user)
    db.session.commit()


@fixture
def categorie1(app_ctx):
    db.session.query(Categorie).filter(Categorie.nom == "categorie1").delete()
    db.session.commit()
    categorie = Categorie(nom="categorie1")
    db.session.add(categorie)
    db.session.commit()
    yield categorie
    db.session.delete(categorie)
    db.session.commit()


@fixture
def categorie2(app_ctx):
    db.session.query(Categorie).filter(Categorie.nom == "categorie2").delete()
    db.session.commit()
    categorie = Categorie(nom="categorie2")
    db.session.add(categorie)
    db.session.commit()
    yield categorie
    db.session.delete(categorie)
    db.session.commit()


@fixture
def billet1(user1, categorie1):
    titre = "billet1"
    contenu = "contenu1"
    db.session.execute(
        delete(Billet).where(
            Billet.titre == titre and Billet.id_cat == categorie1.id_cat
        )
    )
    db.session.commit()
    billet = create_billet(titre, contenu, categorie1.nom, user1.email)
    db.session.add(billet)
    db.session.commit()
    yield billet
    db.session.delete(billet)
    db.session.commit()


def test_user_model_create(app_ctx):
    user = User(email="create_user1@none.org", pseudo="create_user1")
    db.session.query(User).filter(User.email == user.email).delete()
    db.session.commit()
    assert db.session.get(User, user.email) is None
    db.session.add(user)
    db.session.commit()
    db.session.delete(user)
    db.session.commit()


def test_categorie_model_create(app_ctx):
    cat = Categorie(nom="categorie1")
    db.session.query(Categorie).filter(Categorie.nom == cat.nom).delete()
    db.session.commit()
    db.session.add(cat)
    db.session.commit()


def test_billet_model_create_fail_no_categorie(app_ctx, user1):
    billet = Billet(
        titre="titre1", contenu="contenu1", id_cat=-1, user_email=user1.email
    )
    try:
        db.session.add(billet)
        db.session.commit()
        assert False, "Should not allow this insert"
    except sqlalchemy.exc.IntegrityError:
        db.session.rollback()


def test_billet_model_create_fail_no_user(app_ctx, categorie1):
    billet = Billet(
        titre="titre1",
        contenu="contenu1",
        id_cat=categorie1.id_cat,
        user_email="inexistant",
    )
    try:
        db.session.add(billet)
        db.session.commit()
        assert False, "Should not allow this insert"
    except sqlalchemy.exc.IntegrityError:
        db.session.rollback()


def test_billet_create(app_ctx, user1, categorie1):
    db.session.query(Billet).filter(
        Billet.id_cat == categorie1.id_cat and Billet.user_email == user1.email
    ).delete()
    billet = Billet(
        titre="titre1",
        contenu="contenu1",
        id_cat=categorie1.id_cat,
        user_email=user1.email,
    )
    db.session.add(billet)
    db.session.commit()
    db.session.delete(billet)
    db.session.commit()


def test_billet_create_obj(app_ctx, user1, categorie1):
    db.session.query(Billet).filter(
        Billet.id_cat == categorie1.id_cat and Billet.user_email == user1.email
    ).delete()
    billet = Billet(
        titre="titre1",
        contenu="contenu1",
        categorie=categorie1,
        user=user1,
    )
    db.session.add(billet)
    db.session.commit()
    db.session.delete(billet)
    db.session.commit()


def test_billet_create_twice_fails(app_ctx, user1, categorie1):
    db.session.query(Billet).filter(
        Billet.id_cat == categorie1.id_cat and Billet.user_email == user1.email
    ).delete()
    billet = Billet(
        titre="titre1",
        contenu="contenu1",
        id_cat=categorie1.id_cat,
        user_email=user1.email,
    )
    billet2 = Billet(
        titre="titre1",
        contenu="contenu1",
        id_cat=categorie1.id_cat,
        user_email=user1.email,
    )
    db.session.add(billet)
    db.session.commit()
    try:
        db.session.add(billet2)
        db.session.commit()
        assert False, "Should not allow this insert"
    except sqlalchemy.exc.IntegrityError:
        db.session.rollback()
        db.session.query(Billet).filter(
            Billet.id_cat == categorie1.id_cat and Billet.user_email == user1.email
        ).delete()


def test_get_user_by_email(app_ctx, user1):
    user = get_user_by_email(user1.email)
    assert user.email == user1.email
    assert user.pseudo == user1.pseudo


def test_create_user(app_ctx):
    email2 = "user2@example.org"
    pseudo2 = "pseudo2"
    db.session.execute(delete(User).where(User.email == email2))
    db.session.commit()
    user = create_user(email2, pseudo2)
    assert user.email == email2
    assert user.pseudo == pseudo2
    assert (
        1
        == db.session.execute(
            select(func.count(User.email)).where(User.email == email2)
        ).scalar_one_or_none()
    )
    db.session.execute(delete(User).where(User.email == email2))
    db.session.commit()


def test_get_all_categories(app_ctx, categorie1, categorie2):
    nb_cats = db.session.execute(
        select(func.count(Categorie.id_cat))
    ).scalar_one_or_none()
    assert nb_cats >= 2
    cats = get_all_categories()
    assert len(cats) == nb_cats


def test_get_or_create_categorie(app_ctx):
    nom = "categorie3"
    db.session.execute(delete(Categorie).where(Categorie.nom == nom))
    db.session.commit()
    cat1 = get_or_create_categorie(nom)
    cat2 = get_or_create_categorie(nom)
    assert cat1.id_cat == cat2.id_cat
    assert (
        db.session.execute(
            select(func.count(Categorie.id_cat)).where(Categorie.nom == nom)
        ).scalar_one_or_none()
        == 1
    )
    db.session.execute(delete(Categorie).where(Categorie.nom == nom))
    db.session.commit()


def test_create_billet(app_ctx, user1, categorie1):
    titre = "billet3"
    contenu = "contenu3"
    db.session.execute(
        delete(Billet).where(
            Billet.titre == titre and Billet.id_cat == categorie1.id_cat
        )
    )
    db.session.commit()
    billet = create_billet(titre, contenu, categorie1.nom, user1.email)
    assert (
        1
        == db.session.execute(
            select(func.count(Billet.titre)).where(
                Billet.titre == titre and Billet.id_cat == categorie1.id_cat
            )
        ).scalar_one_or_none()
    )
    assert billet.titre == titre
    assert billet.contenu == contenu
    db.session.execute(
        delete(Billet).where(
            Billet.titre == titre and Billet.id_cat == categorie1.id_cat
        )
    )
    db.session.commit()


def test_get_billet(billet1):
    assert get_billet(billet1.titre, billet1.categorie.nom) is not None


def test_update_billet(billet1):
    contenu1b = "contenu1b"
    billet1b = update_billet(billet1.titre, billet1.categorie.nom, contenu1b)
    billet1c = get_billet(billet1.titre, billet1.categorie.nom)
    assert billet1b.contenu == contenu1b
    assert billet1c.contenu == contenu1b
