# MINGLE — SEO, recherche générative et acquisition organique
Recherche documentaire effectuée le 10 décembre 2026. Aucune donnée de volume ou classement n'a été mesurée : les requêtes ci-dessous sont des hypothèses d'intention, à mesurer après raccordement des outils.

## Décisions étayées
- Google : le référencement classique et la qualité des contenus restent le socle des fonctionnalités IA. Aucun balisage spécifique IA n'est requis. Faire des pages réellement utiles, distinctes, accessibles au crawl, sans production massive artificielle ni fausses mentions. Source : https://developers.google.com/search/docs/fundamentals/ai-optimization-guide ; actualité du 1er décembre 2026 environ : https://developers.google.com/search/blog/2026/12/the-ai-search-conversation (consulter la date exacte sur la page).
- Événements : page unique par sortie réelle et confirmée ; données visibles cohérentes avec JSON-LD Event, dates avec fuseau, statut, lieu et adresse, prix et disponibilité, images adaptées, organisateur, lien de réservation. Ne pas baliser des annonces fictives ou des catégories comme des événements. Source : https://developers.google.com/search/docs/appearance/structured-data/event
- Mobile : contenu, liens et métadonnées équivalents, design responsive. Source : https://developers.google.com/search/docs/crawling-indexing/mobile/mobile-sites-mobile-first-indexing
- Sitemap : URLs canoniques indexables uniquement. Source : https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap
- Core Web Vitals : cibles p75 LCP ≤2,5 s, INP ≤200 ms, CLS ≤0,1. Ces cibles ne sont pas des scores mesurés. Source : https://developers.google.com/search/docs/appearance/core-web-vitals
- ChatGPT Search : OAI-SearchBot dédié aux résultats de recherche ; politique GPTBot distincte, à arbitrer par MINGLE. Ne pas rendre les espaces membres et Studio accessibles aux robots ; autorisations serveur indispensables. Source : https://developers.openai.com/api/docs/bots
- Bing : indexation et contenu clair utiles aussi à la citation dans les réponses IA, IndexNow pour mises à jour et suppressions ; rapport AI Performance disponible dans Bing Webmaster Tools. Sources : https://www.bing.com/webmasters/help/webmaster-guidelines-30fba23a ; https://www.bing.com/webmasters/help/ai-performance-9f8e7d6c ; https://www.bing.com/webmasters/help/indexnow-0z209wby
- Une citation IA, un rich result ou un classement ne sont jamais garantis. Pas de faux backlinks, avis, chiffres, partenaires, pages de villes sans activité ni promesses de résultat. Pas d'obligation de llms.txt.

## Architecture de contenu cible
| Intention | URL cible proposée | Contenu / CTA |
|---|---|---|
| Sortir à Paris | /paris/ | Catalogue réel, recherche date, quartier, budget |
| Que faire à Paris ce week-end | /paris/ce-week-end/ | Événements réellement disponibles, actualisation automatique |
| Rencontrer des gens à Paris | /guides/rencontrer-nouvelles-personnes-paris | Conseils pratiques et formats de groupe |
| Sortir seul à Paris | /guides/sortir-seul-paris | Conseils et informations d'accueil |
| Afterwork Paris | /paris/afterworks/ | Liste confirmée et prix |
| Apéro rencontres Paris | /paris/aperos/ | Formats, accueil, prochaines dates |
| Speed dating Paris | /paris/speed-dating/ | Règles, consentement, âges validés |
| Atelier cuisine Paris | /paris/ateliers-cuisine/ | Inclusions et niveau |
| Brunch entre inconnus Paris | /paris/brunchs/ | Format, lieu et horaires |
| Activités sportives en groupe Paris | /paris/sport/ | Niveau, équipement, accessibilité |
| Sorties culturelles Paris | /paris/culture/ | Guide, lieux et dates |
| Comment fonctionne MINGLE | /concept | Concept clair, FAQ, charte |

Priorité P0 : accueil + catalogue + fiches individuelles + concept + FAQ. Les pages locales supplémentaires ne doivent être indexées que si elles ont un inventaire réel et une valeur propre. Les quatre guides de la V3 sont des exemples éditoriaux à relire et enrichir par l'équipe. Ils restent noindex dans la démo.

## Ce qui a été implémenté dans cette livraison
- Navigation et vocabulaire public plus naturel ; titres client-side par page, 4 guides accessibles /guides, partage natif si disponible.
- PWA responsive, manifest, icônes et écran hors connexion sans cache de données personnelles.
- `production/seo/build.py` : export HTML lisible sans JS, canonical, Open Graph, JSON-LD Event, sitemap et robots. Il refuse les données non validées et exclut par défaut la démo ; sortie noindex sauf publication explicite. Ce code est un socle de migration à connecter aux événements réels, PAS une mise en ligne.
- `production/seo/event.example.json` : exemple fictif non publiable. `tests/test_seo.py` vérifie exclusion et rendu noindex.

## À effectuer avant ouverture
1. Domaine réel et SSR Next.js : /sorties/[slug] HTML serveur, mêmes données que le checkout ; redirections 301 des anciennes URLs, 404/410 pour suppressions, statuts report/annulation cohérents.
2. Métadonnées uniques, URL canonique absolue, Open Graph, images 1:1 / 4:3 / 16:9 si possible, alt descriptifs, sitemap dynamique des pages publiques ; valider données structurées via Rich Results Test.
3. Choisir robots de production avec consentement de la marque ; conserver staging/démo protégés et noindex. Bloquer les données privées par auth et pas uniquement robots. Ne pas publier les faux comptes ou événements.
4. Raccorder Search Console et Bing Webmaster Tools, soumettre sitemap, configurer IndexNow côté serveur lors de changements réels ; mesurer impressions, clics, indexation, conversions et citations IA si rapports disponibles. Pas de pixels analytics avant consentement applicable.
5. Tester mobile, accessibilité, Lighthouse et données terrain ; optimiser images et fonts avec LCP/INP/CLS. Les animations doivent être non bloquantes, une fois par session, skippables et désactivées en reduced motion.
6. Contenu éditorial : auteurs identifiés, date de mise à jour, informations d'organisation vérifiées, photographies réelles et droits, liens vers les sorties, FAQ utile, pas d'avis fictifs. Créer une politique de mise à jour et d'annulation.
