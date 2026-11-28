# Lab 1 — Du notebook au mini-système production-ready

Mini-projet MLOps de prédiction du **churn client** : génération de données synthétiques, préparation, entraînement, évaluation, registre local de modèles, API FastAPI, détection de dérive et rollback.

Lab du cours : [MLIAEdu — Lab 1](https://mliaedu.toubkalit.com/student/courses/41/labs/282).

## Objectif

À partir de cinq caractéristiques d'un client, estimer sa probabilité de départ : `0` signifie qu'il reste et `1` qu'il quitte le service. Le projet illustre le cycle de vie d'un modèle au-delà de son entraînement.

| Variable | Description |
| --- | --- |
| `tenure_months` | Ancienneté en mois |
| `num_complaints` | Nombre de réclamations |
| `avg_session_minutes` | Durée moyenne d'une session |
| `plan_type` | Abonnement `basic` ou `premium` |
| `region` | Région `NA`, `EU`, `AF` ou `AS` |

## Structure

```text
mlops-lab-01/
├── src/
│   ├── generate_data.py   # Génération reproductible de 1 200 clients
│   ├── prepare_data.py    # Nettoyage et contrôles qualité
│   ├── pipeline_utils.py  # Chemins, JSON et empreintes SHA-256
│   ├── train.py           # Pipeline sklearn et choix du seuil sur validation
│   ├── evaluate.py        # Évaluation sur le test réservé
│   ├── register.py        # Quality gate et activation d'une version
│   ├── api.py             # Service de prédiction FastAPI
│   ├── monitor_drift.py   # Surveillance des variables numériques
│   └── rollback.py        # Retour à un modèle accepté précédent
├── data/                  # CSV bruts, nettoyés et splits
├── models/                # Candidat et modèles sauvegardés (.joblib)
├── registry/              # Métadonnées, historique et pointeur actif
├── reports/               # Métriques et compte rendu de vérification
├── logs/                  # Logs générés localement (exclus de Git)
└── requirements.txt
```

Les données incluses sont synthétiques. Les modèles et les rapports du travail réalisé sont conservés pour permettre l'inspection du résultat. L'environnement virtuel et les secrets ne sont pas versionnés.

## Installation

Environnement vérifié : **Python 3.13.5**, scikit-learn **1.7.2**. Les modèles fournis ont été entraînés avec scikit-learn 1.7.2 ; utiliser la même version pour les recharger.

```powershell
git clone https://github.com/whosredais/mlops-lab-01.git
cd mlops-lab-01
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Sous Linux/macOS, remplacer `.\.venv\Scripts\python.exe` par `./.venv/bin/python` dans les commandes suivantes.

## Rejouer le pipeline

Depuis la racine du dépôt :

```powershell
.\.venv\Scripts\python.exe src/generate_data.py
.\.venv\Scripts\python.exe src/prepare_data.py
.\.venv\Scripts\python.exe src/train.py --version v3 --seed 42
.\.venv\Scripts\python.exe src/evaluate.py
.\.venv\Scripts\python.exe src/register.py --gate-f1 0.70
```

Ces commandes régénèrent les données, le candidat et les rapports locaux. Un entraînement crée un nouvel identifiant d'exécution. Le registre n'active le candidat que si **F1 ≥ 0,70** et **F1 > F1 de la classe majoritaire**. Un refus laisse le modèle actif inchangé et renvoie un code de sortie non nul.

Le pipeline applique `StandardScaler` aux variables numériques, `OneHotEncoder(handle_unknown="ignore")` aux catégories et une `LogisticRegression`. Le découpage stratifié contient **720 lignes d'entraînement, 180 de validation et 300 de test**. Le seuil est choisi sur la validation ; l'évaluation finale utilise le test sans réentraînement.

Les empreintes SHA-256 relient le candidat, ses métadonnées et le jeu de test. Un rapport périmé ou incohérent est rejeté avant la promotion.

## Résultats fournis

Source : `reports/metrics.json` et `registry/current_model.json`.

| Mesure sur le test | Valeur |
| --- | ---: |
| Seuil choisi sur validation | 0,31 |
| Accuracy | 0,5933 |
| Précision | 0,5736 |
| Rappel | 0,9250 |
| F1 | 0,7081 |
| F1 au seuil 0,50 | 0,6790 |
| F1 de la classe majoritaire | 0,6957 |

Le candidat passe le gate de 0,70. Son rappel est élevé, avec de nombreuses fausses alertes et un gain de F1 modeste par rapport à la référence. Les versions `v1` et `v2` fournies ont des identifiants distincts mais la même empreinte de modèle ; `v2` est active dans le registre livré.

## Démarrer et appeler l'API

```powershell
.\.venv\Scripts\python.exe -m uvicorn api:app --app-dir src --host 127.0.0.1 --port 8000
```

- Documentation interactive : <http://127.0.0.1:8000/docs>
- État : `GET /health`
- Prédiction : `POST /predict`

Dans un autre terminal PowerShell :

```powershell
Invoke-RestMethod -Uri 'http://127.0.0.1:8000/health'

$body = @{
    tenure_months = 6
    num_complaints = 3
    avg_session_minutes = 12.5
    plan_type = 'basic'
    region = 'AF'
    request_id = 'demo-001'
} | ConvertTo-Json

Invoke-RestMethod -Uri 'http://127.0.0.1:8000/predict' -Method Post -ContentType 'application/json' -Body $body
```

La réponse contient la probabilité, la prédiction, la version du modèle, les variables normalisées, l'identifiant de requête et la latence d'inférence. Chaque appel à `/predict` ajoute une ligne JSON dans `logs/predictions.log`. Le modèle est chargé à nouveau lorsque le nom du fichier actif change.

## Surveillance et rollback

Après quelques appels à l'API :

```powershell
.\.venv\Scripts\python.exe src/monitor_drift.py
```

Le script analyse au maximum les 200 dernières requêtes. Pour chacune des trois variables numériques, il calcule `abs(moyenne_récente - moyenne_entraînement) / écart_type_entraînement`. Une valeur supérieure ou égale à 2,5 déclenche une alerte. Le branchement vers un service externe est simulé ; aucune alerte réseau n'est envoyée par ce script.

Pour revenir au modèle accepté précédent :

```powershell
.\.venv\Scripts\python.exe src/rollback.py
```

Le rollback restaure le pointeur actif, l'alias `models/model.joblib`, les métadonnées et les statistiques du scaler. Une version précise peut être choisie avec `--target` suivi du nom exact d'un fichier modèle accepté figurant dans `registry/metadata.json`.

## Limites connues de cette version du lab

- L'API applique actuellement un seuil fixe de **0,50**, tandis que l'évaluation utilise **0,31**. Ses décisions ne correspondent donc pas au point de fonctionnement du rapport principal ; une amélioration consiste à charger le seuil depuis les métadonnées du modèle actif.
- `/health` vérifie le pointeur de registre, sans charger le modèle pour vérifier une inférence réelle.
- `train.py` écrit les statistiques de surveillance dès l'entraînement du candidat. Si un futur candidat est refusé, ces statistiques peuvent différer de celles du modèle actif.
- La détection de dérive porte sur les moyennes numériques et ne mesure pas une baisse réelle de performance. Les anciens logs ne sont pas filtrés par version du modèle.
- Le registre est local. Ce prototype pédagogique ne comprend pas de déploiement distant, d'authentification API ni d'automatisation CI/CD.

## Vérification du dépôt

Le compte rendu `reports/verification.md` précise les vérifications effectuées sur une copie isolée, afin de préserver les modèles et les résultats du lab fournis ici.
