# La variante arm64 porte un binaire amd64

Le contexte `/opt/lab-croise/appli` sur `docker.lab` construit un petit
programme Go. Lancé, il affiche l'architecture pour laquelle il a été compilé
et un mot propre à ce lab : `GOARCH=amd64 mot=...`.

Son Dockerfile vise deux plateformes. L'étape de compilation tourne déjà sur la
machine qui construit, grâce à `FROM --platform=$BUILDPLATFORM`. Mais rien ne
dit à Go quelle architecture produire : la variante `linux/arm64` sort avec un
binaire `amd64`, et le build ne signale rien.

L'émulation arm64 n'est pas installée sur cette VM, et elle ne doit pas
l'être : ici, chaque `RUN` exécuté sous la plateforme arm64 échoue en
`exec format error`.

## Mission

Corrigez le Dockerfile, puis publiez `127.0.0.1:15322/croise:1.0` dans le
registre du lab.

- L'index porte exactement deux variantes : `linux/amd64` et `linux/arm64`.
- Le binaire `/app` de chaque variante est bien de son architecture, et il est
  compilé depuis le `main.go` actuel.
- La variante `linux/amd64` affiche `GOARCH=amd64 mot=<le mot de main.go>`.
- L'image se reconstruit pour les deux plateformes sans émulateur.

Ne modifiez pas `main.go` ni `go.mod`. Le registre `dsoxlab-croise-registre`
n'écoute que sur `127.0.0.1` : laissez-le tel quel.

Le builder par défaut ne construit plusieurs plateformes qu'avec le magasin
d'images containerd. `docker info` vous dit lequel cette VM emploie. Si le
builder par défaut refuse, créez un builder `docker-container` nommé
`dsoxlab-croise` : le nettoyage du lab le retire.

## Comment c'est vérifié

Les contrôles lisent l'index dans le registre, tirent chaque variante par le
digest de son manifeste et lisent l'en-tête ELF de son `/app`. Ils lancent la
variante amd64. Puis ils changent le mot de `main.go` dans une copie de votre
contexte, retirent l'émulation arm64 si elle est revenue, et reconstruisent
sans cache pour les deux plateformes : la variante arm64 doit porter un binaire
AArch64 qui contient le nouveau mot.
