import csv
import matplotlib.pyplot as plt
from collections import defaultdict

def lire_graphe_csv(chemin_fichier):
    """
    Lit un fichier CSV (liste d'arêtes u,v) et retourne le graphe
    sous forme de dictionnaire d'adjacence {noeud: {voisins}}.
    """
    adj = defaultdict(set)
    
    try:
        with open(chemin_fichier, 'r', encoding='utf-8') as f:
            for ligne in f:
                ligne = ligne.strip()
                
                if not ligne or ligne.startswith('#') or ligne.startswith('source'):
                    continue
                
                
                if ',' in ligne:
                    parts = ligne.split(',')
                elif ';' in ligne:
                    parts = ligne.split(';')
                else:
                    parts = ligne.split()
                
                if len(parts) >= 2:
                    try:
                        u = int(parts[0])
                        v = int(parts[1])
                        
                        # Ajout de l'arête non orientée
                        if u != v:
                            adj[u].add(v)
                            adj[v].add(u)
                    except ValueError:
                        continue # Ignore les lignes qui ne sont pas des entiers

    except FileNotFoundError:
        print(f"ERREUR CRITIQUE : Le fichier '{chemin_fichier}' est introuvable.")
        return {}
        
    return adj

def tracer_distribution_degres(adj, nom_fichier_sortie):
    """
    Génère un histogramme log-log de la distribution des degrés
    et sauvegarde l'image.
    """
    if not adj:
        return

    # Calcul des degrés
    degres = [len(voisins) for voisins in adj.values()]
    
    
    plt.figure(figsize=(10, 6))
    
    
    plt.hist(degres, bins=50, color='red', edgecolor='black', log=True, alpha=0.7)
    
    plt.title("Distribution des degrés (Echelle Log)")
    plt.xlabel("Degré (Nombre d'amis)")
    plt.ylabel("Nombre de nœuds (Echelle Log)")
    plt.grid(axis='y', which='both', linestyle='--', linewidth=0.5, alpha=0.7)
    
    try:
        plt.savefig(nom_fichier_sortie)
        print(f"Graphique sauvegardé : {nom_fichier_sortie}")
    except Exception as e:
        print(f"Erreur lors de la sauvegarde du graphique : {e}")
    finally:
        plt.close() # Libère la mémoire