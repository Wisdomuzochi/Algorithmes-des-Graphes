import time
import gc  

def calculer_degenerescence(adj):
    """
    Trie les sommets par dégénérescence (k-core) en O(n+m) via un tri par casiers (Bucket Sort).
    """
    degres = {noeud: len(voisins) for noeud, voisins in adj.items()}
    if not degres: return 0, [], {}

    max_deg = max(degres.values())
    
    # Structure de "Buckets" : l'index i contient l'ensemble des sommets de degré i
    buckets = [set() for _ in range(max_deg + 1)]
    for noeud, d in degres.items(): buckets[d].add(noeud)
    
    k_max = 0
    ordre = []
    
    # Tableau booléen pour un accès O(1) 
    max_id = max(adj.keys())
    traites = [False] * (max_id + 1)
    
    min_idx = 0
    nb_traites = 0
    n = len(adj)
    
    # Boucle principale 
    while nb_traites < n:
        # Trouve le premier seau non vide (le plus petit degré actuel)
        while min_idx <= max_deg and not buckets[min_idx]:
            min_idx += 1
        if min_idx > max_deg: break
        
        v = buckets[min_idx].pop()
        
        # Mise à jour de la dégénérescence globale k
        if min_idx > k_max: k_max = min_idx
            
        ordre.append(v)
        traites[v] = True
        nb_traites += 1
        
        # Mise à jour dynamique des degrés des voisins restants
        for voisin in adj[v]:
            if voisin <= max_id and not traites[voisin]:
                d = degres[voisin]
                if d > min_idx:
                    # Déplacement du voisin vers le seau inférieur (degré - 1)
                    buckets[d].remove(voisin)
                    d_new = d - 1
                    degres[voisin] = d_new
                    buckets[d_new].add(voisin)
                    
                    # Ajustement du pointeur min_idx si nécessaire
                    if d_new < min_idx: min_idx = d_new

    rang = {noeud: i for i, noeud in enumerate(ordre)}
    return k_max, ordre, rang

def bron_kerbosch_pivot(R, P, X, adj, cliques_trouvees):
    """
    Implémentation récursive de Bron-Kerbosch avec choix de Pivot.
    R : Clique en cours, P : Candidats, X : Exclus (déjà traités)
    """
    if not P and not X:
        # Condition de sortie : on garde les cliques de taille > 1 
        if len(R) > 1:
            cliques_trouvees.append(R)
        return

    if not P: return 

    # Choix du Pivot : maximise |P ∩ N(u)| pour minimiser les appels récursifs
    if not X:
        u = max(P, key=lambda node: len(P.intersection(adj[node])))
    else:
        # Union in-place optimisée
        union_px = P | X
        u = max(union_px, key=lambda node: len(P.intersection(adj[node])))
    
    # On ne teste que les candidats qui ne sont PAS voisins du pivot
    candidats = P - adj[u]
    
    for v in candidats:
        bron_kerbosch_pivot(
            R | {v}, 
            P & adj[v], # Restriction aux voisins de v
            X & adj[v], 
            adj, 
            cliques_trouvees
        )
        # Déplacement de v des candidats vers les exclus
        P.remove(v)
        X.add(v)

def detecter_communautes(adj, ordre=None):
    """
    Algorithme de décomposition basé sur la dégénérescence (Algorithme 1).
    """
    # Optimisation système : évite les latences mémoire durant la récursion
    gc.disable()
    
    try:
        if ordre is None:
            k, ordre, rang = calculer_degenerescence(adj)
        else:
            rang = {noeud: i for i, noeud in enumerate(ordre)}
            k = 0 

        cliques_totales = []
        get_rang = rang.get # Cache de la fonction pour vitesse dans la boucle
        
        # Itération sur les sommets selon l'ordre de dégénérescence
        for v in ordre:
            rang_v = get_rang(v)
            voisins = adj[v]
            
            # Construction des voisinages via Set Comprehensions (plus rapide que boucles)
            # P : Voisins "futurs" (rang supérieur) 
            P = {u for u in voisins if get_rang(u) > rang_v}
            
            # X : Voisins "passés" (rang inférieur) -> Garantit la maximalité globale
            # Si une clique peut s'étendre vers X, elle est rejetée (déjà trouvée)
            X = {u for u in voisins if get_rang(u) < rang_v}
            
            # Lancement de la recherche locale sur le sous-graphe induit
            bron_kerbosch_pivot({v}, P, X, adj, cliques_totales)
            
    finally:
        # Réactivation obligatoire 
        gc.enable()
        
    return cliques_totales