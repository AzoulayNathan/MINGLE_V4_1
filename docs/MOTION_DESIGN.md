# MINGLE V2 — Motion & sound

- Hero : entrée séquentielle des textes, entrée du bloc photo, sticker de campagne avec ressort visuel via courbe d'accélération (CSS keyframes).
- Sections : révélations légères au passage dans la zone visible avec IntersectionObserver ; pas de dépendance à une librairie.
- Cartes : zoom de photo, élévation, flèche animée ; catégories : rotation/échelle légère du pictogramme ; menu : soulignement animé.
- Actions : compression des boutons au clic, animation courte des favoris, progression questionnaire, apparition des dialogues.
- Audio : Web Audio API, notes sinusoïdales originales, enveloppe courte à faible gain, activation volontaire via bouton ♪, mémorisation locale. Son de sélection, de progression et de réussite réservation/scan. Aucun son automatique, aucun son au survol, aucune piste externe.
- Accessibilité : `prefers-reduced-motion` désactive les mouvements, les états restent lisibles. Un son n'est jamais la seule confirmation.
- Recette à effectuer en navigateur réel : survol clavier/souris, mobile tactile, réduction des animations, activation/coupure son, Safari et Android ; confirmer les permissions caméra. Les tests de syntaxe ne prouvent pas le rendu ou l'audibilité.
