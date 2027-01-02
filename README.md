<div align="center">

<p><img src="assets/logo-fss.png" alt="Logo de la Faculté des Sciences de Sfax" width="96"></p>

# Conception des réseaux

</div>

# Clinique El-Amel – Architecture réseau

Projet réalisé par **Amal Karaoud** et **Mahdi Ghozzi**
Conception des réseaux, Master professionnel MPI1, Faculté des Sciences de Sfax, 2026-2027. Enseignant : Monsieur Badr Siala.

Remplacement d'un réseau « à plat » par une architecture à cœur réduit redondant, pour une clinique de deux bâtiments reliés par 660 m de fibre.

## Ouvrir les livrables

- **[Dossier technique (PDF)](docs/Dossier_Technique.pdf)** 
- **[Maquette Packet Tracer (PKT)](maquette/Clinique_El-Amel_public.pkt?raw=true)** : se télécharge, puis s'ouvre avec Cisco Packet Tracer 9.0.1

![Maquette dans Packet Tracer](docs/captures/topologie.png)

## Résultats principaux

| Sujet | Résultat |
|---|---|
| Alimentation PoE | 390 W, répartis sur 7 commutateurs d'accès de 370 W |
| Ports RJ45 | 103 raccordés, 28,5 % de réserve |
| Liaison entre bâtiments | OS2 (l'OM4 s'arrête à 400 m en 10 Gbit/s), deux tracés distincts |
| Arrêt calculé, imagerie vers cœur | 12,9 min/an, contre 156 sur un chemin unique |
| Cloisonnement | 5 VLAN métier, isolation VLAN 30 / VLAN 50 prouvée dans Packet Tracer |

Les hypothèses et les limites de ces chiffres sont détaillées dans le dossier.

![Architecture logique](docs/schemas/logique.svg)

## Contenu

| Dossier | Contenu |
|---|---|
| [`docs/Dossier_Technique.pdf`](docs/Dossier_Technique.pdf) | Dossier complet |
| [`docs/schemas/`](docs/schemas) | Schémas physique, logique, maquette, câblage, disponibilité (SVG) |
| [`docs/captures/`](docs/captures) | Preuves des essais dans Packet Tracer |
| [`configs/maquette/`](configs/maquette) | Configurations des 3 commutateurs de la maquette |
| [`configs/cible/`](configs/cible) | Cœur C9500 et accès C9200L (non exécutées sur du matériel réel) |
| [`maquette/`](maquette) | Maquette Packet Tracer 9.0.1 |
| [`outils/verifier.py`](outils/verifier.py) | 55 contrôles de cohérence, sans dépendance |

## Vérifier les configurations

```
python outils/verifier.py
```

Aucun secret n'est présent : chaque valeur `<...>` est à remplacer avant déploiement.
