# État réel V2 — 10 décembre 2026

Cette archive est une **V2 locale de démonstration renforcée**, pas une version production-ready. Le cahier des charges et la DA d'origine sont inclus. Les anciens rapports V1 sont conservés à titre d'historique, ce document fait foi pour V2.

| Chantier | Réalisé V2 locale | Reste avant production |
|---|---|---|
| DA | Palette, logo, hero/sticker, sections, transitions | Recoleta et DM Sans licenciées, Figma et recette visuelle |
| Assets | 12 illustrations originales générées en planche, découpées sans texte ni UI (environ 508×252 px), 3 réutilisations | Photos HD dédiées à chaque événement, validation des droits, hero haute définition |
| Site public | Accueil, pages éditoriales et FAQ, univers, CTA et micro-interactions | Visuels haute définition, SEO/SSR et données réelles |
| Catalogue | 24 exemples fictifs, recherche, univers, catégories et prix min/max, filtre des dates passées | Tarifs par quota, galerie, vrai calendrier, classement et pagination |
| Fiches | Programme illustratif par activité, jauge, prix et réservation | Programme réel, lieu exact, accessibilité, conditions et médias éditables |
| Questionnaire | Six étapes, transitions et contrôle serveur d'âge lorsqu'il est renseigné | Reprise sécurisée serveur, vérification mail, données et consentements versionnés |
| Membre | Billets, historique, favoris, recommandations filtrées et prochain billet chronologique | Profil complet, photo, reçus, RGPD complet et notifications réelles |
| Studio | Interface dédiée, groupes de navigation, indicateurs, graphique ventes par expérience, exports contrôlés, audit | Event Builder en étapes, permissions staff, CRM avancé, vrais modules partenaires/équipe/marketing |
| Finance | Simulateur et marge estimée par expérience | TVA, frais, comptabilité, prévisionnel enregistré, remboursements partiels |
| Paiement | Simulation locale, capacité atomique, clé d'idempotence obligatoire, contrôle du payload | Stripe et webhooks, hold et expiration, traitement tardif, rapprochement |
| Données | SQLite local ; première migration PostgreSQL/Supabase incluse mais non exécutée | Backend branché, RPC, RLS testée et migrations complètes |
| Authentification | Sessions locales et validation profil | Supabase Auth, vérification, reset, MFA admin, contrôle d'accès fin |
| Billetterie | QR unique, scan événement obligatoire + créneau, anti-doublon, présence conservée après remboursement | Scanner multi-navigateurs, staff affecté, remboursement partiel, documents PDF |
| Marketing | Newsletter/contact et registres locaux | Resend, vrai moteur de campagnes, consentement et désinscription |
| Connect | Informatif + schéma de connexions et blocages (non activé) | Opt-in, People I Met, demandes mutuelles, modération et messagerie |
| Qualité | 9 scénarios API réussis, contrôle syntaxe Python/JS | Recette UI bloquée par politique Chromium, caméra, audio réel, sécurité, charge |

Hypothèses locales : accès adulte (18+ si âge renseigné), scan de 2 heures avant à 12 heures après le début, Paris, euros, exemples février/mars 2027, profils privés par défaut. À faire valider. Aucun paiement, e-mail ou service cloud réel exécuté. Ne jamais déployer le serveur local sur Internet.
