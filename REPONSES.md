# TP 2 · Réponses

Binôme :

## Question 1


## Question 2


## Question 3

Seulement `api_liste` et `api_detail`, parce qu'elles utilisaient `asdict`, réservé aux dataclass : elles appellent maintenant `materiel.en_dict()`. `catalogue`, `par_categorie` et `fiche` n'ont pas changé.

Les vues ne savaient pas d'où venaient les données : elles passaient déjà par `chercher`, `filtrer` et `compter_par_categorie`. Comme ces fonctions gardent leur nom, leurs paramètres et leur exception, on peut remplacer la liste Python par l'ORM sans toucher à leurs appelants.


## Question 4

10 requêtes au lieu d'une (`Expected to perform 1 queries but 10 were done`).

1 requête lit les 9 matériels, puis `en_dict()` lit `self.categorie.slug` pour chacun, ce qui déclenche à chaque fois une requête pour charger la catégorie : 1 + 9 = 10. C'est le problème « N+1 ». Il y a une requête par matériel, même quand plusieurs partagent la même catégorie, car chaque objet a son propre cache. `select_related("categorie")` fait une jointure SQL et ramène tout en une seule requête.


## Question 5

Pas à l'appel de `filtrer()` : un QuerySet est paresseux, il ne fait que décrire la requête. Elle part quand on a besoin des résultats, ici quand on le parcourt :

- pour les pages HTML, au `{% for materiel in materiels %}` du template, pendant le `render()` ;
- pour l'API, à la compréhension de liste de `api_liste`.


## Question 6

Une vérification dans la vue ne protège que cette vue. Les données peuvent aussi arriver par l'administration, une commande, le shell, `loaddata`, un autre service ou du SQL direct. La contrainte s'applique à toutes ces écritures, même si on oublie la vérification ou si le code contient un bug : une période inversée lève une `IntegrityError` et n'est jamais enregistrée.

La vérification côté application reste utile, mais pour une autre raison : afficher un message clair à l'utilisateur au lieu d'une erreur 500. Les deux se complètent.


## Question 7


## Question 8

Non. L'administration est faite pour le personnel de confiance qui gère les données : les responsables du matériel, qui tiennent le catalogue à jour et traitent les demandes. Il faut un compte `is_staff` et des permissions pour y entrer.

Elle ne convient pas aux étudiants qui réservent :

- **Droits trop larges** : les permissions portent par défaut sur tout un modèle. Un étudiant autorisé à modifier les réservations pourrait modifier celles des autres, choisir un autre emprunteur ou valider sa propre demande.
- **Pas de parcours métier** : elle montre les tables et leurs champs. Elle ne propose pas les matériels libres à une date donnée et, telle quelle, n'empêche pas deux réservations qui se chevauchent.

Les étudiants ont donc besoin de vraies pages sur le site, où l'emprunteur est l'utilisateur connecté, où le statut n'est pas modifiable et où les règles de réservation sont appliquées.


## Question 9

Parce que l'application fonctionne comme prévu : un matériel déjà pris est un cas normal, que le code sait traiter. `WARNING` signale un fait à surveiller, par exemple beaucoup de refus sur le même matériel, qui indiqueraient qu'il en faudrait un deuxième.

`ERROR` est réservé à ce qui a échoué et demande une intervention : base inaccessible, exception imprévue. Si chaque refus était une `ERROR`, les vraies pannes seraient noyées dans le journal.

## Question 10

Une double réservation. Les deux demandes vérifient en même temps, voient toutes les deux la caméra libre, puis créent chacune leur réservation. La transaction seule ne suffit pas, car aucune des deux ne voit ce que l'autre n'a pas encore validé. La contrainte de C.2 n'aide pas non plus : elle ne regarde qu'une réservation à la fois.

Avec `select_for_update()`, la première demande verrouille la ligne du matériel. La seconde attend la fin de la transaction, vérifie ensuite, voit la réservation et reçoit `MaterielIndisponible`.

Remarque : SQLite ne sait pas verrouiller une ligne et Django y ignore `select_for_update()`. Le verrou prend son effet avec PostgreSQL ou MySQL, par exemple.

## Question 11

1. Les mots de passe, et plus généralement les secrets : jetons, clés d'API, identifiants de session.
2. Les données personnelles ou sensibles : numéro de carte bancaire, données de santé, adresse.

Un journal est un fichier en clair, conservé longtemps, copié et lu par plusieurs personnes. C'est pourquoi `reserver()` n'y écrit que l'identifiant de l'utilisateur, sans son nom ni le motif de la réservation.
