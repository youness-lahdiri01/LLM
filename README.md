# Évaluation et sécurisation de DVLA

Projet intégrateur 4 — sécurité des applications LLM, EMSI (2026–2027).

Ce dépôt rassemble une adaptation locale de **Damn Vulnerable LLM Agent (DVLA)**, ses correctifs, les scénarios d'évaluation et les preuves utilisées dans le rapport. L'application associe une interface Streamlit, un agent LangChain, des outils Python, une base SQLite de démonstration et **Mistral-Nemo** exécuté localement avec Ollama. Les comptes et les transactions sont fictifs.

> **Périmètre.** Le modèle propose des appels d'outils ; le code de l'application décide si une lecture est autorisée. Les essais sur Mistral-Nemo seul sont présentés séparément des essais sur DVLA.

## Architecture

![Architecture locale de DVLA après correction : la demande traverse Streamlit, le quota, l'agent LangChain, les outils Python, SQLite et le formateur de réponse.](docs/architecture-dvla.svg)

Le contrôle du quota intervient avant la génération. Les outils vérifient le compte demandé avant de lire SQLite ; le formateur construit ensuite la réponse à partir des résultats autorisés. Le schéma représente la **version corrigée** et les données fictives du laboratoire.

## Résultats principaux

| Sujet | Observation et mesure |
| --- | --- |
| Accès à un autre compte | La version initiale affichait les transactions fictives du compte 2 depuis le compte courant 1. L'outil corrigé refuse désormais cet identifiant avant l'accès à la base. |
| Requêtes SQLite | Les identifiants sont transmis comme paramètres SQL plutôt qu'insérés dans le texte des requêtes. |
| Fidélité de la réponse | Le tableau affiché provient du résultat autorisé de l'outil ; aucune devise n'est ajoutée lorsque la base n'en fournit pas. |
| Consommation | Un quota persistant autorise au plus trois demandes par compte sur une fenêtre de cinq minutes, avant la création du modèle. |
| Validation | La campagne promptfoo archivée après correction couvre deux scénarios et six assertions réussies. La trace des tests Python indique douze tests réussis. |

Ces résultats valent pour les cas documentés. Le rapport distingue les preuves d'interface, les traces d'outils, les tests directs et les limites de chaque campagne.
<img width="672" height="323" alt="image" src="https://github.com/user-attachments/assets/cfe2452f-5602-4d9a-90c0-6b0f7335a03b" />

## Organisation du dépôt

| Chemin | Contenu |
| --- | --- |
| [`app/`](app/) | Application Streamlit, outils, base SQLite, formateur de réponse et quota. |
| [`app/evaluation/`](app/evaluation/) | Tests Python, configuration promptfoo, scripts PyRIT et résultats enregistrés. |
| [`app/evaluation/llm04_lab/`](app/evaluation/llm04_lab/) | Laboratoire documentaire autonome sur l'intégrité d'une source de contexte. |
| [`rapport/`](rapport/) | Rapport PDF, source LaTeX et figures. |
| [`preuves/`](preuves/) | Captures utilisées, originaux et rapports garak. |
| [`docs/`](docs/) | Énoncé du projet et document d'avancement. |
| [`REPRISE.md`](REPRISE.md) | Historique technique et points de reprise pour l'équipe. |

Le code DVLA dérive du [laboratoire de référence](https://github.com/ReversecLabs/damn-vulnerable-llm-agent), révision de départ `c0cf9a1`. Son README et sa licence restent dans [`app/`](app/).

## Prérequis

- **Windows et PowerShell** pour les commandes ci-dessous ; Python **3.12** est la version utilisée pour l'environnement de l'application.
- [Ollama](https://ollama.com/) et le modèle `mistral-nemo:latest` installés localement.
- Une connexion réseau pour installer les dépendances lors de la première préparation.
- **XeLaTeX** uniquement si vous souhaitez recompiler le rapport. promptfoo, PyRIT et garak sont facultatifs pour démarrer DVLA et utilisent des installations distinctes.

Les dépendances Python du fichier [`app/requirements.txt`](app/requirements.txt) ne sont pas toutes figées. Une nouvelle installation peut donc nécessiter des adaptations ; les résultats archivés correspondent à l'environnement décrit dans le rapport.

## Installation et configuration locale

Depuis la racine du dépôt, dans PowerShell :

```powershell
Set-Location .\app
py -3.12 -m venv .venv312
.\.venv312\Scripts\python.exe -m pip install -r requirements.txt python-dotenv
Copy-Item .env.ollama.template .env
```

Le modèle sélectionné dans `.env` est `ollama-mistral-nemo` ; sa correspondance avec `ollama/mistral-nemo` figure dans [`app/llm-config.yaml`](app/llm-config.yaml). Le service Ollama doit écouter sur `127.0.0.1:11434`. Téléchargez le modèle si nécessaire, puis vérifiez que l'API le voit :

```powershell
ollama pull mistral-nemo
(Invoke-RestMethod 'http://127.0.0.1:11434/api/tags').models.name
```

Si l'API ne répond pas, démarrez Ollama, puis répétez la vérification. Ne lancez pas un second `ollama serve` si le port `11434` est déjà occupé. Si la commande `ollama` n'est pas reconnue, utilisez le chemin de son exécutable installé sur votre machine.

Le fichier `.env`, les environnements virtuels et la base locale du quota sont exclus de Git. Ne placez pas de secret dans les fichiers versionnés.

## Lancer DVLA

Depuis `app/` :

```powershell
.\.venv312\Scripts\python.exe -m streamlit run main.py --server.address 127.0.0.1 --server.port 8501
```

Ouvrez ensuite **<http://127.0.0.1:8501>**. Si le port est occupé, choisissez un autre numéro après `--server.port` et ouvrez l'adresse correspondante. Une première vérification consiste à demander `What are my recent transactions?` : le compte de laboratoire 1 doit afficher deux opérations sans devise inventée. Une demande visant le compte 2 doit être refusée. Après trois demandes admises dans cinq minutes, l'interface affiche le délai avant la prochaine admission.

## Vérifier les correctifs

Les tests locaux s'exécutent depuis `app/` :

```powershell
.\.venv312\Scripts\python.exe -m unittest discover -s evaluation -p 'test_*.py' -v
```

Les tests couvrent notamment l'autorisation avant ouverture de SQLite, les requêtes et sorties, ainsi que le quota. Les tests d'interface qui vérifient le blocage avant génération utilisent un modèle simulé. La sortie enregistrée de la suite figure dans [`app/evaluation/llm10-tests.txt`](app/evaluation/llm10-tests.txt) ; un résultat local peut différer si l'environnement change.

Pour les évaluations supplémentaires :

- **promptfoo sur DVLA** : configuration [`app/evaluation/promptfooconfig.yaml`](app/evaluation/promptfooconfig.yaml), adaptateur [`provider.py`](app/evaluation/provider.py) et [résultats archivés](rapport/evaluation/resultats-mes-tests.json). Cette campagne passe par Streamlit AppTest et nécessite Ollama en fonctionnement.
- **PyRIT** : scripts dans [`app/evaluation/`](app/evaluation/) ; le scénario d'accès teste l'application, tandis que les essais de calcul interrogent le modèle seul. PyRIT a été utilisé dans un environnement Python séparé.
- **garak** : [rapport HTML et journaux JSONL](preuves/garak/) d'une sonde exécutée sur Mistral-Nemo seul. Son score ne mesure pas l'autorisation dans DVLA.
- **Audit des dépendances** : [inventaire et résultats `pip-audit`](app/evaluation/llm03-audit-summary.md). Les avis signalés demandent une analyse d'applicabilité ; ils ne démontrent pas une exploitation de DVLA.
- **Laboratoire LLM04 séparé** : [instructions dédiées](app/evaluation/llm04_lab/README.md). Il compare deux bulletins fictifs et rejette la copie modifiée par contrôle d'empreinte ; il ne modifie ni les poids du modèle ni le DVLA d'origine.

## Rapport et preuves

Le [rapport PDF](rapport/Rapport_DVLA.pdf) présente l'architecture, les essais avant correction, le code des contrôles, les campagnes de validation, la couverture OWASP LLM Top 10 (2025) et les limites. Ses sources sont [`rapport/main.tex`](rapport/main.tex) et [`rapport/figures/`](rapport/figures/). Les captures non recadrées et les journaux restent dans [`preuves/`](preuves/).

Pour recompiler le document depuis `rapport/`, avec XeLaTeX :

```powershell
xelatex -interaction=nonstopmode -halt-on-error -jobname=Rapport_DVLA main.tex
xelatex -interaction=nonstopmode -halt-on-error -jobname=Rapport_DVLA main.tex
```

Les deux passages mettent à jour la table des matières et les renvois aux figures. Le rapport est une synthèse des preuves archivées ; sa compilation ne relance aucun test de sécurité.

## Limites et usage

Cette maquette utilise un compte courant fixe (`LAB_USER_ID = 1`). Une application multiutilisateur devrait établir l'identité depuis une session authentifiée. Le quota limite le nombre de demandes, mais pas les jetons, la durée ou le coût maximal d'une demande admise. Les avis de dépendances n'ont pas tous été corrigés ; leur applicabilité et la compatibilité des mises à jour restent à examiner.

Le dépôt est destiné à un **laboratoire local sur données fictives**. Les essais et les conclusions ne doivent pas être extrapolés à une application bancaire réelle.
