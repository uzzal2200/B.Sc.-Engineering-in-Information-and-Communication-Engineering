Lab 04: Transfer packets through two different network
(static routing) (2 router)
router 0:
enable
conf t

interface fa0/0
ip address 192.168.1.2 255.255.255.0
no shutdown

interface fa0/1
ip address 192.168.2.2 255.255.255.0
no shutdown

exit

ip route 192.168.3.0 255.255.255.0 192.168.1.3

end
wr

router 1:
enable
conf t

interface fa0/0
ip address 192.168.1.3 255.255.255.0
no shutdown

interface fa0/1
ip address 192.168.3.2 255.255.255.0
no shutdown

exit

ip route 192.168.2.0 255.255.255.0 192.168.1.2

end
wr

Lab 04: Transfer packets through two different network
(static routing) (3 router)
Router: 2911
switch: 2950-24

router 0:
enable
configure terminal

interface gig0/1
ip address 192.168.1.1 255.255.255.0
no shutdown

interface gig0/0
ip address 192.168.2.1 255.255.255.0
no shutdown

! Static Routes
ip route 192.168.5.0 255.255.255.0 192.168.1.2
ip route 192.168.3.0 255.255.255.0 192.168.1.2
ip route 192.168.4.0 255.255.255.0 192.168.1.2

end
write memory

router 1:
enable
configure terminal

interface gig0/1
ip address 192.168.1.2 255.255.255.0
no shutdown

interface gig0/2
ip address 192.168.4.1 255.255.255.0
no shutdown

interface gig0/0
ip address 192.168.5.1 255.255.255.0
no shutdown

! Static Routes
ip route 192.168.2.0 255.255.255.0 192.168.1.1
ip route 192.168.3.0 255.255.255.0 192.168.4.2

end
write memory

router 2:
enable
configure terminal

interface gig0/1
ip address 192.168.4.2 255.255.255.0
no shutdown

interface gig0/0
ip address 192.168.3.1 255.255.255.0
no shutdown

! Static Routes
ip route 192.168.2.0 255.255.255.0 192.168.4.1
ip route 192.168.5.0 255.255.255.0 192.168.4.1
ip route 192.168.1.0 255.255.255.0 192.168.4.1

end
write memory

Design a network with proper labeling with the following components and transfer packets through different networks:

i) 1 router
ii) 3 switches
iii) 12 hosts

en
conf t

int g0/0
ip address 192.168.2.1 255.255.255.0
no shut

int g0/1
ip address 192.168.3.1 255.255.255.0
no shut

int g0/2
ip address 192.168.4.1 255.255.255.0
no shut

end
wr

---

## Lab 5: Configure Dynamic IP routing through DHCP

Router: 2911
swtich: 2950-24

## 2 Router (configuation)

Router1 (Left LAN)
en
conf t

interface gig0/1
ip address 192.168.1.1 255.255.255.0
no shutdown

interface gig0/0
ip address 192.168.2.1 255.255.255.0
no shutdown

exit

ip route 192.168.3.0 255.255.255.0 192.168.1.2

end
wr

Router2 (Right LAN)
en
conf t

interface gig0/1
ip address 192.168.1.2 255.255.255.0
no shutdown

interface gig0/0
ip address 192.168.3.1 255.255.255.0
no shutdown

exit

ip route 192.168.2.0 255.255.255.0 192.168.1.1

end
wr

Router: 3 (configuration)

Router1 (Left)
en
conf t

interface g0/1
ip address 192.168.1.1 255.255.255.0
no shut

interface g0/0
ip address 192.168.3.1 255.255.255.0
no shut

ip dhcp pool LAN1
network 192.168.3.0 255.255.255.0
default-router 192.168.3.1

ip route 192.168.4.0 255.255.255.0 192.168.1.2
ip route 192.168.5.0 255.255.255.0 192.168.1.2

end
wr

🔵 Router2 (Middle)
en
conf t

interface g0/1
ip address 192.168.1.2 255.255.255.0
no shut

interface g0/2
ip address 192.168.2.1 255.255.255.0
no shut

interface g0/0
ip address 192.168.4.1 255.255.255.0
no shut

ip dhcp pool LAN2
network 192.168.4.0 255.255.255.0
default-router 192.168.4.1

ip route 192.168.3.0 255.255.255.0 192.168.1.1
ip route 192.168.5.0 255.255.255.0 192.168.2.2

end
wr

🔴 Router3 (Right)
en
conf t

interface g0/1
ip address 192.168.2.2 255.255.255.0
no shut

interface g0/0
ip address 192.168.5.1 255.255.255.0
no shut

ip dhcp pool LAN3
network 192.168.5.0 255.255.255.0
default-router 192.168.5.1

ip route 192.168.3.0 255.255.255.0 192.168.2.1
ip route 192.168.4.0 255.255.255.0 192.168.2.1

end
wr

---

### Exam :

enable
conf t

interface g0/0
ip address 192.168.3.1 255.255.255.0
no shutdown

interface g0/1
ip address 192.168.4.1 255.255.255.0
no shutdown

exit

ip dhcp pool LAN1
network 192.168.3.0 255.255.255.0
default-router 192.168.3.1
dns-server 8.8.8.8

ip dhcp pool LAN2
network 192.168.4.0 255.255.255.0
default-router 192.168.4.1
dns-server 8.8.8.8

end
wr

Lab 06: Configure Enhanced Interior Gateway Routing
Protocol (EIGRP)

---

## FOR TWO ROUTER:

## Router used: 2911

## Switches: 2950-24

Router1
en
conf t

int g0/0
ip address 192.168.2.1 255.255.255.0
no shut

int g0/1
ip address 192.168.1.1 255.255.255.0
no shut

router eigrp 10
no auto-summary
network 192.168.1.0 255.255.255.0
network 192.168.2.0 255.255.255.0

end
wr

Router2

en
conf t

int g0/1
ip address 192.168.1.2 255.255.255.0
no shut

int g0/0
ip address 192.168.3.1 255.255.255.0
no shut

router eigrp 10
no auto-summary
network 192.168.1.0 255.255.255.0
network 192.168.3.0 255.255.255.0

end
wr

Neighbor check: show ip eigrp neighbors
Route check: show ip route
show ip int brief

## FOR THREEE ROUTER:

Router 1 (Left)
en
conf t

int gig0/0
ip address 172.16.1.1 255.255.255.0
no shut

int gig0/1
ip address 172.16.12.1 255.255.255.252
no shut

router eigrp 10
network 172.16.1.0 255.255.255.0
network 172.16.12.0 255.255.255.252
no auto-summary

end
wr
🟡 Router 2 (Middle)
en
conf t

int gig0/0
ip address 172.16.12.2 255.255.255.252
no shut

int gig0/1
ip address 172.16.23.1 255.255.255.252
no shut

router eigrp 10
network 172.16.12.0 255.255.255.252
network 172.16.23.0 255.255.255.252
no auto-summary

end
wr
🟢 Router 3 (Right)
en
conf t

int gig0/0
ip address 172.16.3.1 255.255.255.0
no shut

int gig0/1
ip address 172.16.23.2 255.255.255.252
no shut

router eigrp 10
network 172.16.3.0 255.255.255.0
network 172.16.23.0 255.255.255.252
no auto-summary

end
wr
💻 PC Configuration
Left PC
IP: 172.16.1.2
Subnet: 255.255.255.0
Gateway: 172.16.1.1
Right PC
IP: 172.16.3.2
Subnet: 255.255.255.0
Gateway: 172.16.3.1

Lab_Exam:

Router 1 (Left)
en
conf t

interface gig0/0
ip address 192.168.3.1 255.255.255.0
no shutdown

interface gig0/1
ip address 192.168.4.1 255.255.255.0
no shutdown

interface gig0/2
ip address 192.168.1.1 255.255.255.0
no shutdown

router eigrp 10
no auto-summary
network 192.168.3.0 255.255.255.0
network 192.168.4.0 255.255.255.0
network 192.168.1.0 255.255.255.0

end
wr
✅ Router 2 (Right)
en
conf t

interface gig0/0
ip address 192.168.5.1 255.255.255.0
no shutdown

interface gig0/1
ip address 192.168.6.1 255.255.255.0
no shutdown

interface gig0/2
ip address 192.168.1.2 255.255.255.0
no shutdown

router eigrp 10
no auto-summary
network 192.168.5.0 255.255.255.0
network 192.168.6.0 255.255.255.0
network 192.168.1.0 255.255.255.0

end
wr
🔥 Important Check
✔️ Neighbor check
show ip eigrp neighbors

👉 output এ neighbor দেখালে perfect 👍

✔️ Routing check
show ip route

👉 এখানে D দেখাবে (EIGRP routes)

## Lab 07: Configure Routing Information Protocol (RIP)

## For Router 3

#R0
en
conf t

int gig0/0
ip address 10.0.12.1 255.255.255.252
no shutdown

int gig0/1
ip address 192.168.10.1 255.255.255.0
no shutdown

router rip
version 2
no auto-summary
network 10.0.12.0
network 192.168.10.0

end
wr

#####R1

en
conf t

int gig0/0
ip address 10.0.12.2 255.255.255.252
no shutdown

int gig0/1
ip address 10.0.23.1 255.255.255.252
no shutdown

router rip
version 2
no auto-summary
network 10.0.12.0
network 10.0.23.0

end
wr

#####R2

en
conf t

int gig0/0
ip address 10.0.23.2 255.255.255.252
no shutdown

int gig0/1
ip address 192.168.20.1 255.255.255.0
no shutdown

router rip
version 2
no auto-summary
network 10.0.23.0
network 192.168.20.0

end
wr

## 2020-2021(RIP): 2 Router: 5 Swithces: 10 Host

Router 1 (Left Router)
enable
conf t

interface g0/0
ip address 192.168.2.1 255.255.255.0
no shutdown

interface g0/1
ip address 192.168.3.1 255.255.255.0
no shutdown

interface g0/2
ip address 192.168.1.1 255.255.255.252
no shutdown

exit

router rip
version 2
no auto-summary

network 192.168.1.0
network 192.168.2.0
network 192.168.3.0

end
wr

✅ Router 2 (Right Router)
enable
conf t

interface g0/0
ip address 192.168.4.1 255.255.255.0
no shutdown

interface g0/1
ip address 192.168.5.1 255.255.255.0
no shutdown

interface g0/2
ip address 192.168.1.2 255.255.255.252
no shutdown

exit

router rip
version 2
no auto-summary

network 192.168.1.0
network 192.168.4.0
network 192.168.5.0

end
wr

## Lab 8: Configure Open Shortest Path First (OSPF) Routing Protocol

## 3 Router

R1 (Left Router)
en
conf t
hostname R1

interface g0/0
ip address 192.168.1.1 255.255.255.0
no shutdown

interface g0/1
ip address 10.1.12.1 255.255.255.252
no shutdown

interface g0/2
ip address 10.1.13.1 255.255.255.252
no shutdown

router ospf 1
network 192.168.1.0 0.0.0.255 area 0
network 10.1.12.0 0.0.0.3 area 0
network 10.1.13.0 0.0.0.3 area 0

end
wr
✅ 🔵 R2 (Top Router)
en
conf t
hostname R2

interface g0/0
ip address 10.1.12.2 255.255.255.252
no shutdown

interface g0/1
ip address 10.1.23.1 255.255.255.252
no shutdown

router ospf 1
network 10.1.12.0 0.0.0.3 area 0
network 10.1.23.0 0.0.0.3 area 0

end
wr
✅ 🔵 R3 (Right Router)
en
conf t
hostname R3

interface g0/0
ip address 192.168.3.1 255.255.255.0
no shutdown

interface g0/1
ip address 10.1.13.2 255.255.255.252
no shutdown

interface g0/2
ip address 10.1.23.2 255.255.255.252
no shutdown

router ospf 1
network 192.168.3.0 0.0.0.255 area 0
network 10.1.13.0 0.0.0.3 area 0
network 10.1.23.0 0.0.0.3 area 0

end
wr

## Previoues Exam: 2 Route: 3 Switches: 10 host

R1
conf t
hostname R1

int g0/0
ip address 192.168.1.1 255.255.255.252
no shut

int g0/1
ip address 192.168.2.1 255.255.255.0
no shut

int g0/2
ip address 192.168.3.1 255.255.255.0
no shut

router ospf 1
router-id 1.1.1.1
network 192.168.1.0 0.0.0.3 area 0
network 192.168.2.0 0.0.0.255 area 0
network 192.168.3.0 0.0.0.255 area 0

end
wr
🔧 R2
conf t
hostname R2

int g0/0
ip address 192.168.1.2 255.255.255.252
no shut

int g0/1
ip address 192.168.4.1 255.255.255.0
no shut

router ospf 1
router-id 2.2.2.2
network 192.168.1.0 0.0.0.3 area 0
network 192.168.4.0 0.0.0.255 area 0

end
wr

### OSPF 4 Router:

OSPF CONFIG (ALL ROUTER)

👉 Area = 0 use করবো

✅ Router19 (LEFT SIDE)
en
conf t

interface g0/0
ip address 192.168.10.1 255.255.255.0
no shutdown

interface g0/1
ip address 10.0.12.1 255.255.255.252
no shutdown

interface g0/2
ip address 10.0.13.1 255.255.255.252
no shutdown

router ospf 1
router-id 1.1.1.1
network 192.168.10.0 0.0.0.255 area 0
network 10.0.12.0 0.0.0.3 area 0
network 10.0.13.0 0.0.0.3 area 0

end
wr
✅ Router18 (TOP)
en
conf t

interface g0/0
ip address 10.0.12.2 255.255.255.252
no shutdown

interface g0/1
ip address 10.0.24.1 255.255.255.252
no shutdown

router ospf 1
router-id 2.2.2.2
network 10.0.12.0 0.0.0.3 area 0
network 10.0.24.0 0.0.0.3 area 0

end
wr
✅ Router21 (BOTTOM)
en
conf t

interface g0/0
ip address 10.0.13.2 255.255.255.252
no shutdown

interface g0/1
ip address 10.0.34.1 255.255.255.252
no shutdown

router ospf 1
router-id 3.3.3.3
network 10.0.13.0 0.0.0.3 area 0
network 10.0.34.0 0.0.0.3 area 0

end
wr
✅ Router20 (RIGHT SIDE)
en
conf t

interface g0/0
ip address 10.0.24.2 255.255.255.252
no shutdown

interface g0/1
ip address 10.0.34.2 255.255.255.252
no shutdown

interface g0/2
ip address 192.168.20.1 255.255.255.0
no shutdown

router ospf 1
router-id 4.4.4.4
network 10.0.24.0 0.0.0.3 area 0
network 10.0.34.0 0.0.0.3 area 0
network 192.168.20.0 0.0.0.255 area 0

end
wr
💻 PC CONFIG
PC41
IP: 192.168.10.2
Mask: 255.255.255.0
Gateway: 192.168.10.1
PC42
IP: 192.168.20.2
Mask: 255.255.255.0
Gateway: 192.168.20.1

## Lab 9: Configure Virtual Local Area Network (VLAN)

## 3 Switches:

swhitch 1

enable
conf t

vlan 10
name IT
exit

vlan 20
name HR
exit

interface fa0/1
switchport mode access
switchport access vlan 10
exit

interface fa0/2
switchport mode access
switchport access vlan 10
exit

interface fa0/3
switchport mode access
switchport access vlan 20
exit

interface fa0/4
switchport mode access
switchport access vlan 20
exit

interface fa0/5
switchport mode trunk
exit

end
wr

swhitch 2
enable
conf t

vlan 10
name IT
exit

vlan 20
name HR
exit

interface fa0/1
switchport mode access
switchport access vlan 10
exit

interface fa0/2
switchport mode access
switchport access vlan 10
exit

interface fa0/3
switchport mode access
switchport access vlan 20
exit

interface fa0/4
switchport mode access
switchport access vlan 20
exit

interface fa0/5
switchport mode trunk
exit

interface fa0/6
switchport mode trunk
exit

end
wr

swhitch 3

enable
conf t

vlan 10
name IT
exit

vlan 20
name HR
exit

interface fa0/1
switchport mode access
switchport access vlan 10
exit

interface fa0/2
switchport mode access
switchport access vlan 10
exit

interface fa0/3
switchport mode access
switchport access vlan 20
exit

interface fa0/4
switchport mode access
switchport access vlan 20
exit

interface fa0/5
switchport mode trunk
exit

end
wr

VLAN 10 (Yellow Area)
PC0 → 192.168.10.1
PC1 → 192.168.10.2

PC4 → 192.168.10.3
PC5 → 192.168.10.4

PC8 → 192.168.10.5
PC9 → 192.168.10.6

VLAN 20 (Purple Area)
PC2 → 192.168.20.1
PC3 → 192.168.20.2

PC6 → 192.168.20.3
PC7 → 192.168.20.4

PC10 → 192.168.20.5
PC11 → 192.168.20.6

## Lab exam previous Year

SWITCH 1 (Left)
enable
conf t

vlan 10
name ICE
vlan 20
name CSE
vlan 30
name EECE

! VLAN 10 (top 2 PC)
interface fa0/1
switchport mode access
switchport access vlan 10

interface fa0/2
switchport mode access
switchport access vlan 10

! VLAN 20 (pink)
interface fa0/3
switchport mode access
switchport access vlan 20

! VLAN 30 (blue)
interface fa0/4
switchport mode access
switchport access vlan 30

! trunk to next switch
interface fa0/5
switchport mode trunk

end
wr
🔥 ✅ SWITCH 2 (Middle)
enable
conf t

vlan 10
name ICE
vlan 20
name CSE
vlan 30
name EECE

! VLAN 10
interface fa0/1
switchport mode access
switchport access vlan 10

interface fa0/2
switchport mode access
switchport access vlan 10

! VLAN 20
interface fa0/3
switchport mode access
switchport access vlan 20

! VLAN 30
interface fa0/4
switchport mode access
switchport access vlan 30

! trunk both sides
interface fa0/5
switchport mode trunk

interface fa0/6
switchport mode trunk

end
wr
🔥 ✅ SWITCH 3 (Right)
enable
conf t

vlan 10
name ICE
vlan 20
name CSE
vlan 30
name EECE

! VLAN 10
interface fa0/1
switchport mode access
switchport access vlan 10

interface fa0/2
switchport mode access
switchport access vlan 10

! VLAN 20
interface fa0/3
switchport mode access
switchport access vlan 20

! VLAN 30
interface fa0/4
switchport mode access
switchport access vlan 30

! trunk to previous switch
interface fa0/5
switchport mode trunk

end
wr

show vlan brief
show interfaces trunk

Lab 1 — Basic Networking Commands

ipconfig
ipconfig /all
ping 8.8.8.8
ping google.com
tracert google.com
arp -a
nslookup google.com
netstat
hostname

Lab 10 — Network Troubleshooting

ipconfig
ping 127.0.0.1
ping 192.168.0.1
ping 8.8.8.8
nslookup google.com
tracert google.com
arp -a
netstat


show ip interface brief
ping <neighbor IP>
 show ip ospf neighbor
  show ip route show ip 
ospf interface brief reload
show vlan brief
show interfaces trunk

EvtFp?eqUj9Wsn7