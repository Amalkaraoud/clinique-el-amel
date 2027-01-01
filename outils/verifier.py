#!/usr/bin/env python3
"""Clinique El-Amel - controle hors ligne des configurations
Realise par Amal Karaoud & Mahdi Ghozzi
Modele : commutation 802.1Q (maquette) et listes de controle d'acces (cible).
Ce controle ne remplace pas les essais dans Packet Tracer ou sur materiel."""
import re,sys,itertools,pathlib
R=pathlib.Path(__file__).resolve().parent.parent/'configs'; ko=0; n=0
def t(nom,ok):
    global ko,n; n+=1; ko+=not ok; print(('OK   ' if ok else 'ECHEC'),nom)
def blocs(f):
    b={};c=None;v=set()
    for l in f.read_text().splitlines():
        s=l.strip()
        if re.match(r'interface ',l): c=s[10:].strip(); b[c]=[]
        elif l.startswith(' ') and c: b[c].append(s)
        else: c=None
        m=re.fullmatch(r'vlan (\d+)',l.strip())
        if m: v.add(int(m[1]))
    return b,v
g=lambda L,p:next((x[len(p):].strip() for x in L if x.startswith(p)),None)
S={p.stem:blocs(p) for p in sorted((R/'maquette').glob('*.txt'))}
LK=[('SW-TR1','GigabitEthernet0/1','SW-TR2','GigabitEthernet0/1'),('SW-TR1','GigabitEthernet0/2','SW-TR3-Imagerie','GigabitEthernet0/1'),('SW-TR2','GigabitEthernet0/2','SW-TR3-Imagerie','GigabitEthernet0/2')]
PC={'PC1':('SW-TR1',1),'PC2':('SW-TR1',2),'PC3':('SW-TR2',1),'PC4':('SW-TR2',2),'PC5':('SW-TR3-Imagerie',1),'PC6':('SW-TR3-Imagerie',2)}
al=lambda sw,i:set(map(int,g(S[sw][0][i],'switchport trunk allowed vlan').split(',')))
vl=lambda pc:int(g(S[PC[pc][0]][0][f'FastEthernet0/{PC[pc][1]}'],'switchport access vlan'))
def joint(a,b,coupe=None):
    if vl(a)!=vl(b): return False
    v=vl(a); vu={PC[a][0]}; f=list(vu)
    while f:
        x=f.pop()
        for k,(p,i,q,j) in enumerate(LK):
            if k==coupe or v not in al(p,i) or v not in al(q,j): continue
            for u,w in((p,q),(q,p)):
                if u==x and w not in vu: vu.add(w); f.append(w)
    return PC[b][0] in vu
print('--- Maquette : commutation 802.1Q')
for h,(b,v) in S.items(): t(f'{h} : VLAN 10 20 30 40 50 99 999 crees',v=={10,20,30,40,50,99,999})
for p,i,q,j in LK:
    t(f'trunk {p} {i[-3:]} - {q} {j[-3:]} : listes et natif identiques, VLAN 40 present, VLAN 1 absent',al(p,i)==al(q,j) and 40 in al(p,i) and 1 not in al(p,i) and g(S[p][0][i],'switchport trunk native')==g(S[q][0][j],'switchport trunk native')=='vlan 999')
for h,(b,v) in S.items(): t(f'{h} : tout port inutilise est ferme',all('shutdown' in L for i,L in b.items() if i.startswith('Fast') and int(i.split('/')[1])>2))
for a,b in itertools.combinations(PC,2):
    att=(a,b) in {('PC1','PC3'),('PC2','PC6')}
    t(f'{a} (VLAN {vl(a)}) -> {b} (VLAN {vl(b)}) : {"joignable" if att else "isole"}',joint(a,b)==att)
for k in range(3): t(f'coupure du lien {LK[k][0]} - {LK[k][2]} : les 2 paires restent jointes',joint('PC1','PC3',k) and joint('PC2','PC6',k))
print('--- Cible : ACL du coeur')
ip=lambda s:sum(int(x)<<(24-8*i) for i,x in enumerate(s.split('.')))
A={};c=None
for l in (R/'cible'/'SW-COEUR.txt').read_text().splitlines():
    m=re.match(r'ip access-list extended (\S+)',l)
    if m: c=A.setdefault(m[1],[])
    elif l.startswith(' ') and c is not None and l.split()[0] in('permit','deny'): c.append(l.split())
    elif not l.startswith(' '): c=None
def passe(acl,pr,s,sp,d,dp,est=False):
    for r in A[acl]:
        w=r[2:];
        def ad(x):
            nonlocal w
            if w[0]=='any': w=w[1:]; return True
            if w[0]=='host': o=ip(w[1])==ip(x); w=w[2:]; return o
            o=(ip(x)|ip(w[1]))==(ip(w[0])|ip(w[1])); w=w[2:]; return o
        def po(x):
            nonlocal w
            if w and w[0]=='eq': o=x==int(w[1]); w=w[2:]; return o
            if w and w[0]=='range': o=int(w[1])<=x<=int(w[2]); w=w[3:]; return o
            return True
        o=[ad(s),po(sp),ad(d),po(dp)]
        if r[1] in('ip',pr) and all(o) and ('established' not in w or est): return r[0]=='permit'
    return False
F=[('Imagerie vers PACS, DICOM 104','ACL-V30-IN','tcp','10.8.30.11','10.8.60.20',104,1),('Automate vers SIL, HL7 2575','ACL-V30-IN','tcp','10.8.30.12','10.8.60.21',2575,1),('Imagerie vers Internet','ACL-V30-IN','tcp','10.8.30.11','198.51.100.9',443,0),('Imagerie vers invites','ACL-V30-IN','tcp','10.8.30.11','10.8.50.11',80,0),
('Imagerie vers gestion, SSH','ACL-V30-IN','tcp','10.8.30.11','10.8.99.1',22,0),('Imagerie vers AD, SMB','ACL-V30-IN','tcp','10.8.30.11','10.8.60.10',445,0),('Medecin vers PACS, HTTPS','ACL-V20-IN','tcp','10.8.20.11','10.8.60.20',443,1),('Medecin vers modalite d imagerie','ACL-V20-IN','tcp','10.8.20.11','10.8.30.11',104,0),
('Administration vers PACS','ACL-V10-IN','tcp','10.8.10.11','10.8.60.20',443,0),('Administration vers dossier patient','ACL-V10-IN','tcp','10.8.10.11','10.8.60.21',443,1),('Administration vers Internet','ACL-V10-IN','tcp','10.8.10.11','198.51.100.9',443,1),('Telephone vers IPBX, SIP TLS','ACL-V40-IN','tcp','10.8.40.20','10.8.60.30',5061,1),
('Camera vers IPBX','ACL-V40-IN','tcp','10.8.40.130','10.8.60.30',5061,0),('Camera vers Internet','ACL-V40-IN','tcp','10.8.40.130','198.51.100.9',443,0),('NVR vers camera, RTSP','ACL-V60-IN','tcp','10.8.60.40','10.8.40.130',554,1),('PACS vers poste medical, connexion neuve','ACL-V60-IN','tcp','10.8.60.20','10.8.20.11',445,0),
('Bastion vers commutateur, SSH','ACL-V60-IN','tcp','10.8.60.52','10.8.99.21',22,1),('PACS vers commutateur, SSH','ACL-V60-IN','tcp','10.8.60.20','10.8.99.21',22,0),('Borne vers controleur, CAPWAP','ACL-V98-IN','udp','10.8.98.11','10.8.60.51',5246,1),('Borne vers PACS','ACL-V98-IN','tcp','10.8.98.11','10.8.60.20',443,0)]
for nom,a,p,s,d,dp,att in F: t(f'{nom} : {"autorise" if att else "refuse"}',passe(a,p,s,50000,d,dp)==bool(att))
t('Reponse de la camera au NVR (etablie) : autorise',passe('ACL-V40-IN','tcp','10.8.40.130',554,'10.8.60.40',50000,True))
t('Camera vers NVR, connexion neuve : refuse',not passe('ACL-V40-IN','tcp','10.8.40.130',50000,'10.8.60.40',554))
print('--- Cible : coherence des liaisons coeur-acces')
B,V=blocs(R/'cible'/'SW-COEUR.txt'); t('Le VLAN 50 (invites) n a aucune interface routee sur le coeur','Vlan50' not in B)
for h,p in(('SW-RDC',1),('SW-TR1',2),('SW-TR2',3),('SW-TR3-Imagerie',4)):
    b,v=blocs(R/'cible'/f'{h}.txt'); a=g(b['Port-channel1'],'switchport trunk allowed vlan'); c=g(B[f'Port-channel{p}'],'switchport trunk allowed vlan')
    t(f'{h} : memes VLAN aux deux extremites ({a})',a==c and set(map(int,a.split(',')))<=v)
t('Toute passerelle porte une ACL entrante',all(any('access-group' in x for x in L) for i,L in B.items() if i.startswith('Vlan') and i not in('Vlan1','Vlan70')))
print(f'--- {n-ko}/{n} controles conformes'); sys.exit(bool(ko))
