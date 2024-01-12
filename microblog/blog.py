from flask import session, request, redirect, url_for, Flask, flash, render_template
from urllib.parse import quote
from os import environ
from os import path
from microblog.requetes import *


USER_EMAIL = "user_email"  # clé utilisée dans la session
 

def check_user():
    """Vérifie si l'utilisateur est authentifié
    
    Returns: l'email de l'utilisateur connecté, ou None
    """
    if USER_EMAIL in session and session[USER_EMAIL] is not None:
        return session[USER_EMAIL]
    return None


def register_routes(app: Flask):
    @app.route("/")
    def index():
        """Construit la page d'accueil
        
        Returns: str : le code HTML de la page d'accueil
        """
        logged_user = check_user()
        nb_categories = len(get_all_categories())
        nb_utilisateurs = len(get_all_users())
        nb_billets = len(get_all_billets())
        return render_template('accueil.html', logged_user=logged_user, nb_categories=nb_categories, nb_utilisateurs=nb_utilisateurs, nb_billets=nb_billets)    

    @app.route("/login", methods=["POST"])
    def login():
        """Gère l'authentification de l'utilisateur et retourne sur la page d'accueil
        
        Returns: str : le code HTML de la page d'accueil
        """
        email = request.form.get("email", "").strip()
        if len(email) > 0:
            user = get_user_by_email(email)
            if user is not None:
                session[USER_EMAIL] = user.email
                flash(f"Bienvenue, {user.pseudo} !", "success")
            else:
                session.pop(USER_EMAIL, "")
                flash(f"Erreur : l'utilisateur '{email}' est inconnu.", "error")
        else:
            flash(f"Erreur : l'email ne peut pas être vide.", 'error')
        return redirect(url_for("index"))

    @app.route("/logout", methods=["POST"])
    def logout():
        """Gère la déconnexion de l'utilisateur et retourne sur la page d'accueil
        
        Returns: str : le code HTML de la page d'accueil
        """
        session.pop(USER_EMAIL, "")
        flash("Vous avez été déconnecté.e.", "success")
        return redirect(url_for("index"))

    @app.route("/categories")
    def categories():
        """Affiche les catégories
        
        Returns: str : le code HTML de la page des catégories
        """
        categories = get_all_categories()
        logged_user = check_user()
        return render_template('categories.html', logged_user=logged_user, categories=categories)

    @app.route("/utilisateurs")
    def utilisateurs():
        utilisateurs=get_all_users()
        logged_user = check_user()
        return render_template('utilisateurs.html', logged_user=logged_user, utilisateurs=utilisateurs)

    @app.route("/creer_utilisateur_formulaire")
    def creer_utilisateur_formulaire():
        """Affiche le formulaire d'inscription d'un nouvel utilisateur
        
        Returns: str : le code HTML de la page d'inscription
        """
        logged_user = check_user()
        return render_template('creer-utilisateur.html', logged_user=logged_user)

    @app.route("/creer-utilisateur", methods=["POST"])
    def creer_utilisateur():
        """Gère la création d'un nouvel utilisateur, et revient sur l'accueil
        
        Returns: str : le code HTML de la page d'inscription
        """
        email = request.form.get("champ_email", "").strip()
        pseudo = request.form.get("champ_pseudo", "").strip()
        if len(email) > 0:
            user = get_user_by_email(email)  # verifie si utilisateur déjà existant
            if user is not None :
                flash(f"Erreur : un utilisateur existe déjà avec cet email ({email}).", 'error')
            else:  # insertion nouvvel utilisateur
                user = create_user(email, pseudo)
                if user is not None:
                    session[USER_EMAIL] = user.email
                    flash(f"Inscription réussie pour {user.email}.", 'success')
                    flash(f"Bienvenue, {user.pseudo} !", "success")
                else:
                    flash(f"Erreur : l'utilisateur '{email} ({pseudo})' n'a pas été créé.", 'error')
        else:
            flash(f"Erreur : l'email ne peut pas être vide.", 'error')
        return redirect(url_for("index"))

    @app.route("/billets")
    def billets():
        """Affiche les billets
        
        Returns: str : le code HTML de la page des billets
        """
        billets = get_all_billets()
        logged_user = check_user()
        return render_template('billets.html', logged_user=logged_user, billets=billets)

    @app.route("/billet", methods=["GET"])
    def billet():
        """Affiche un billet
        
        Returns: str : le code HTML de la page du billet
        """
        logged_user = check_user()
        titre = request.args.get("titre", "").strip()
        categorie = request.args.get("categorie", "").strip()
        billet = get_billet(titre, categorie)
        if billet is None:
            flash(f"Erreur : le billet '{titre}' n'a pas été trouvé.", 'error')
            return redirect(url_for("index"))
        est_modifiable = False
        if logged_user == billet.user_email:
            est_modifiable = True
        return render_template('billet.html', logged_user=logged_user, billet=billet, est_modifiable=est_modifiable)

    @app.route("/creer_billet_formulaire")
    def creer_billet_formulaire():
        """Affiche le formulaire de création d'un nouveau billet
        
        Returns: str : le code HTML de la page de création billet
        """
        logged_user = check_user()
        return render_template('creer-billet.html', logged_user=logged_user)

    @app.route("/creer-billet", methods=["POST"])
    def creer_billet():
        """Gère la création d'un nouveau billet
        
        Returns: str : le code HTML de la page de création billet, avec un message indiquant le succès ou échec de la création
        """
        logged_user = check_user()
        if logged_user is None:
            flash(f"Connectez-vous pour poster un billet.", 'error')
        else:
            titre = request.form.get("titre", "").strip()
            categorie = request.form.get("categorie", "").strip()
            contenu = request.form.get("contenu", "").strip()
            billet = create_billet(titre, contenu, categorie, logged_user)
            if billet is None:
                flash(f"Erreur : le billet n'a pas été créé.", 'error')
            else:
                flash(f"Le billet {billet.titre} a bien été créé dans la catégorie {billet.categorie.nom}.", 'success')
        return redirect(url_for("creer_billet_formulaire"))

    @app.route("/modifier-billet", methods=["POST"])
    def modifier_billet():
        logged_user = check_user()
        titre = request.form.get("titre", "").strip()
        categorie = request.form.get("categorie", "").strip()
        contenu = request.form.get("contenu", "").strip()
        billet = get_billet(titre, categorie)
        print(titre)
        print(categorie)
        if billet is None:
            flash(f"Erreur : le billet '{titre}' n'a pas été trouvé.", 'error')
        else:
            if logged_user != billet.user_email:
                flash(f"Erreur : vous ne pouvez pas modifier le billet '{titre}' qui appartient à l'utilisateur {billet.user_email}.", 'error')
            else:
                billet = update_billet(titre, categorie, contenu)
                if billet is None:
                    flash(f"Erreur : le billet '{titre}' n'a pas pu être modifié.", 'error')
                else:
                    flash(f"Le billet '{titre}' a bien été modifié.", 'success')
        return redirect(url_for("billets"))

