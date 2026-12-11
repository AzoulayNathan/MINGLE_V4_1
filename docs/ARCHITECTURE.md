# Architecture cible recommandée

Démo : navigateur → API JSON même origine → SQLite (transactions) ; sessions et secrets locaux, aucune passerelle externe. Serveur réservé à localhost.

Production cible : Next.js App Router TypeScript, PostgreSQL Supabase (migrations SQL et RLS), Supabase Auth (verification, reset, MFA admin), Stripe Checkout et webhooks signés/idempotents, Resend avec domaine vérifié, stockage objet privé pour profils et médias avec politiques distinctes, jobs durables/outbox, supervision et sauvegarde testée. Aucun secret serveur dans JS client. Choisir région de données, sous-traitants et clauses avec MINGLE. Faire appartenir tous les comptes au client.

## Modèle à porter
- users, profiles, questionnaires/questions/versions/responses, consents, interests/user_interests.
- cities, venues, partners, events, event_media, ticket_types, ticket_holds (expire_at), event_questions, staff_assignments.
- orders/order_items (montants entiers en centimes et devise), payments, payment_events (unique provider_event_id), refunds, participants, tickets (token hashé), attendance (contrainte unique ticket_id), waitlist, favorites, promos/redemptions.
- notifications/outbox, audit_log, campaign/segments, expenses, donations, reports/blocks, connections/conversations/messages (phase 2 et contrôles privés).

Contraintes essentielles : verrou transactionnel de la jauge et quota par tarif ; une confirmation de commande uniquement par événement paiement vérifié ; traitement des paiements tardifs après expiration (conciliation ou remboursement) ; aucune double émission ; check-in idempotent et limité au staff autorisé ; aucun changement rétroactif des prix ; séparer présence et achat. Journaliser les opérations sensibles.

API locale de référence : GET `/api/events`, `/api/me`, `/api/member`, `/api/qr/:token`, `/api/studio`, `/api/health`; POST `/api/signup`, `/api/login`, `/api/logout`, `/api/profile`, `/api/favorite`, `/api/order`, `/api/waitlist`, `/api/review`, `/api/newsletter`, `/api/contact`, `/api/studio/event`, `/api/studio/scan`, `/api/studio/refund`, `/api/studio/promo`, `/api/studio/expense`, `/api/studio/record`. Revoir la validation et la versionner en production (`/api/v1`).

## Secrets et environnements
`.env.example` est un inventaire de clés, pas un adaptateur actif. Le serveur lit uniquement les variables d'environnement de démo MINGLE_MODE/HOST/PORT/DB. Cursor doit construire les adaptateurs, les tester en sandbox puis demander l'autorisation de basculer en production. Pas de clé dans le dépôt, ni dans le chat. Dev/staging/prod séparés, comptes propriétaires MINGLE.
