import glob
import time
import os
import algos   # Import de nos algorithmes optimisés
import outils  # Import des outils de lecture et de dessin

def main():
    # Définition du chemin vers les données
    dossier_data = "data"
    
    # Récupération et tri des fichiers pour assurer un ordre d'exécution logique (0, 1, 2...)
    fichiers_csv = sorted(glob.glob(os.path.join(dossier_data, "*.csv")))

    if not fichiers_csv:
        print(f"Aucun fichier trouvé dans '{dossier_data}'.")
        return


    for chemin_fichier in fichiers_csv:
        nom_fichier = os.path.basename(chemin_fichier)
        print(f"   TRAITEMENT DU FICHIER : {nom_fichier}")
        print(f"{'-'*60}")
        
        # 1. Lecture
        print(f"--- Lecture du fichier... ---")
        # Chargement en mémoire dans la structure optimisée 
        adj = outils.lire_graphe_csv(chemin_fichier)
        
        if not adj: continue

        # 2. Analyse Topologique
        n = len(adj)
        # Calcul du nombre d'arêtes : somme des degrés / 2 car le graphe est non-orienté
        m = sum(len(v) for v in adj.values()) // 2
        degres = [len(v) for v in adj.values()]
        deg_max = max(degres) if degres else 0
        
        print("\n PARTIE 1 ")
        print(f"Nombre de sommets (n)  : {n}")
        print(f"Nombre d'arêtes (m)    : {m}")
        print(f"Degré Maximal          : {deg_max}")

        # Génération du graphique log-log pour le rapport (preuve de la loi de puissance)
        nom_image = nom_fichier.replace('.csv', '_distrib.png')
        outils.tracer_distribution_degres(adj, nom_image)


        print("\n PARTIE 2 ")
        t_debut = time.time()
        
        # Étape A : Pré-traitement (Calcul de la dégénérescence k et de l'ordre sigma)
        # Complexité linéaire O(n+m) grâce au Bucket Sort
        k, ordre, _ = algos.calculer_degenerescence(adj)
        
        # Étape B : Algorithme de décomposition (Algorithme 1 du papier)
        # Recherche locale optimisée par Bron-Kerbosch avec Pivot
        cliques = algos.detecter_communautes(adj, ordre)
        
        t_fin = time.time()
        
        # Calcul des statistiques finales
        taille_max = max(len(c) for c in cliques) if cliques else 0

        print(f"Dégénérescence (k)     : {k}")
        print(f"Nombre de cliques max  : {len(cliques)}")
        print(f"Taille Max d'une clique: {taille_max}")
        print(f"Temps d'exécution      : {t_fin - t_debut:.4f} secondes")

    print(f"\n{'-'*60}")
    print("---- FIN DU PROGRAMME ----")

if __name__ == "__main__":
    main()