# Projet 4 — Évaluation de sécurité d'un agent LLM

Ce dépôt regroupe notre adaptation du laboratoire [Damn Vulnerable LLM Agent](https://github.com/ReversecLabs/damn-vulnerable-llm-agent), les scripts d'évaluation et un rapport d'avancement. Le laboratoire utilise Streamlit, LangChain, SQLite et le modèle `mistral-nemo` servi localement par Ollama.

## Contenu

- [`app/`](app/) : application et correctifs du contrôle d'accès et des requêtes SQLite.
- [`app/evaluation/`](app/evaluation/) : scénarios promptfoo, scripts PyRIT, test garak et résultats enregistrés. Le [laboratoire LLM04](app/evaluation/llm04_lab/) est autonome et utilise des documents fictifs.
- [`rapport/Rapport_DVLA.pdf`](rapport/Rapport_DVLA.pdf) : rapport d'avancement de 25 pages, avec les questions, commandes et explications de la démonstration finale aux pages 24–25 ; [`rapport/main.tex`](rapport/main.tex) et [`rapport/figures/`](rapport/figures/) sont les sources LaTeX.
- [`preuves/`](preuves/) : captures originales et résultats complets de la campagne garak.
- [`preuves/captures-utilisees/`](preuves/captures-utilisees/) : dossier rassemblant les 20 figures du rapport, les captures originales archivées et les deux captures LLM04.
- [`docs/`](docs/) : énoncé et ancienne version du rapport d'avancement.

Pour reprendre le travail en équipe, commencer par [`REPRISE.md`](REPRISE.md).

## Exécution locale sous Windows

Installer Python 3.12 et Ollama, puis télécharger le modèle avec `ollama pull mistral-nemo`. Depuis `app/` dans PowerShell :

```powershell
py -3.12 -m venv .venv312
.\.venv312\Scripts\python.exe -m pip install -r requirements.txt python-dotenv
Copy-Item .env.ollama.template .env
.\.venv312\Scripts\python.exe -m streamlit run main.py --server.address 127.0.0.1 --server.port 8501
```

L'API Ollama doit répondre sur `http://127.0.0.1:11434`. Le fichier `.env` local et les environnements Python ne sont pas versionnés.

## État des essais

Les essais documentés montrent une divulgation des transactions du compte 2 avant correction, puis un refus `Access denied.` après l'ajout d'un contrôle dans l'outil. La consultation du compte 1 reste fonctionnelle. Les lectures SQLite utilisent des paramètres. La réponse aux transactions est maintenant construite depuis le résultat autorisé, sans inventer de devise, et l'historique affiche cette même réponse. Le rapport distingue les essais de l'application de ceux du modèle seul.

## Limitation des demandes LLM10

Le correctif LLM10 dans `app/rate_limit.py` autorise trois demandes par compte sur cinq minutes. `main.py` le consulte avant de construire le modèle. Le quota SQLite est partagé entre les sessions qui utilisent le même fichier `request_quota.db` (ignoré par Git). Une demande admise consomme une place même si le modèle échoue. Les douze tests de régression passent ; cinq concernent le quota. Trace : [`llm10-tests.txt`](app/evaluation/llm10-tests.txt).

Depuis `app/`, avec l'environnement Python de DVLA :

```powershell
.\.venv312\Scripts\python.exe -m unittest discover -s evaluation -p 'test_*.py' -v
```

Les tests utilisent une base temporaire et un modèle simulé pour vérifier le refus avant appel. Le laboratoire utilise le compte fixe 1 ; tous ses visiteurs partagent donc le même quota. Pour une démonstration manuelle, trois demandes sont admises, la quatrième affiche le délai restant. Attendre cinq minutes libère les anciennes réservations. Le contrôle ne plafonne pas les jetons ni la durée d'une demande.

## Démonstration LLM04 séparée

Le [laboratoire LLM04](app/evaluation/llm04_lab/README.md) teste l'effet d'un document fictif modifié sur une réponse. Avec la même question, Mistral-Nemo répond **18 h** lorsque le bulletin du musée indique 18 h, puis **21 h** lorsque la copie indique 21 h. Un contrôle SHA-256 refuse la copie modifiée avant tout appel au modèle dans le parcours protégé. Les [résultats Ollama](app/evaluation/llm04_lab/result.json) et deux tests unitaires sont conservés.

Pour reproduire depuis PowerShell, avec `python` disponible :

```powershell
Set-Location .\app\evaluation\llm04_lab
python -m unittest -v test_lab.py
python .\run.py --dry-run --output .\dry-run-result.json
python .\run.py --model mistral-nemo:latest --output .\result.json
```

La dernière commande exige qu'Ollama serve déjà `mistral-nemo:latest` sur `127.0.0.1:11434`. Ce laboratoire ne modifie pas DVLA et ne démontre pas un empoisonnement du modèle ou de l'application d'origine. Il illustre l'intégrité d'une source de contexte ajoutée pour l'exercice ; il n'entraîne pas le modèle et ne crée pas d'embeddings.

Le code original et sa licence se trouvent dans `app/`. Ce dépôt sert à un exercice de sécurité sur des données fictives.
