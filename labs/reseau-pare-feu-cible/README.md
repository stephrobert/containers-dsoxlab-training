# Find the rule that blocks a network flow

When a flow does not pass, follow the path **hop by hop** and read the firewall rule counters. Here, three small isolated networks on the machine: a client, a router, a server.

Related page: [Diagnose Docker network and firewall issues](https://www.stephane-robert.info/en/docs/docker/diagnose-docker-network-and-firewall-issues/).

## 🔧 Before you start

```bash
dsoxlab run reseau-pare-feu-cible
```

The lab prepares a service in `/opt/dsoxlab-reseau-pare-feu-cible`. It belongs to the challenge: **do not touch it during the course**.

Outputs captured with Docker 29.9.2 on Debian 13, on 9 December 2026. Your IDs, addresses and durations will differ.

## 🧱 1. Three network spaces

```bash
for n in client routeur serveur; do sudo ip netns add essai-$n; done
sudo ip netns list
```

```text
essai-serveur
essai-routeur
essai-client
```

A **namespace** is an isolated network space: its own stack, like a small machine.

## 🔗 2. Link them through a router

```bash
sudo ip link add ec type veth peer name rc
sudo ip link set ec netns essai-client
sudo ip link set rc netns essai-routeur
sudo ip link add es type veth peer name rs
sudo ip link set es netns essai-serveur
sudo ip link set rs netns essai-routeur
```

A **veth** is a virtual cable with two ends. Each end goes into a space.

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

Give each end an address, enable the interfaces, allow the router to forward packets (`ip_forward`) and give each one its default route.

## 🌐 3. A web server on the other side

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

Without a firewall the flow passes.

## 🚧 4. A rule that blocks everything

```bash
sudo ip netns exec essai-routeur iptables -P FORWARD DROP
sudo ip netns exec essai-client curl -s -m 3 http://10.77.2.10:8080/; echo "code: $?"
```

```text
code: 28
```

`-P FORWARD DROP`: by default nothing goes through. `curl` waits then gives up (code `28`): a `DROP` stays silent, it does not answer.

## 🔢 5. Read the counters

```bash
sudo ip netns exec essai-routeur iptables -vnL FORWARD
```

```text
Chain FORWARD (policy DROP 3 packets, 180 bytes)
 pkts bytes target     prot opt in     out     source               destination
```

The first column counts packets seen. A rule at zero never matched.

## ✅ 6. Open only this flow

```bash
sudo ip netns exec essai-routeur iptables -A FORWARD -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT
sudo ip netns exec essai-routeur iptables -A FORWARD -p tcp --dport 8080 -j ACCEPT
sudo ip netns exec essai-client curl -s -m 3 http://10.77.2.10:8080/
```

```text
bonjour
```

The first rule lets through the replies of exchanges already open. The second opens port 8080 to the server, nothing else. **Order matters**: the first matching rule wins.

## 🧹 Clean up

```bash
sudo pkill -f 'http.server 8080'
sudo ip netns del essai-client
sudo ip netns del essai-routeur
sudo ip netns del essai-serveur
rm -r page
```

The three network spaces and their server are gone.

## 🎯 The challenge

Your turn: a business flow is blocked somewhere. Find the hop and fix only that flow.

Leave the machine first, then read the mission from your workstation:

```bash
exit
dsoxlab challenge reseau-pare-feu-cible
```

Connect again to work:

```bash
dsoxlab run reseau-pare-feu-cible
```

When you are done, leave the machine and check:

```bash
exit
dsoxlab check reseau-pare-feu-cible
```
