# Trouver la règle qui bloque un flux réseau

Quand un flux ne passe pas, on suit le chemin **saut par saut** et on lit les compteurs des règles du pare-feu. Ici, trois petits réseaux isolés sur la machine : un client, un routeur, un serveur.

Page associée : [Diagnostiquer réseau et pare-feu](https://www.stephane-robert.info/docs/conteneurs/moteurs-conteneurs/docker/reseau-et-pare-feu/).

## 🔧 Avant de commencer

```bash
dsoxlab run reseau-pare-feu-cible
```

Le lab prépare un service dans `/opt/dsoxlab-reseau-pare-feu-cible`. Il sert au challenge : **n'y touchez pas pendant le cours**.

Sorties relevées avec Docker 29.9.2 sur Debian 13, le 9 décembre 2026. Les identifiants, les adresses et les durées seront différents chez vous.

## 🧱 1. Trois espaces réseau

```bash
for n in client routeur serveur; do sudo ip netns add essai-$n; done
sudo ip netns list
```

```text
essai-serveur
essai-routeur
essai-client
```

Un **namespace** est un espace réseau isolé : sa propre pile, comme une petite machine.

## 🔗 2. Les relier par un routeur

```bash
sudo ip link add ec type veth peer name rc
sudo ip link set ec netns essai-client
sudo ip link set rc netns essai-routeur
sudo ip link add es type veth peer name rs
sudo ip link set es netns essai-serveur
sudo ip link set rs netns essai-routeur
```

Un **veth** est un câble virtuel à deux bouts. Chaque bout est rangé dans un espace.

```bash
sudo ip netns exec essai-client ip addr add 10.77.1.10/24 dev ec
sudo ip netns exec essai-routeur ip addr add 10.77.1.1/24 dev rc
sudo ip netns exec essai-routeur ip addr add 10.77.2.1/24 dev rs
sudo ip netns exec essai-serveur ip addr add 10.77.2.10/24 dev es
for n in client:ec routeur:rc routeur:rs serveur:es; do sudo ip netns exec essai-${n%:*} ip link set ${n#*:} up; done
sudo ip netns exec essai-routeur sysctl -w net.ipv4.ip_forward=1
sudo ip netns exec essai-client ip route add default via 10.77.1.1
sudo ip netns exec essai-serveur ip route add default via 10.77.2.1
```

On donne une adresse à chaque bout, on active les interfaces, on autorise le routeur à faire passer les paquets (`ip_forward`) et on indique à chacun la route par défaut.

## 🌐 3. Un serveur web de l'autre côté

```bash
mkdir -p page
echo bonjour > page/index.html
sudo ip netns exec essai-serveur python3 -m http.server 8080 --directory page > /dev/null 2>&1 &
sleep 1
sudo ip netns exec essai-client curl -s -m 3 http://10.77.2.10:8080/
```

```text
bonjour
```

Sans pare-feu, le flux passe.

## 🚧 4. Une règle qui bloque tout

```bash
sudo ip netns exec essai-routeur iptables -P FORWARD DROP
sudo ip netns exec essai-client curl -s -m 3 http://10.77.2.10:8080/; echo "code: $?"
```

```text
code: 28
```

`-P FORWARD DROP` : par défaut, rien ne traverse. `curl` attend puis abandonne (code `28`) : un `DROP` se tait, il ne répond pas.

## 🔢 5. Lire les compteurs

```bash
sudo ip netns exec essai-routeur iptables -vnL FORWARD
```

```text
Chain FORWARD (policy DROP 3 packets, 180 bytes)
 pkts bytes target     prot opt in     out     source               destination
```

La première colonne compte les paquets vus. Une règle à zéro n'a jamais servi.

## ✅ 6. Ouvrir seulement ce flux

```bash
sudo ip netns exec essai-routeur iptables -A FORWARD -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT
sudo ip netns exec essai-routeur iptables -A FORWARD -p tcp --dport 8080 -j ACCEPT
sudo ip netns exec essai-client curl -s -m 3 http://10.77.2.10:8080/
```

```text
bonjour
```

La première règle laisse passer les réponses des échanges déjà ouverts. La seconde ouvre le port 8080 vers le serveur, rien d'autre. **L'ordre compte** : la première règle qui correspond gagne.

## 🧹 Nettoyage

```bash
sudo pkill -f 'http.server 8080'
sudo ip netns del essai-client
sudo ip netns del essai-routeur
sudo ip netns del essai-serveur
rm -r page
```

Les trois espaces réseau et leur serveur ont disparu.

## 🎯 Le challenge

À vous : un flux métier est bloqué quelque part. Trouvez le saut, corrigez ce flux seulement.

Quittez d'abord la machine, puis lisez la mission depuis votre poste :

```bash
exit
dsoxlab challenge reseau-pare-feu-cible
```

Reconnectez-vous pour travailler :

```bash
dsoxlab run reseau-pare-feu-cible
```

Quand vous avez terminé, quittez la machine et vérifiez :

```bash
exit
dsoxlab check reseau-pare-feu-cible
```
