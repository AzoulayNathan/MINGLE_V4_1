# MINGLE V3 — Premium / Motion / App / SEO
Version locale de démonstration. Pas de transactions ni de mails réels. Pas de déploiement public.

## Démarrer
Windows : `START_MINGLE.bat`. Linux/macOS : `sh start.sh`. Les scripts installent Python requirements et utilisent `data/showcase.sqlite`, séparée de la base vide. Accueil http://127.0.0.1:8080/ ; scénarios directs `/demo` ; app `/app` ; Studio `/studio`. Réinitialisation Windows `RESET_DEMO.bat` après arrêt du serveur : sauvegarde/renomme seulement la base fictive. Pour Linux arrêter le serveur et renommer `data/showcase.sqlite`, puis relancer.

Les comptes de démonstration sont fictifs : demo@mingle.local / studio@mingle.local ; mot de passe MingleDemo2027! (local uniquement). Les boutons de `/demo` ouvrent directement les espaces, en utilisant le compte adapté. Le billet de scan préchargé est valable autour du démarrage initial ; après validation ou expiration, réinitialiser la base pour rejouer. Le serveur refuse explicitement le mode production et les interfaces réseau non locales.

## Nouveautés
- Splash skippable une fois par onglet, logo animé, shapes, accent solaire ; bouton Let's mingle, feedback hover/click, sons facultatifs, respect reduced motion.
- Navbar et hero revus, typographie et centrages, newsletter, textes naturels, catalogue de 24 sorties, 4 guides.
- Application web installable `/app` (PWA), accueil distinct, raccourcis, navigation basse, manifest/icônes/offline simple. Pas d'app native iOS/Android. Pour mobile physique en dehors de la machine, une préproduction HTTPS sécurisée est nécessaire ; serveur local non exposé.
- Seed de 13 membres fictifs + admin, commandes/QR/préférences/présences/annulations, dépenses, campagnes, équipe, contacts et partenaires ; données calculées. Studio : historique de ventes, recherche dans tableaux, finance et check-in. Les registres avancés ne sont pas des intégrations actives.
- `production/seo/build.py` : export de pages HTML statiques pour événements confirmés, guard noindex et exclusion des démos, JSON-LD, sitemap et robots. À intégrer à production Next.js. Ne pas publier cet export de test.
- `tools/import_photo.py` : remplacement des photos par des originaux validés. Photos IA basse résolution de V2 restent présentes en local, téléchargement bloqué ; voir sources et procédure dans docs/ASSETS_PHOTO_V3.md. Polices officielles à intégrer.
- `docs/CDC_RECHECK_V3.md` : recheck des 22 sections + R01–R18. `PROMPT_CURSOR_V3.md` : feuille de route et consignes de finalisation. `docs/SEO_GEO_V3.md` : recherche sources officielles.

## Vérifications
`python -m unittest discover -s tests -v` ; `node --check public/app.js` ; `node --check public/motion.js` ; `node --check public/v3.js` ; `node --check public/sw.js`. `tools/snapshot_v3.py` construit un aperçu visuel hors ligne à partir des vrais templates et d'une base temporaire, navigation par liste d'écrans, sans interactions métier. L'aperçu ne contient que des données fictives et des QR non utilisables dans la base de travail. Lire docs/TEST_REPORT_V3.txt et docs/VISUAL_REPORT_V3.txt.

## Non livré / blocages
Les photos HD authentiques, les polices propriétaires et Figma ne sont pas fournis. Le navigateur bloque la navigation locale dans l'environnement de création ; les rendus hors ligne sont vérifiés, mais pas les parcours navigateur en direct. PostgreSQL/Supabase/Stripe/Resend/hosting et sécurité production non raccordés. Aucun paiement, e-mail réel ou application native n'est activé. Voir la matrice CDC pour les fonctions partielles ou non implémentées. La V3 n'est pas certifiée production.
