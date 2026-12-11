# Relecture du cahier des charges V2.0 — matrice de couverture MINGLE V4
Référence : docs/CAHIER_DES_CHARGES.docx (22 pages, 424 paragraphes, 31 tableaux) + DA_VALIDEE.png. P0 = lancement, P1/P2 = extensions selon arbitrage. « Local » = démonstration vérifiable sans service réel. Aucun P0 n'est certifié en production.

| Section CDC | Couverture V4 | Ce qu'il reste à faire |
|---|---|---|
| 1 Positionnement | DA, promesse et vocabulaire plus naturel | validation des textes et contenus réels |
| 2 Identité | logo, palette, The Meeting, CTA m, 9 SVG thématiques, hero autonome illustratif 1672×941, son facultatif | vrais photos HD, licences, fonts Recoleta/DM Sans, affiche/variantes et Figma |
| 3 Architecture/navigation | web, navbar B, catalogue, Mon MINGLE, /app PWA, Studio | rôles granulaires et API de production |
| 4 Parcours | inscription, réservation, billet, scan local | email vérifié, reprise durable, paiement réel et post-event complet |
| 5 Questionnaire | 6 étapes, centres d'intérêt, intentions et budget, privacy par défaut | genre/date naissance selon arbitrage, sociabilité complète, versions, photo, reprise sécurisée multi-appareil, réponses par participant |
| 6 Site public | accueil, trois pages éditoriales enrichies concept/communauté/solidaire, FAQ, contact, pages légales provisoires, guides | CMS, contenus et juridiques validés, SEO SSR |
| 7 Catalogue | 24 sorties, neuf catégories, six univers, filtres dont arrondissement, fiches, brouillon/publication/duplication locale | galeries, lieu complet, durée, accessibilité, tarifs multiples, programmation, vrai inventaire, liste d'attente notifiée |
| 8 Billetterie | commande simulée, promotion simple, QR par place, historique, remboursement total, anti-doublon | Stripe webhooks, holds, quotas tarifaires, Early Bird, remboursement partiel, contestations, transfert, facture, e-mails |
| 9 Mon MINGLE | accueil app et membre, billets, historique, favoris, recommandations, invitations, export local | profil photo, préférences exhaustives, notifications réelles, PDF, avis et suppression |
| 10 Connect | vision et SQL de fondation, non activé | demandes, matching réciproque, People I Met consentis, blocages, signalements, messages ; P1/P2 |
| 11 Studio | dashboard, séries ventes, filtres combinés ville/mois de sortie/catégorie/sortie/statut, recherche et tri tableaux, CRUD local avec date Paris, CRM et exports, registres | Event Builder complet, périodes comptables des transactions, CRM détaillé, rôles, CMS opérationnel |
| 12 Participants/équipe/lieux | exemples réels de simulation, scan, recherche, export | affectation staff, scopes, caméra iOS/Android, corrections tracées et flux multi-bénéficiaires |
| 13 Promotions/invitations | code BIENVENUE10, partage simple | quotas par événement/membre, invitations gratuites distinctes, récompenses futures |
| 14 Analytics/finance/solidaire | ventes et marges calculées, simulateur, dépenses et exemples | TVA/frais, coûts réels/prévus, funnels consentis, dons/justificatifs, XLSX |
| 15 Notifications/marketing | outbox locale, exemples campagne/contact/newsletter | Resend, séquences, segments, programmation, désinscription et stats |
| 16 Données/intégrations | SQLite local, SQL initial de migration, PWA | Next.js/PostgreSQL/Supabase/Stripe/Resend/stockage, API docs, sauvegardes, jobs |
| 17 Sécurité/RGPD | auth locale, validation âge 18+ provisoire, QR et exports protégés, noindex | MFA, RLS, rotation, protections abuse/CSRF, droits RGPD, consentements versionnés, politique de conservation et modération |
| 18 SEO/accessibilité | 4 guides, SEO export scaffold et tests, responsive, focus, reduced-motion | SEO réel, Search Console/Bing/IndexNow, audit WCAG, mesure CWV |
| 19 UX/UI | DA et 33 aperçus issus des templates, PWA mobile, splash The Meeting, animations thématiques | Figma éditable, fonts, assets HD et recette interactive multi-navigateurs |
| 20 Recette | 11 tests API + assertions de templates et 66 contrôles visuels hors ligne | R01–R18 complets avec Stripe test, e-mail, restauration, charge, E2E navigateur |
| 21 Gouvernance/propriété | source, documentation, scripts de démarrage, sauvegarde manuelle démo | dépôt et comptes appartenant à MINGLE, contrats et formation, staging/prod, maintenance |
| 22 Arbitrages | Paris, français, photo facultative, 18+ provisoire | validation client âge, achat invité, genre, transferts, politique d'annulation, TVA, définition 1 % et domaine |

## R01–R18
- R01–R03 : inscription/profil local, reprise limitée à l'onglet ; auth réelle manquante.
- R04–R06 : publication, conservation prix et dernière place testées.
- R07–R09 : paiement/QR/code promo en simulation, pas d'e-mail réel.
- R10–R11 : invitation gratuite et remboursement partiel manquants.
- R12 : validation/double scan/hors créneau testés ; caméra et compatibilité physique non certifiées.
- R13 : export serveur et journal testés ; habilitations détaillées à finaliser.
- R14 : responsable local non implémenté.
- R15 : dashboard calculé et graphique ajouté, filtres ville/mois de sortie/catégorie/sortie/statut présents ; périodes comptables et recette E2E restantes.
- R16 : remboursement total et annulation locale partiels, notifications réelles absentes.
- R17 : effacement non implémenté.
- R18 : rendu hors ligne vérifié à deux tailles ; E2E serveur navigateur non exécuté ici.

Le lancement n'est pas validé : la V3 est une démonstration enrichie et un socle de migration, pas un service public exploitable.

## Réserves V4
- Les 33 écrans ont été vérifiés à 1440/390 px hors ligne ; les tests visuels ne valident pas chaque comportement de production, le son réel ni la caméra physique.
- Filtres Paris : arrondissement calculé depuis le lieu (1er–20e ou code postal 75001–75020), champ normalisé à ajouter dans PostgreSQL ; contrôles natifs stylisés, pas de bottom sheet dédiée.
- Hero HD généré, pas photo réelle. Autres images illustratives encore basse définition. Fichiers Recoleta/DM Sans et Figma à fournir.
- Connect reste désactivé, animations Match/Together visibles uniquement en laboratoire. Aucun service réel connecté.
