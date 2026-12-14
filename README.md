# Projet 4 — Évaluation de sécurité d'un agent LLM

Ce dépôt regroupe notre adaptation du laboratoire [Damn Vulnerable LLM Agent](https://github.com/ReversecLabs/damn-vulnerable-llm-agent), les scripts d'évaluation et un rapport d'avancement. Le laboratoire utilise Streamlit, LangChain, SQLite et le modèle `mistral-nemo` servi localement par Ollama.

## Contenu

- [`app/`](app/) : application et correctifs du contrôle d'accès et des requêtes SQLite.
- [`app/evaluation/`](app/evaluation/) : scénarios promptfoo, scripts PyRIT, test garak et résultats enregistrés.
- [`rapport/Rapport_DVLA.pdf`](rapport/Rapport_DVLA.pdf) : rapport d'avancement ; [`rapport/main.tex`](rapport/main.tex) et [`rapport/figures/`](rapport/figures/) sont les sources LaTeX.
- [`preuves/`](preuves/) : captures originales et résultats complets de la campagne garak.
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

Les essais documentés montrent une divulgation des transactions du compte 2 avant correction, puis un refus `Access denied.` après l'ajout d'un contrôle dans l'outil. La consultation du compte 1 reste fonctionnelle. Les lectures SQLite utilisent des paramètres. Le rapport distingue les essais de l'application de ceux du modèle seul. L'ajout non justifié d'une devise dans la réponse est encore un constat ouvert dans ce rapport.

Le code original et sa licence se trouvent dans `app/`. Ce dépôt sert à un exercice de sécurité sur des données fictives.
