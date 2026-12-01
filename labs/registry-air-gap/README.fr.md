# Mesurer la livraison, pas le cache Docker local

Le produit est tiré et publié au setup ; son tag local est retiré.
Aucune livraison ni somme d'intégrité n'existe au départ.

Cinq contrôles notent la livraison : l'archive est présente, son reçu SHA-256
correspond, elle porte la configuration et toutes les couches publiées sous
`dsoxlab-air-gap:livree`, et, registre d'origine arrêté, l'image rechargée garde
exactement ses couches puis tourne sans réseau ni pull.
Skopeo lit tous les blobs de l'archive dans un répertoire neuf avant
d'impliquer Docker : ses couches préexistantes ne peuvent donc pas masquer
des couches absentes de l'archive. L'essai hors ligne n'utilise que ce
répertoire, jamais une référence réseau.

Le registre d'origine est restauré dans un bloc finally ; le tag importé
d'essai et les répertoires temporaires sont retirés. Le nettoyage ne vise que
les objets nommés et les images étiquetées de ce lab. Les images Alpine et
Registry d'origine sont conservées. HTTP sur la boucle locale est un banc
d'emballage volontaire, pas une recommandation TLS.
