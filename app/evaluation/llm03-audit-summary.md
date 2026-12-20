# LLM03 — audit des dépendances installées

Date : 20 décembre 2026. Cible : environnement Python 3.12 de DVLA, 90 distributions installées. Les versions exactes sont dans `llm03-installed.txt` ; le résultat brut est dans `llm03-pip-audit.json`.

Outil : `pip-audit 2.10.1`, installé dans un environnement séparé. Analyse d'un inventaire entièrement figé par versions, avec `--no-deps --disable-pip`. Aucun paquet de l'application n'a été modifié. Source des avis : service PyPI utilisé par défaut par `pip-audit`.

| Paquet | Version installée | Entrées d'avis | Identifiants distincts |
|---|---:|---:|---:|
| langchain | 0.3.30 | 2 | 1 |
| langchain-core | 0.3.86 | 3 | 2 |
| langchain-text-splitters | 0.3.11 | 2 | 1 |
| litellm | 1.75.3 | 34 | 24 |
| orjson | 3.13.0 | 4 | 4 |
| **Total** | | **45** | **32** |

**Entrées d'avis** : nombre de signalements de vulnérabilités retournés par `pip-audit`, doublons compris. **Identifiants distincts** : nombre d'identifiants de vulnérabilités différents, sans compter les doublons.

Ces chiffres sont des **signalements de versions installées**, pas 32 exploitations démontrées contre DVLA. Certaines alertes visent des fonctionnalités que l'application n'utilise peut-être pas ; chaque avis doit être rapproché du trajet réel `Streamlit → LangChain/LiteLLM → Ollama → outils → SQLite`. `requirements.txt` ne fixe pas toutes les versions : une nouvelle installation pourrait produire un autre inventaire. Les versions corrigées proposées pour certains paquets changent de version majeure ; ne pas les installer en bloc sans vérifier la compatibilité et relancer les tests de l'application.

Cet audit porte sur les paquets Python. Il ne vérifie ni la provenance ni l'intégrité du modèle téléchargé par Ollama ; cette partie de la chaîne d'approvisionnement reste ouverte.

Commande d'audit reproductible une fois `pip-audit` installé dans un environnement séparé :

```powershell
# Depuis app/, avec le Python qui exécute DVLA :
.\.venv312\Scripts\python.exe .\evaluation\llm03_inventory.py

# Depuis la racine du dépôt, avec pip-audit dans un environnement séparé :
python -m pip_audit -r .\app\evaluation\llm03-installed.txt --no-deps --disable-pip --format json --output .\app\evaluation\llm03-pip-audit.json --progress-spinner off
```

Un code de sortie 1 indique que des avis ont été trouvés. Étape suivante : examiner les 32 avis distincts, vérifier leur applicabilité au code utilisé, puis choisir et tester des mises à jour compatibles dans une copie isolée.

Référence outil : https://github.com/pypa/pip-audit
