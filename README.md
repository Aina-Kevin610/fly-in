*This project has been created as part of the 42 curriculum by airandri.*

# Fly-in

## Description

Fly-in est un programme de routage de drones dans un réseau de zones reliées par des connexions. Il lit un fichier de carte, calcule jusqu'à deux itinéraires à faible coût entre la zone de départ et la zone d'arrivée, puis simule les déplacements tout en respectant les capacités des zones et des connexions.

Le projet propose une exécution en terminal, sans interface graphique, ainsi qu'une visualisation animée avec Pygame. Il prend notamment en charge les zones normales, prioritaires, bloquées et restreintes, les limites de capacité et plusieurs drones circulant simultanément.

## Instructions

**Prérequis :** Python 3.10 ou une version ultérieure, ainsi qu'un environnement graphique disponible pour la visualisation Pygame.

Depuis la racine du dépôt, installer les dépendances et lancer une carte :

```sh
make install
make run MAPS=maps/maps/easy/01_linear_path.txt
make lint
```

`MAPS` peut recevoir le chemin de toute carte prise en charge. Sans cette variable, `make run` utilise `maps/maps/easy/01_linear_path.txt`. `make lint` lance les vérifications Flake8 et mypy configurées par le projet.

Pour lancer directement la visualisation Pygame :

```sh
venv/bin/python3 fly_in.py maps/maps/easy/01_linear_path.txt
```

Pour exécuter la simulation en terminal, sans ouvrir de fenêtre :

```sh
venv/bin/python3 fly_in.py --text maps/maps/easy/01_linear_path.txt
```

Pour déboguer une carte avec `pdb` :

```sh
make debug MAPS=maps/maps/easy/01_linear_path.txt
```

Dans la fenêtre Pygame :

- `Espace` ou `P` : mettre en pause ou reprendre.
- `R` : recharger la carte et recommencer la simulation.
- `Echap`, `Q` ou le bouton `Quit` : quitter.
- Le bouton `Pause/Resume` peut également contrôler l'exécution.

Le résultat affiche le nombre total de tours une fois tous les drones arrivés.

## Explication de l'algorithme

### Recherche de chemin

Fly-in utilise une relaxation de type Dijkstra sur des états `(zone, rang)`. Deux étiquettes de distance sont conservées pour chaque zone afin de retenir jusqu'à deux chemins candidats sans boucle. Le coût d'entrée est de deux tours pour une zone restreinte et d'un tour pour les autres zones accessibles. Les zones prioritaires améliorent le départage à coût égal.

Lorsqu'il existe plusieurs chemins, les zones sont explorées selon leur distance puis leur priorité. La recherche conserve les choix de poids le plus faible tout en évitant de revisiter une zone déjà présente dans le chemin courant.

### Affectation et planification

Les drones sont répartis sur les chemins candidats en tenant compte du coût estimé du trajet et de la charge déjà affectée à chaque route. À chaque tour, le simulateur :

1. fait progresser les drones déjà en transit vers une zone restreinte ;
2. applique les capacités des connexions ;
3. libère les zones de départ lorsqu'un drone les quitte ;
4. réserve la capacité des zones de destination, avant même l'arrivée effective ;
5. empêche un drone nouvellement arrivé de repartir durant le même tour.

Les zones de départ et d'arrivée ont une capacité illimitée. Un départ peut être annulé si sa destination ou sa connexion n'est plus disponible. L'affectation et l'ordonnancement sont des heuristiques locales efficaces, mais ils ne garantissent pas un optimum global pour toutes les cartes arbitraires.

## Représentation visuelle

La fenêtre Pygame affiche une carte redimensionnable sur un arrière-plan gris. Les zones sont représentées par des cercles colorés avec leur nom, les liens par des lignes et leur capacité au milieu du segment. Chaque drone est un cercle numéroté animé dont la couleur permet de distinguer les unités.

Le panneau supérieur indique le tour courant et le nombre de drones livrés sur le nombre total. Les mouvements sont interpolés entre leurs positions afin de rendre les déplacements plus faciles à suivre. Lorsqu'un drone traverse une zone restreinte, son repère est placé au milieu de la connexion pendant le transit puis arrivé sur la zone à l'ouverture du tour suivant.

En mode terminal, une ligne correspond à un tour et les déplacements utilisent une notation lisible : `D<ID>-<zone>` pour une arrivée normale, `D<ID>-<source>-<destination>` pour un transit vers une zone restreinte. Les couleurs du terminal reprennent celles définies dans la carte lorsque celui-ci les prend en charge.

Ces représentations donnent un retour immédiat sur les mouvements, les files d'attente, les capacités et le flux global des drones, alors que le mode texte permet les scripts, les tests et les environnements sans interface graphique.

## Exemple d'entrée et de sortie attendue

### Entrée

La carte linéaire `maps/maps/easy/01_linear_path.txt` contient deux drones, une zone de départ `start`, trois zones intermédiaires et finales définies ainsi :

```text
nb_drones: 2

start_hub: start 0 0 [color=green]
hub: waypoint1 1 0 [color=blue]
hub: waypoint2 2 0 [color=blue]
end_hub: goal 3 0 [color=red]

connection: start-waypoint1
connection: waypoint1-waypoint2
connection: waypoint2-goal
```

### Sortie attendue

Commande :

```sh
venv/bin/python3 fly_in.py maps/maps/easy/01_linear_path.txt --text
```

Sortie :

```text
=== FLY-IN ===
maps/maps/easy/01_linear_path.txt
D1-waypoint1
D1-waypoint2 D2-waypoint1
D1-goal D2-waypoint2
D2-goal
Turns: 4
```

Chaque ligne avant `Turns: 4` représente un tour. Le drone `D1` suit le trajet puis `D2` démarre au tour suivant, pour une livraison complète en quatre tours.

## Performances

Résultats mesurés sur les cartes du dépôt :

| Carte | Tours |
| --- | ---: |
| Easy: linear path | 4 |
| Easy: simple fork | 5 |
| Easy: basic capacity | 4 |
| Medium: dead-end trap | 8 |
| Medium: circular loop | 16 |
| Medium: priority puzzle | 7 |
| Hard: maze nightmare | 13 |
| Hard: capacity hell | 16 |
| Hard: ultimate challenge | 27 |
| Challenger: impossible dream | 43 |

## Ressources

- [Documentation Python 3](https://docs.python.org/3/)
- [Algorithme de Dijkstra](https://en.wikipedia.org/wiki/Dijkstra%27s_algorithm)
- [Documentation Flake8](https://flake8.pycqa.org/)
- [Documentation mypy](https://mypy.readthedocs.io/)
