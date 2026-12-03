# Un secret fichier par service, et une rotation par la déclaration

Une seule image d'agent sert deux services. Elle lit `/run/secrets/cle` au
démarrage et n'en garde que le SHA-256 : chaque service doit donc recevoir sa
propre clé sous le même nom, ce qui demande la syntaxe longue (`source`,
`target`). Les contrôles lisent les montages réels, le contenu de `/run/secrets`
dans chaque conteneur, et comparent chaque empreinte à celle du fichier du coffre
relevée par le setup.

La rotation est le geste de l'apprenant : le lab pose la clé suivante, et la
déclaration doit pointer dessus, l'ancien fichier restant intact. Les fuites se
cherchent avec `grep -F -f <fichier>`, dans `docker inspect`, la configuration
rendue, les journaux et `docker export` : la valeur d'une clé ne passe jamais sur
une ligne de commande et n'est jamais affichée.

Les clés sont des valeurs pédagogiques, jamais des identifiants externes. Les
secrets fichiers de Compose seul ne promettent ni stockage chiffré ni protection
contre root. Le nettoyage retire les ressources du projet, l'image étiquetée du
lab, et Alpine si le lab l'a tirée.
