# Captures du projet DVLA

Ce dossier réunit les images utilisées pendant la rédaction et la vérification du projet.

| Dossier | Contenu | Usage |
|---|---|---|
| `figures-rapport/` | `fig1.png` à `fig19.png` (19 images) | Captures intégrées au PDF, avec le même numéro de figure. |
| `captures-originales/` | 15 images | Copies des captures non recadrées déjà archivées dans `preuves/captures-originales/`. Certaines apportent du contexte sans être reproduites dans le PDF. |
| `llm04/` | 2 images | Originaux des figures 18 et 19 : bulletin fictif à 18 h et exécution Ollama montrant 18 h, 21 h et le refus d'intégrité. |

Le rapport compilé est [`rapport/Rapport_DVLA.pdf`](../../rapport/Rapport_DVLA.pdf). Les légendes des figures 1 à 19 se trouvent dans [`rapport/main.tex`](../../rapport/main.tex). Les réponses complètes du laboratoire LLM04 sont dans [`app/evaluation/llm04_lab/result.json`](../../app/evaluation/llm04_lab/result.json).

Les captures LLM04 concernent un laboratoire autonome placé à côté de DVLA. Elles ne démontrent pas une vulnérabilité d'empoisonnement du DVLA d'origine.
