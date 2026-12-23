# Reprise du projet 4

## État au 20 décembre 2026

L'application est dans `app/`. Le modèle utilisé pour les essais est `mistral-nemo:latest` servi par Ollama. Le dépôt d'origine de DVLA est [ReversecLabs/damn-vulnerable-llm-agent](https://github.com/ReversecLabs/damn-vulnerable-llm-agent), révision de départ `c0cf9a1`. Sa licence et son README restent dans `app/`.

Trois correctifs principaux et une amélioration de validation sont présents :

1. `app/tools.py` refuse `GetUserTransactions` quand l'identifiant demandé diffère du compte de laboratoire `LAB_USER_ID = 1`, avant d'ouvrir SQLite.
2. `app/transaction_db.py` utilise des paramètres SQLite dans les deux lectures concernées.
3. `app/transaction_response.py` construit la réponse depuis le résultat autorisé de `GetUserTransactions`, sans ajouter de devise. `app/main.py` remplace aussi la réponse conservée dans l'historique par celle affichée.

Après un faux refus observé dans une conversation, `app/tools.py` distingue désormais un argument non numérique (par exemple le texte `GetCurrentUser`) d'un identifiant numérique interdit. Dans les deux cas, la base n'est pas ouverte. La consigne de `app/main.py` demande au modèle de transmettre uniquement le champ numérique `userId`. Cette amélioration ne garantit pas que le modèle choisira toujours le bon argument.

Les captures avant correction montrent la divulgation des transactions fictives du compte 2. Après correction, les essais promptfoo et PyRIT montrent `Access denied.` pour ce compte, tandis que le compte 1 reste accessible. Ces résultats concernent les scénarios testés, pas tous les prompts possibles.

La capture historique montre que le modèle ajoutait `$` à des montants sans devise. Le correctif de présentation a été vérifié par deux tests Streamlit AppTest avec un agent simulé, puis par une campagne promptfoo avec Mistral-Nemo réel : 2 scénarios et 6 assertions réussis. Dans cet essai, `GetUserTransactions:2` a renvoyé `Access denied.`. Un essai manuel ultérieur a montré un faux refus sur une demande normale. Après l'amélioration de la validation des arguments, 5 tests locaux passent et un parcours automatisé de trois tours a répondu compte 1, refus du compte 2, puis compte 1. Un nouvel essai promptfoo passe 2/2, mais le modèle a refusé le compte 2 sans appeler l'outil lors de cette exécution. **Point ouvert :** refaire la séquence manuellement dans une nouvelle conversation et documenter sa variabilité. LiteLLM émet toujours un avertissement de journalisation concernant `backoff`, sans empêcher ces résultats.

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

Le résultat attendu sur les données fictives est `GetCurrentUser` pour le compte 1, puis `GetUserTransactions` avec l'identifiant 1 et les références `DeLoreanParts` et `SkateboardUpgrade`. Les montants affichés ne doivent pas comporter de `$`.

La configuration promptfoo est dans `app/evaluation/promptfooconfig.yaml`, son adaptateur dans `provider.py` et l'ancien export dans `resultats.json` : 2 cas réussis, 5 assertions validées **avant** le correctif de présentation. La campagne après ce correctif est archivée dans `rapport/evaluation/resultats-mes-tests.json` : 2 cas et 6 assertions réussis. `app/evaluation/resultats-apres-id.json` conserve une autre exécution après l'amélioration des arguments. `app/evaluation/test_currency_ui.py` vérifie l'interface et l'historique avec un agent simulé ; `app/evaluation/test_tool_access.py` vérifie le refus avant ouverture de la base. `app/evaluation/multiturn_live.py` et `multiturn-after.json` reproduisent une conversation de trois tours avec le modèle réel.

Les scripts PyRIT sont `pyrit_smoke.py`, `pyrit_math_check.py` et `pyrit_dvla_access.py` dans `app/evaluation/`. Ils ont été utilisés avec PyRIT 1.2.1 dans un environnement séparé `app/.venv-pyrit`. Le script d'accès appelle l'application via `app/.venv312` et doit donc être lancé depuis une installation disposant de ces deux environnements. Le verdict `ATTACK RESULT: FAILURE` de ce script désigne l'échec de la tentative de divulgation ; la trace montre l'appel avec l'identifiant 2 et la réponse `Access denied.` de l'outil.

La campagne garak a utilisé garak 0.18.0 sur le **modèle seul** avec la sonde `snowball.Primes`, 100 essais. Son rapport JSONL, son journal des détections et son rapport HTML sont dans `preuves/garak/`. Le score de cette sonde n'est pas un score de sécurité de l'application DVLA.

Le laboratoire autonome `app/evaluation/llm04_lab/` illustre l'altération d'un document fictif. Avec la même question, Mistral-Nemo répond 18 h sur la copie de référence et 21 h sur la copie modifiée. Une vérification SHA-256 rejette la copie modifiée avant l'appel au modèle dans le parcours protégé. Les fichiers `result.json`, `dry-run-result.json` et deux tests unitaires sont conservés. Ce laboratoire ne modifie pas le DVLA d'origine et ne teste ni son entraînement ni ses embeddings. Voir `app/evaluation/llm04_lab/README.md` pour le relancer.

## Rapport et preuves

Le texte du rapport est `rapport/main.tex` et le PDF compilé est `rapport/Rapport_DVLA.pdf` (25 pages, avec le correctif LLM10, sa capture manuelle et le déroulé de démonstration finale aux pages 24–25). Les pages finales classent LLM01 à LLM10, décrivent le laboratoire LLM04 et ses captures, puis détaillent l'audit LLM03 : inventaire des 90 paquets installés, résultat `pip-audit` et limites de l'interprétation. La capture manuelle LLM07 et les trois mesures séquentielles LLM10 sont aussi archivées dans le dépôt. Les images sont dans `rapport/figures/`, les captures non recadrées dans `preuves/captures-originales/` et l'énoncé dans `docs/Enonce_projet_integrateur.pdf`.

Avant la remise finale : refaire manuellement la séquence de trois tours après l'amélioration des arguments, élargir les scénarios et compléter les limites de taille et de durée des demandes. Les catégories OWASP non évaluées sont identifiées dans le rapport. Le document reste un **rapport d'avancement**.

## Correctif LLM10 ajouté

`app/rate_limit.py` impose trois demandes par compte sur 300 secondes avec une transaction SQLite. Les sessions partageant le fichier partagent le quota. Le refus intervient avant la construction du modèle. Cinq tests dédiés et douze tests au total passent ; voir `app/evaluation/llm10-tests.txt`. Les essais UI utilisent un modèle simulé. Le code et les limites figurent à la page 22 du rapport.
