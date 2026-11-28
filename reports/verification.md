# Vérification du dépôt

Vérification effectuée le 28 novembre 2026 avec Python 3.13.5 et les versions directes de `requirements.txt`.

Les commandes ont été exécutées dans une copie isolée. Les scripts et artefacts d'origine sont préservés.

- OK — Syntaxe des neuf scripts Python valide
- OK — Empreinte du candidat fourni conforme
- OK — Empreinte du test fourni conforme
- OK — Rapport fourni lié aux bonnes métadonnées
- OK — Pipeline rejoué : mêmes métriques et même seuil que le rapport fourni
- OK — Gate refusé à 0,99 : modèle actif conservé
- OK — Deux versions enregistrées avec des fichiers distincts
- OK — Fonction /health : version active correcte
- OK — Fonction /predict : prédiction, probabilité et normalisation valides
- OK — Validation Pydantic : ancienneté négative rejetée
- OK — Prédiction journalisée en JSON
- OK — Schéma OpenAPI : routes /health et /predict déclarées
- OK — Script de surveillance exécuté sur les requêtes de vérification
- OK — Rollback : version acceptée précédente restaurée
- OK — API : rechargement de l'ancienne version après rollback

Les fonctions de l'API ont été appelées directement avec des modèles Pydantic. Les échanges HTTP réels n'ont pas été vérifiés : le client de test HTTP est resté bloqué dans cet environnement et a été interrompu.

Les artefacts placés dans Git ont aussi été comparés octet par octet aux fichiers fournis pour préserver leurs empreintes.

Ces contrôles valident le fonctionnement local ; ils ne constituent pas une validation par la plateforme du cours.

Les limites fonctionnelles, dont le seuil fixe de l'API, restent décrites dans le README.
