# Script oral — EcoMind Enterprise (MindShift 3.0)

**Durée totale : 6 min 40 s** (slides 5 min 35 s + vidéo 1 min 05 s), sous la limite de 7 minutes.
Présentation : [`index.html`](index.html) (← → pour naviguer, **N** pour afficher les notes, **F** pour le plein écran) · PDF : [`EcoMind_presentation.pdf`](EcoMind_presentation.pdf) · Vidéo : [`../demo/EcoMind_demo_FR.mp4`](../demo/EcoMind_demo_FR.mp4).

Répartition proposée : **Yasmine** slides 1 à 5, **Younes** slides 6 à 10. À adapter librement.

> Règle d'honnêteté : les économies d'EcoMind sont des **estimations** calculées avec le jeu de données (mode simulation), **pas des mesures**. Le dire une fois clairement (slide 9).

---

### 1. EcoMind Enterprise — 0:20 · Yasmine
Bonjour, nous sommes Yasmine Affes et Younes Hammami. Voici **EcoMind Enterprise** : la bonne IA, seulement quand il le faut. Notre idée est simple : éviter le calcul inutile, et prouver chaque choix avec des données.

### 2. Impact environnemental de l'IA — 0:35 · Yasmine
L'IA a un coût physique. Selon l'Agence internationale de l'énergie, les data centers ont consommé environ **415 térawattheures** en 2024, environ 1,5 % de l'électricité mondiale. Ce chiffre pourrait **plus que doubler** d'ici 2030. Et il y a l'eau : une étude de l'Université de Californie estime que l'IA pourrait prélever **4,2 à 6,6 milliards de mètres cubes** d'eau en 2027.

### 3. Problématique — 0:35 · Yasmine
Dans une entreprise, presque tout part vers le modèle le plus lourd. Pour un simple e-mail, le modèle par défaut est estimé à **21 wattheures** ; un modèle adapté, à **1,8**. C'est environ **12 fois moins**. Certaines demandes, comme un calcul, n'ont besoin d'aucune IA. Et l'intuition se trompe : un modèle plus petit peut consommer **plus**.

### 4. Notre solution — 0:40 · Yasmine
EcoMind a deux rôles. Le **Manager** fixe les règles : modèles autorisés, qualité minimale, délai, et priorité entre énergie, carbone et eau. L'**employé** pose simplement sa question. EcoMind décide : **pas besoin d'IA**, ou **le modèle adapté le plus sobre**, ou **aucun modèle autorisé**, sans repli caché. Chaque décision a son éco-reçu.

### 5. Comparaison des modèles — 0:35 · Yasmine
Notre outil **GreenProof** compare deux modèles pour une tâche précise. Passer de GPT-5 high à GPT-5 low réduit l'énergie, le carbone et l'eau d'environ **70 %**. Pour les tâches agentiques, la qualité reste dans la limite : **validé**. Pour le code, elle baisse trop : **refusé**. « Plus vert » dépend de la tâche.

### 6. Nos innovations — 0:40 · Younes
Nous détectons deux pièges cachés. **WaterTrap** : un changement peut baisser le carbone de 13,6 % mais **augmenter l'eau de 11,9 %**. **ReboundGuard** : une requête plus sobre n'est pas forcément une économie. Si l'usage dépasse **3,34 fois** le niveau actuel, le gain disparaît ; à 4 fois, l'impact total **augmente de près de 20 %**.

### 7. Dataset & architecture — 0:30 · Younes
Nous utilisons uniquement le jeu de données des organisateurs : près de **60 000 lignes**, nettoyées en profils comparables, pour **82 configurations**. Une donnée manquante reste inconnue, jamais zéro. Et on compare toujours à la même date et pour la même longueur de réponse. Le tout en Python et Streamlit, avec 29 tests automatisés.

### 8. Concurrence & business model — 0:40 · Younes
Les routeurs d'IA optimisent le coût et la vitesse. Les outils carbone mesurent, mais ne décident pas. **EcoMind décide**, avec l'énergie, le carbone, l'eau et la qualité. Nos clients cibles : les grandes entreprises et les ETI, côté DSI et RSE. Notre proposition de prix, encore à valider : un pilote gratuit, puis **3 euros par utilisateur et par mois**.

### 9. Résultats & démo — 0:35 · Younes
Sur **20 demandes de test**, EcoMind réduit l'énergie estimée de **92,5 %** par rapport à la référence, en faisant 18 appels d'IA au lieu de 20. Le prix : une baisse moyenne de qualité de 13,6 points sur les benchmarks, un compromis que le manager règle. Important : ce sont des **estimations en simulation**, pas des mesures. Voyons EcoMind en action.

### ▶ Vidéo démo — 1:05
*Lancer `demo/EcoMind_demo_FR.mp4` (64 s, narration en français).*

### 10. Conclusion — 0:25 · Younes
EcoMind, c'est **moins d'IA inutile** et **des choix prouvés**. Notre prochaine étape : passer des estimations aux **mesures réelles** et lancer un pilote en entreprise. La bonne IA, seulement quand il le faut. Merci !

---

## Questions probables du jury (réponses courtes)
- **Vos économies sont-elles mesurées ?** Non : ce sont des estimations du jeu de données des organisateurs, en mode simulation. Les mesures réelles sont notre prochaine étape.
- **L'employé reçoit-il une réponse d'IA ?** EcoMind choisit d'abord : pas d'IA, le modèle adapté, ou aucun modèle autorisé. Avec une clé API, la demande est ensuite envoyée au modèle choisi ; sans clé, EcoMind affiche uniquement sa recommandation.
- **Pourquoi Gemini dans la vidéo ?** Les modèles Gemini 2.5 du jeu de données ne sont plus accessibles aux nouvelles clés ; un modèle Gemini actuel répond, et l'empreinte affichée est une estimation « proxy », signalée comme telle.
- **Quelles limites ?** Le classifieur reconnaît la bonne route pour 14 demandes de test sur 20, et la qualité est mesurée par des benchmarks, pas par réponse.

## Sources externes (slide 2)
- AIE (International Energy Agency), *Energy and AI*, 2025 — https://www.iea.org/reports/energy-and-ai (415 TWh en 2024 ≈ 1,5 % ; ≈ 945 TWh en 2030, scénario de référence).
- P. Li, J. Yang, M. A. Islam, S. Ren, « Making AI Less “Thirsty”: Uncovering and Addressing the Secret Water Footprint of AI Models », *Communications of the ACM*, 2025 — https://arxiv.org/abs/2304.03271 (4,2 à 6,6 milliards de m³ prélevés en 2027, projection).

Tous les autres chiffres viennent du jeu de données des organisateurs (relevé du 18/11/2026) et de [`eval/results_independent_prompts.md`](../eval/results_independent_prompts.md).
