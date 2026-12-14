🎤 Pitch : Projet « Network »
1. Contexte et objectif (≈ 20 s)

« Pour ce premier projet de stage, l'objectif était de modéliser sous Cisco Packet Tracer une infrastructure simple composée de deux réseaux distincts : un réseau interne, qui représente le réseau de l'entreprise, et un réseau externe, qui représente l'extérieur. Ces deux réseaux sont reliés par un routeur. »

2. Architecture (≈ 30 s)

« L'architecture comprend :

côté interne : 3 postes (PC1, PC2, PC3) connectés à un switch Cisco 2960 ;
un routeur Cisco 2911 (R1), qui fait la liaison entre les deux réseaux ;
côté externe : un poste (PC4) qui simule le réseau extérieur.

Le switch relie les machines à l'intérieur d'un même réseau, alors que le routeur permet de passer d'un réseau à un autre. »

 PC1 ─┐
 PC2 ─┼── Switch ── G0/0 [ Routeur R1 ] G0/1 ── PC4
 PC3 ─┘
   Réseau interne                     Réseau externe
   192.168.10.0/24                    192.168.20.0/24
3. Plan d'adressage (≈ 20 s)
Équipement	Interface	Adresse IP	Masque	Passerelle
R1	G0/0 (interne)	192.168.10.1	255.255.255.0	–
R1	G0/1 (externe)	192.168.20.1	255.255.255.0	–
PC1 / PC2 / PC3	Fa0	192.168.10.11 / .12 / .13	255.255.255.0	192.168.10.1
PC4	Fa0	192.168.20.11	255.255.255.0	192.168.20.1

« J'ai d'abord établi ce plan d'adressage avant de configurer quoi que ce soit. Chaque réseau a sa propre plage en /24, et chaque poste utilise comme passerelle par défaut l'adresse du routeur de son côté. »

4. Configuration (≈ 20 s)

« Sur le routeur, en ligne de commande (CLI), j'ai attribué une adresse IP à chacune des deux interfaces, je les ai activées avec no shutdown, puis j'ai sauvegardé la configuration avec copy running-config startup-config. Les postes ont été configurés en adressage IP statique. Le switch n'a pas eu besoin de configuration particulière. »

5. Tests et résultats (≈ 30 s)

« J'ai validé le fonctionnement avec des tests ping progressifs :

Interne ↔ interne (PC1 → PC2) : réussi, la communication passe par le switch ;
Interne → externe (PC1 → PC4) : réussi, le paquet traverse le routeur ;
Externe → interne (PC4 → PC2) : réussi, la communication fonctionne dans les deux sens.

Pour confirmer que le paquet passe bien par le routeur, on peut regarder le TTL : il vaut 128 à l'intérieur du réseau et 127 entre les deux réseaux, ce qui montre que le paquet a traversé un routeur.

La première requête perdue lors des tests entre réseaux est normale : c'est le temps de résolution ARP, c'est-à-dire la découverte des adresses MAC. »

6. Prochaines étapes (≈ 15 s)

« La prochaine étape est le versionnement du projet avec Git : cloner le dépôt GitHub de l'équipe, travailler sur une branche dédiée, déposer le fichier .pkt, la documentation et les captures, puis ouvrir une Pull Request pour validation.
Comme amélioration possible, on pourrait ajouter du NAT sur le routeur, afin de masquer les adresses internes comme dans un vrai accès Internet. »