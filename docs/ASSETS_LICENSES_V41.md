# Assets & licences — V4.1

| Asset | Statut | Licence / provenance |
|---|---|---|
| Logo officiel MINGLE (`logo.png`, `logo-inverse.png`, `m-mark.png`) | Fourni | Propriété MINGLE |
| Hero V4 (`hero.webp` / mobile) | Démo | Illustration générée — ne pas présenter comme photo réelle |
| Photos d'accueil historiques | Démo illustrative | À remplacer par shootings / stock licencié |
| 24 affiches SVG `poster-*.svg` | Originales V4.1 | Création MINGLE démo |
| 3 scènes éditoriales `editorial-*.svg` | Originales V4.1 | Création MINGLE démo |
| DM Sans | Intégrée via Google Fonts | [SIL Open Font License 1.1](https://scripts.sil.org/OFL) |
| Recoleta Bold | **Non livrée** | Police commerciale — déposer les `.woff2` licenciés dans `public/fonts/` et activer `@font-face`. Fallback : Georgia |
| Données événements / témoignages | Fictifs | Non indexables, non commercialisables |

## Intégration Recoleta (quand fournie)
1. Placer `Recoleta-Bold.woff2` (et Regular si besoin) dans `public/fonts/`.
2. Ajouter dans `signature.css` :

```css
@font-face{
  font-family:'Recoleta';
  src:url('/fonts/Recoleta-Bold.woff2') format('woff2');
  font-weight:700;font-display:swap;
}
```

3. Retirer cette réserve du rapport de recette.
