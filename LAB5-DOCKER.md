# Lab 5 — Déploiement conteneurisé du modèle Churn

Le projet reprend le pipeline local du Lab 1 et son API FastAPI. Les dépendances
sont épinglées aux versions de l'environnement d'entraînement, avec Python 3.13
et scikit-learn 1.7.2. Les artefacts locaux préexistants sont conservés.

## Premiers conteneurs Docker

```powershell
docker --version
docker ps
docker run -d --name demo-nginx -p 127.0.0.1:8080:80 nginx
curl.exe http://127.0.0.1:8080
docker stop demo-nginx
docker rm demo-nginx
docker run -it --name demo-ubuntu ubuntu bash
```

Dans Ubuntu, utiliser `ls`, `cat /etc/os-release`, `pwd`,
`apt-get update`, `apt-get install -y curl` et `exit`.
Puis vérifier avec `docker ps -a` et supprimer `demo-ubuntu`.

## Lancer l'API

Depuis la racine du projet, le modèle actif est indiqué dans
`registry/current_model.txt`. Si les artefacts sont absents, le build régénère
les données synthétiques, entraîne, évalue et active un modèle qui franchit
le gate F1 de 0,60 ainsi que le score de la baseline.

```powershell
docker build -t churn-api:latest .
docker run -d --name churn-api-demo -p 127.0.0.1:8000:8000 churn-api:latest
Invoke-RestMethod http://127.0.0.1:8000/health
$body = @{tenure_months=48; num_complaints=0; avg_session_minutes=60; plan_type='premium'; region='EU'; request_id='req-safe'} | ConvertTo-Json
Invoke-RestMethod http://127.0.0.1:8000/predict -Method Post -ContentType application/json -Body $body
docker exec churn-api-demo ls logs
docker exec churn-api-demo head logs/predictions.log
docker stop churn-api-demo
docker rm churn-api-demo
```

La documentation interactive est à http://127.0.0.1:8000/docs pendant le démarrage.
La publication de port est limitée à la machine locale.

## Docker Compose

```powershell
docker compose up
# Dans un autre terminal, effectuer les deux appels HTTP ci-dessus.
# Ctrl+C dans le premier terminal pour arrêter le service.
docker compose up -d
docker compose ps
docker compose logs -f churn-api
# Ctrl+C pour quitter le suivi des logs.
docker compose down
```

Compose monte le dossier `logs/` de la machine dans `/app/logs`, ce qui
préserve les journaux de prédiction lors du retrait du conteneur.

## Git et DVC

Git versionne le Dockerfile, la configuration Compose, les dépendances et le
code. La branche issue du Lab 4 sur GitHub conserve le DAG et le verrou DVC,
ainsi que les workflows CI/CD. Les sorties DVC peuvent être générées à partir
de données synthétiques, puis le registre active le modèle accepté. Docker
empaquette l'API, ses dépendances et son modèle actif dans une image exécutable.

Les commandes de déploiement ne requièrent ni Minikube ni Kubernetes.
