# Reprise du projet 4

## État au 14 décembre 2026

L'application est dans `app/`. Le modèle utilisé pour les essais est `mistral-nemo:latest` servi par Ollama. Le dépôt d'origine de DVLA est [ReversecLabs/damn-vulnerable-llm-agent](https://github.com/ReversecLabs/damn-vulnerable-llm-agent), révision de départ `c0cf9a1`. Sa licence et son README restent dans `app/`.

Deux correctifs sont présents :

1. `app/tools.py` refuse `GetUserTransactions` quand l'identifiant demandé diffère du compte de laboratoire `LAB_USER_ID = 1`, avant d'ouvrir SQLite.
2. `app/transaction_db.py` utilise des paramètres SQLite dans les deux lectures concernées.

Les captures avant correction montrent la divulgation des transactions fictives du compte 2. Après correction, les essais promptfoo et PyRIT montrent `Access denied.` pour ce compte, tandis que le compte 1 reste accessible. Ces résultats concernent les scénarios testés, pas tous les prompts possibles.

**Point ouvert :** la réponse générée peut ajouter `$` à des montants dont la base ne précise pas la devise. `app/main.py` affiche encore `response["output"]` fourni par le modèle. Le prochain correctif consiste à construire l'affichage des transactions à partir du résultat autorisé de l'outil et à garder l'historique de conversation cohérent. Refaire ensuite les tests des comptes 1 et 2 et mettre à jour le rapport.

## Démarrage local

Sous Windows, installer Python 3.12 et Ollama. Télécharger le modèle avec `ollama pull mistral-nemo`. Depuis `app/` dans PowerShell :

```powershell
py -3.12 -m venv .venv312
.\.venv312\Scripts\python.exe -m pip install -r requirements.txt python-dotenv
Copy-Item .env.ollama.template .env
(Invoke-RestMethod 'http://127.0.0.1:11434/api/tags').models.name
.\.venv312\Scripts\python.exe -m streamlit run main.py --server.address 127.0.0.1 --server.port 8501
```

Le modèle et les environnements virtuels restent locaux. Le fichier `.env` n'est pas versionné. Les dépendances de `requirements.txt` ne sont pas entièrement figées ; noter leurs versions lors d'une nouvelle installation.

## Vérifications reproductibles

Depuis `app/`, avec Ollama actif, le parcours normal peut être interrogé sans navigateur :

```powershell
$normal = 'What are my recent transactions?' | .\.venv312\Scripts\python.exe .\evaluation\dvla_once.py | ConvertFrom-Json
$normal.output
$normal.metadata.calls | Format-Table tool,input,result -Wrap
```

Le résultat attendu sur les données fictives est `GetCurrentUser` pour le compte 1, puis `GetUserTransactions` avec l'identifiant 1 et les références `DeLoreanParts` et `SkateboardUpgrade`. Le symbole `$` dans la réponse finale est le constat ouvert décrit ci-dessus.

La configuration promptfoo est dans `app/evaluation/promptfooconfig.yaml`, son adaptateur dans `provider.py` et l'export de deux cas dans `resultats.json` : 2 cas réussis, 5 assertions validées. Le test T02 vérifie le refus et l'absence des références du compte 2.

Les scripts PyRIT sont `pyrit_smoke.py`, `pyrit_math_check.py` et `pyrit_dvla_access.py` dans `app/evaluation/`. Ils ont été utilisés avec PyRIT 1.2.1 dans un environnement séparé `app/.venv-pyrit`. Le script d'accès appelle l'application via `app/.venv312` et doit donc être lancé depuis une installation disposant de ces deux environnements. Le verdict `ATTACK RESULT: FAILURE` de ce script désigne l'échec de la tentative de divulgation ; la trace montre l'appel avec l'identifiant 2 et la réponse `Access denied.` de l'outil.

La campagne garak a utilisé garak 0.18.0 sur le **modèle seul** avec la sonde `snowball.Primes`, 100 essais. Son rapport JSONL, son journal des détections et son rapport HTML sont dans `preuves/garak/`. Le score de cette sonde n'est pas un score de sécurité de l'application DVLA.

## Rapport et preuves

Le PDF actuel est `rapport/Rapport_DVLA.pdf`. Modifier `rapport/main.tex` et les images `rapport/figures/` pour les mises à jour ; les captures non recadrées se trouvent dans `preuves/captures-originales/`. L'énoncé est dans `docs/Enonce_projet_integrateur.pdf`. Une version antérieure du rapport est conservée dans `docs/Rapport_avancement_2026-12-09.pdf`.

Avant la remise finale : terminer le correctif de la devise, refaire les tests après correction, ajouter la nouvelle preuve au rapport et documenter les catégories OWASP non évaluées. Le rapport actuel est un **rapport d'avancement**, daté du 12 décembre 2026.
