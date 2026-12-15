Photos des secteurs de la page d'accueil (components/vitrine/scenes-secteurs.tsx).

Un fichier par secteur, nommé d'après son code ; un secteur sans photo garde son dessin :
construction.webp education.webp finance.webp energie.webp
sante.webp informatique.webp eau.webp transport.webp

Format 10:7 (environ 800 x 560 px), moins de 80 Ko. Conversion :
  cwebp -q 75 -resize 800 560 ma-photo.jpg -o construction.webp
Puis reconstruire le frontend (la page d'accueil est précalculée).

Photos actuelles : Unsplash, licence Unsplash (gratuite, crédit non obligatoire), recadrées en 800 x 560.
- construction : Christian Agbede — unsplash.com/photos/U4penYTuR04
- education : Quilia — unsplash.com/photos/zFSo6bnZJTw
- energie : Sergio Martins, Nelspruit — unsplash.com/photos/1UtCVFoZwn4
- sante : Vitaly Gariev — unsplash.com/photos/c1ZGaJTOnJs
- eau : Andrew Itaga, Ouganda — unsplash.com/photos/e0N0tpl26EU
- transport : Arjun Baroi — unsplash.com/photos/ZqvYqnlkicw
- informatique : Vitaly Gariev — unsplash.com/photos/yd_RKGH_RH4
- finance : wilsan u (billets en ariary) — unsplash.com/photos/LltVVoYNpIw
