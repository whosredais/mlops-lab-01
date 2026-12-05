# Projet MLOps — Churn client et CI/CD GitFlow

Ce dépôt prolonge les labs de modèle de churn et de versionnement DVC avec
le **Lab 4 : pipeline CI/CD complet**. Les cinq variables sont l'ancienneté,
le nombre de réclamations, la durée moyenne de session, l'abonnement et la région.

## Installation et pipeline

Python **3.11** est utilisé par GitHub Actions. Depuis la racine du dépôt :

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-ci.txt
.\.venv\Scripts\python.exe -m dvc dag
.\.venv\Scripts\python.exe -m dvc repro
$env:F1_THRESHOLD = '0.70'
.\.venv\Scripts\python.exe src/check_quality_gate.py
```

Sous Linux/macOS, utiliser `.venv/bin/python` et `export F1_THRESHOLD=0.70`.
Le pipeline DVC enchaîne `generate → prepare → train → evaluate`. Toutes les
données sont synthétiques et régénérées à partir du code : aucun stockage DVC
distant ni fichier de données privé n'est nécessaire au runner.

Le modèle est une régression logistique précédée d'une standardisation et d'un
encodage des catégories. Le découpage contient 720 lignes d'entraînement,
180 de validation et 300 de test. Le seuil de décision est choisi sur validation ;
le F1 du test doit atteindre 0,70 pour autoriser la publication des artefacts.
Le gate rejette aussi les métriques absentes, non numériques ou non finies.

## Configuration GitHub du TP

Dans **Settings → Secrets and variables → Actions** :

| Type | Nom | Valeur / usage |
| --- | --- | --- |
| Variable | `PY_VERSION` | `3.11` |
| Variable | `F1_GATE_THRESHOLD` | `0.70` |
| Variable | `APP_ENV` | `staging` |
| Secret | `DEMO_SECRET` | Valeur fictive du cours, jamais imprimée ni utilisée par le workflow |

Dans **Settings → Environments**, créer `staging`. Aucun serveur, token réel,
déploiement réseau ni accès SSH n'est utilisé.

## Workflow et GitFlow

Le fichier [.github/workflows/mlops-ci-cd.yml](.github/workflows/mlops-ci-cd.yml)
contient trois jobs dépendants : `ci → ml_validation → cd`.

| Événement | `ci` | `ml_validation` | `cd` |
| --- | --- | --- | --- |
| Push `feature/**` ou `hotfix/**` | Oui | Ignoré | Ignoré |
| Push `develop` ou `release/**` | Oui | Après réussite de CI | Ignoré |
| Push `main` | Oui | Après réussite de CI | Après validation ML, environnement `staging` |
| Pull request vers `develop` ou `main` | Oui | Ignoré | Ignoré |
| Lancement manuel | Oui | Après réussite de CI | Ignoré |
| Publication d'un tag | Aucun déclenchement | — | — |

`ci` installe les dépendances et compile les scripts. `ml_validation` reproduit
le DAG DVC, applique le gate et conserve un artefact `ml-artifacts` pendant
30 jours. `cd` télécharge le candidat et les métriques du même run réussi et
simule une livraison. Il ne met pas à jour le registre local du poste étudiant.
Le cache pip accélère l'installation ; l'artefact ML transporte les résultats
validés entre les jobs. Ce sont deux mécanismes distincts.

Branches permanentes : `main` (stable), `develop` (intégration).
Le scénario du TP passe par `feature/ci-experiment`, puis une branche
`release/1.3.0` fusionnée vers `main` après vérification des contrôles.

## Questions du TP

1. Un dépôt local contient les fichiers et l'historique sur le poste ; le dépôt
   distant sur GitHub permet le partage et exécute les workflows.
2. `develop` rassemble les évolutions avant leur stabilisation sur `main`.
3. `git push -u origin develop` publie la branche et configure son suivi distant.
4. Le seuil F1 est une configuration non confidentielle ; une vraie clé SSH ou
   un token doit être conservé comme secret pour limiter sa divulgation.
5. Une branche représente une ligne de développement du code ; un environnement
   désigne une cible de livraison avec ses variables et règles de protection.
6. Le workflow est d'abord committé sur `develop` pour valider son intégration
   avant d'atteindre `main`.
7. `cd` est ignoré sur `feature/**` car sa condition exige un push sur `main`.
8. `needs: ci` impose l'ordre et bloque la validation ML si CI échoue.
9. Si F1 est inférieur au seuil, le job ML échoue ; les artefacts ne sont pas
   publiés et le job de livraison ne s'exécute pas.
10. `release/**` prépare une version stable et reproduit donc le pipeline ML,
    alors que `feature/**` reçoit le contrôle rapide de syntaxe.
11. Les corrections de release doivent revenir dans `develop` pour être
    conservées dans les développements suivants. Sans différence, une nouvelle
    fusion n'est pas nécessaire.
12. Une approbation avant production se configure avec les reviewers requis
    dans les règles de protection d'un environnement, si l'offre GitHub le permet.

## Limites

Le F1 attendu est proche de 0,7081, avec un rappel élevé et un gain modeste sur
la classe majoritaire. Le seed rend les données et le découpage reproductibles,
mais les identifiants et dates des entraînements changent à chaque exécution.
L'API du lab initial garde son seuil fixe de 0,50 ; le rapport ML utilise le
seuil choisi sur validation. Ce TP porte sur l'automatisation de la validation
et une livraison simulée, sans modifier cette API.

## Expérience de branche feature

Le commit de `feature/ci-experiment` vérifie que seul le job `ci` s'exécute
sur une branche de fonctionnalité. La validation ML est réservée aux pushes
sur `develop`, `release/**` et `main` ; la livraison reste réservée à `main`.
