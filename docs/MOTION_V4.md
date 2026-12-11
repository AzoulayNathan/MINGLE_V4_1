# MINGLE Motion — Signature V4
## Système actif
`public/signature.js` + `public/signature.css` ; une seule couche active, JS et CSS historiques non chargés. Les 9 SVG standalone sont dans `public/assets/motion/`; les mêmes tracés sont intégrés dans `public/app.js` pour l'animation au survol/clic. Logo officiel fourni, m extrait du premier caractère du logo original et recoloré bordeaux. Le monogramme définitif vectoriel reste à valider avec MINGLE.

| Signature | Déclencheur réel / statut | Animation |
|---|---|---|
| The Meeting | première ouverture dans l'onglet, rejouable /demo | formes opposées, pop logo, éclat, grand slogan, fondu |
| Brand landing | fermeture du splash, première arrivée si splash absent | logo descend et rebondit une seule fois |
| The Mingle | CTA inscription | m incliné au hover, anneau et flèche, pression et transition courte |
| Mingle Explore | catégorie survol/clic | verres, disco, cœurs, cloche, sneaker, pinceau, dé, avion, plante ; transition de 420 ms, navigation non retardée |
| Find my plan | recherche | balayage lumineux, flèche, pression et son facultatif |
| First Mingle | inscription locale confirmée | carte de bienvenue et m |
| Mingle Pass | commande locale confirmée | carte billet animée ; modal QR se déplie à l'ouverture |
| Good to see you | scan API réussi | check vert + signal discret |
| Mingle Heart | favori | compression/rebond, son seulement si favori ajouté |
| Mingle Match / Together | /demo uniquement | concepts visuels, pas de matching ni de découverte de profils active |

Le son est original, synthétisé par Web Audio API. Pas de lecture sonore automatique forcée ni son au hover. The Meeting joue un pop court suivi de trois notes si le son est activé et le contexte audio autorisé. L'activation explicite via ♪ ouvre le contexte audio. L'ouverture est skippable, 1250 ms avant fondu (320 ms). L'animation de nav se termine après le fondu. Respect de reduced-motion, annulation des animations concurrentes de bouton, pas de défilement programmatique hors changement de route/ancres. Le fil de Comment ça marche se dessine à l'entrée, chaque observer est déconnecté au remontage du DOM. Ne pas réintroduire le reveal générique.

## Visuels
`hero.webp` 1672×941 et `hero-mobile.webp` 840 px : illustration générée pour la démo, sans UI incrustée, aucun événement réel représenté. Les autres assets historiques sont illustratifs et à remplacer par des photos de bonne définition, dont les droits sont vérifiés. Voir ASSETS_PHOTO_V3.md pour les sources et l'outil d'import. Aucun fichier de police propriétaire n'est fourni. Le système utilise DM Sans/Recoleta si installées localement, sinon system-ui/Georgia. Intégrer légalement les fichiers de marque lors du raccordement.
