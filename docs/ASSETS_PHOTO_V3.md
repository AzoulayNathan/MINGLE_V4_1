# Assets : photographie authentique, pas de fausse preuve sociale
La V3 réutilise les photos illustratives IA de V2 (environ 508×252 px) en limitant le recadrage agressif du hero et en conservant les éléments de marque sous forme CSS/SVG. Ce ne sont PAS des photographies d'événements MINGLE. Les téléchargements externes ont échoué dans l'environnement de travail (DNS et téléchargement distant indisponibles), donc aucun remplacement HD n'est revendiqué.

## Sélection de références à vérifier puis télécharger
- Hero / apéro : Vitaly Gariev, https://unsplash.com/photos/friends-enjoying-drinks-on-a-rooftop-at-sunset-TB8vUq5vQBA
- Communauté : https://unsplash.com/photos/friends-taking-a-selfie-on-a-rooftop-party-OKdqgLi1k4c
- Dîner : Anky Lau, https://unsplash.com/photos/a-group-of-people-toasting-with-drinks-at-a-dinner-table-vYK48O7HDOU
- Brunch / partage : https://unsplash.com/photos/friends-are-sharing-pizza-and-conversation-at-a-restaurant-Isbx9diUnhU
- Yoga : Anna Stampfli, https://unsplash.com/photos/a-group-of-people-doing-yoga-outside-on-a-sunny-day-eqQWmHIx9us
- Escalade : Stacie Ong, https://unsplash.com/photos/a-group-of-people-standing-around-a-climbing-wall-0w6HiZ557C8
- Randonnée : https://unsplash.com/photos/a-group-of-people-climbing-up-a-mountain-Dmn9NhjC8Fw
- Autres slots à sourcer : céramique, cuisine, soirée, culture, solidaire (shootings ou fonds photographiques validés).

Ces pages sont présentées comme gratuites sous licence Unsplash dans les résultats consultés. Vérifier la licence de chaque fichier, les droits à l'image, les marques et toute restriction de contexte : https://unsplash.com/license et https://help.unsplash.com/en/articles/2612329-releases-and-trademarks. Ne jamais présenter ces visuels de stock comme des événements passés de MINGLE. Photos propres à la marque préférables.

## Import contrôlé
`python tools/import_photo.py chemin/vers/original.jpg hero --source-url URL --rights "Licence et droits vérifiés" --credit "Photographe"`
Le script refuse les originaux trop petits, ne fait pas d'upscale, garde l'original et écrit la provenance. Minimum hero 1800 px large et 650 haut, autres 1200 px large et 650 haut. Produire des versions web responsives 480/768/1200/1800 lors du raccordement Next.js, éviter le chargement de toutes les photos au premier écran. Fichiers Recoleta Bold et DM Sans officiels à intégrer par l'équipe avec licences. Les fallbacks locaux Georgia / Arial ne sont pas la typographie finale.
