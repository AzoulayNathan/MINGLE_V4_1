# Couverture fonctionnelle et recette

| Module | Local | Avant production |
|---|---|---|
| Accueil, concept, communauté, solidaire, FAQ | Pages navigables et DA appliquée | Contenus réels, droits photos, polices, recette visuelle |
| Catalogue et fiches | 16 événements fictifs, recherche, filtres prix/date/catégorie/ville/type/âge/disponibilité, favoris | SEO SSR, URL slugs stables, galerie, lieux et horaires exacts, tarifs multiples, accessibilité et conditions détaillées |
| Inscription | Questionnaire 6 étapes, compte local, reprise sessionStorage, préférences privées | Vérification mail, reset, consentements versionnés, reprise sécurisée serveur, photo, champs facultatifs sociabilité/genre, arbitrage âge |
| Réservation | Achat simulé multi-places, prix figé, promo %, capacité transactionnelle, erreur simulée, liste d'attente | Stripe Checkout réel, réservations temporaires expirables, Early Bird, tarifs/quotas multiples, statuts, factures et idempotence webhook |
| Billetterie | QR individuel, code de secours, scan anti-doublon, présence, export CSV, .ics | Scan caméra multiplateforme, affectations staff, transfert, reçu PDF, contrôle réseau et heure |
| Mon MINGLE | Profil, billets, favoris, historique, recommandations simples, invitations par lien, avis après check-in, export JSON | Photos, édition complète questionnaire, effacement/portabilité réglementaire, invitations avancées et notifications réelles |
| Studio | Dashboard KPI local, CRUD partiel événements, duplication, publication/fermeture, annulation après remboursement, CRM liste, commandes, remboursement total simulé, promo, dépenses, journal partiel | Rôles détaillés, recherche/segments, filtres période, factures, remboursement partiel, audit exports, XLSX, affectations, gestion de jauges, programme, éditeur contenu/galerie |
| Marketing et support | Consentement newsletter local, contact local, registre de campagnes | Fournisseur email, campagnes, aperçu, désinscription, délivrabilité et consentements |
| Lieux/équipe/solidaire/contenus | Registres préparatoires | CRUD structuré, permissions, documents, publication, justificatifs et bilan solidaire |
| Connect | Non activé, page communautaire informative | P1 : opt-in, connexions, blocage/signalement, People I Met, matching ; messagerie selon planning |
| Sécurité | Auth locale, rôles membre/admin, contrôle de capacité, requêtes paramétrées | Production: Supabase/RLS, MFA, CSRF/abuse/rate limiting, isolation, sécurité uploads, sauvegardes, audit, RGPD |
| Application native | Non livrée | P2 : réutiliser API versionnée |

## Statut de recette
6 groupes d'intégration API réussis (voir TEST_REPORT.txt). Tests navigateur non exécutés : Chromium refuse les URL locales par politique administrateur. Les tests de compatibilité mobile, caméra, accessibilité, paiement et emails réels restent obligatoires. L'état local n'est jamais présenté comme une validation de lancement.

## Hypothèses prises
- Paris au démarrage, dates d'exemple février/mars 2027, EUR ; événements fictifs et prix illustratifs.
- Démo réservée aux adultes dans l'UI ; politique d'âge réelle à valider.
- Compte avant réservation ; profil privé par défaut ; module social différé.
- Les registres génériques Studio sont des zones préparatoires, pas des systèmes RH/CRM/marketing complets.
- SQLite et Python pour démarrage immédiat sans configuration cloud. Choix de transition vers Next.js/TypeScript, PostgreSQL/Supabase, Stripe et Resend avant ouverture, comme le cahier des charges le recommande.
