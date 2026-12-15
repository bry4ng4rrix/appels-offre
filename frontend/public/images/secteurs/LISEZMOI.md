Photos des secteurs de la page d'accueil (components/vitrine/scenes-secteurs.tsx).

Un fichier par secteur, nommé d'après son code ; un secteur sans photo garde son dessin :
construction.webp education.webp finance.webp energie.webp
sante.webp informatique.webp eau.webp transport.webp

Format 10:7 (environ 800 x 560 px), moins de 80 Ko. Conversion :
  cwebp -q 75 -resize 800 560 ma-photo.jpg -o construction.webp
Puis reconstruire le frontend (la page d'accueil est précalculée).
