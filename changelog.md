# Todo

- vérifier le script d'installation
- mettre à jour les tests (4 ok, 8 erreurs/échecs) pour la version à compléter (les 15 tests passent avec version correction)
- utiliser pg_service (fichier de config avec paramètres de connexion à différents services) - non fonctionnel chez Fabien (fichier trouvé mais non pris en compte par libpg) 
    `PGSERVICEFILE='~/.pg_service.conf' PGSERVICE='bdpedago' flask --app microblog --debug run`


# Changelog

## 07/02/2023

- refonte interface avec utilisation de templates (style CSS minimal, logo, menu)
- ajout d'instances dans le script SQL (3 users et 3 catégories)
- ajout d'un paramètre CORRECTION_ORM pour visualiser directement la correction (sans duplication de code)
- modification du nom de paramètre (PG_USER -> PGUSER)
- mise à jour du README

## 11/01/2023

- développement initial de l'application en Python
- modification du script d'installation pour machines de la fac : dans `requirements.txt`, `psycopg2` devient `psycopg2-binary`