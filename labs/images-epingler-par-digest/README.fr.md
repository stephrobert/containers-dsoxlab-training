# Figer l'image de départ d'un Dockerfile

`FROM image:tag` prend ce que le tag désigne le jour de la construction. `FROM image@sha256:...` prend toujours le même contenu.

Page associée : [Épingler un socle, et livrer hors ligne](https://www.stephane-robert.info/docs/conteneurs/images-conteneurs/epingler-et-livrer-hors-ligne/).

## 🔧 Avant de commencer

```bash
dsoxlab run images-epingler-par-digest
```

Le lab prépare ses fichiers dans `/opt/lab-image-pin`, avec son propre registre. Ils servent au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 🗄️ 1. Publier une première image de base

```bash
mkdir essai-epingle
cd essai-epingle
```

Tout se passe dans un dossier d'essai.

```bash
docker run -d --name essai-socle-depot -p 127.0.0.1:15099:5000 registry:3.1.2@sha256:d4032d4cc323c1731c707931ecada07a53076eac38e3b61ae57533f170f2c6c3
sleep 2
```

Un **registre** est le serveur où l'on publie les images. Celui-ci n'écoute que sur votre machine.

Cette image joue le rôle de la base commune.

```bash
nano Dockerfile.socle
```

```dockerfile
FROM alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
RUN echo ancien > /version
```

```bash
docker build -q -f Dockerfile.socle -t 127.0.0.1:15099/essai-socle:stable .
docker push 127.0.0.1:15099/essai-socle:stable
```

```text
sha256:ba1d4902c1e33769e592a120b20ce79c7bc5866dde5b22eb71c525578fcbe28e
The push refers to repository [127.0.0.1:15099/essai-socle]
8712c5652e59: Pushed
44136fa355b3: Pushed
7b229517ed22: Pushed
cfdec2579790: Pushed
stable: digest: sha256:ba1d4902c1e33769e592a120b20ce79c7bc5866dde5b22eb71c525578fcbe28e size: 855
```

**Notez le digest.**

## 🔀 2. Quelqu'un déplace le tag

```bash
sed -i 's/ancien/nouveau/' Dockerfile.socle
docker build -q -f Dockerfile.socle -t 127.0.0.1:15099/essai-socle:stable .
docker push -q 127.0.0.1:15099/essai-socle:stable
```

```text
sha256:a58da616e2d15995c48dabbddd0fcb4381228fb372ee56ea235436e456282b40
127.0.0.1:15099/essai-socle:stable
```

## 🎲 3. Construire sur le tag



```bash
nano Dockerfile
```

```dockerfile
FROM 127.0.0.1:15099/essai-socle:stable
CMD cat /version
```

```bash
docker build -q --pull -t essai-appli .
docker run --rm essai-appli
```

```text
sha256:131bc9af6821e9948214f943eae72c032d70720672e070ecfd7f00ef47795dad
nouveau
```

`--pull` redemande l'image au registre. Vous obtenez la nouvelle base, sans avoir changé une ligne.

## 📌 4. Construire sur le digest

Remplacez le tag par le digest noté à l'étape 1.

```bash
nano Dockerfile
```

```dockerfile
FROM 127.0.0.1:15099/essai-socle@sha256:ba1d4902c1e33769e592a120b20ce79c7bc5866dde5b22eb71c525578fcbe28e
CMD cat /version
```

```bash
docker build -q --pull -t essai-appli .
docker run --rm essai-appli
```

```text
sha256:3fdc6176fdb5532238d4e510503c388f5fb0fd67f2ff752fe16442fc2c1fe631
ancien
```

L'ancienne base revient, quoi que fasse le tag.

## 🧐 5. Vérifier tous les emplois

```bash
grep -n FROM Dockerfile
```

```text
1:FROM 127.0.0.1:15099/essai-socle@sha256:ba1d4902c1e33769e592a120b20ce79c7bc5866dde5b22eb71c525578fcbe28e
```

Chaque ligne `FROM`, et chaque `COPY --from=` qui nomme une image, doit porter un digest.

## 🧹 Nettoyage

```bash
docker rm -f essai-socle-depot
docker rmi essai-appli 127.0.0.1:15099/essai-socle:stable
cd
rm -r essai-epingle
```

Le registre, les images et le dossier d'essai ont disparu.

## 🎯 Le challenge

À vous : le même Dockerfile ne retrouve plus la base approuvée.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge images-epingler-par-digest
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run images-epingler-par-digest
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check images-epingler-par-digest
```
