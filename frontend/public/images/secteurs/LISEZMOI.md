Photos des secteurs de la page d'accueil (components/vitrine/scenes-secteurs.tsx).

Un fichier par secteur, nommé d'après son code ; un secteur sans photo garde son dessin :
construction.webp education.webp finance.webp energie.webp
sante.webp informatique.webp eau.webp transport.webp

Format 10:7 (environ 800 x 560 px), moins de 80 Ko. Conversion :
  cwebp -q 75 -resize 800 560 ma-photo.jpg -o construction.webp
Puis reconstruire le frontend (la page d'accueil est précalculée).

Photos actuelles : Unsplash, licence Unsplash (gratuite, crédit non obligatoire), recadrées en 800 x 560.
- construction : Mugabi Owen, Ouganda — unsplash.com/photos/qUOjMuKDkrM
- education : Doug Linstedt, Lagos — unsplash.com/photos/jEEYZsaxbH4
- energie : Sergio Martins, Nelspruit — unsplash.com/photos/1UtCVFoZwn4
- sante : Vitaly Gariev — unsplash.com/photos/c1ZGaJTOnJs
- eau : Andrew Itaga, Ouganda — unsplash.com/photos/e0N0tpl26EU
- transport : Arjun Baroi — unsplash.com/photos/ZqvYqnlkicw
- informatique : @disruptxn, Lagos — unsplash.com/photos/kwzWjTnDPLk
- finance : Jakub Żerdzicki — unsplash.com/photos/QgXJUf6-cv8
