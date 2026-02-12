import streamlit as st
import random
import time
import copy

# --- CONFIGURATION ---
JOUEUR = 'X'
IA = 'O'
VIDE = None

# --- LOGIQUE DU JEU ---
def initialiser_plateau():
    return [[VIDE for _ in range(3)] for _ in range(3)]

def est_plein(plateau):
    return all(cell is not VIDE for row in plateau for cell in row)

def verifier_victoire(plateau, joueur):
    # Lignes
    for row in plateau:
        if all(cell == joueur for cell in row): return True
    # Colonnes
    for col in range(3):
        if all(plateau[row][col] == joueur for row in range(3)): return True
    # Diagonales
    if all(plateau[i][i] == joueur for i in range(3)): return True
    if all(plateau[i][2-i] == joueur for i in range(3)): return True
    return False

def obtenir_coups_possibles(plateau):
    coups = []
    for r in range(3):
        for c in range(3):
            if plateau[r][c] == VIDE:
                coups.append((r, c))
    return coups

# --- IA (ALGORITHME MINIMAX) ---
def minimax(plateau, profondeur, is_maximizing):
    if verifier_victoire(plateau, IA): return 10 - profondeur
    if verifier_victoire(plateau, JOUEUR): return profondeur - 10
    if est_plein(plateau): return 0

    if is_maximizing:
        best_score = -1000
        for (r, c) in obtenir_coups_possibles(plateau):
            plateau[r][c] = IA
            score = minimax(plateau, profondeur + 1, False)
            plateau[r][c] = VIDE # Backtracking
            best_score = max(score, best_score)
        return best_score
    else:
        best_score = 1000
        for (r, c) in obtenir_coups_possibles(plateau):
            plateau[r][c] = JOUEUR
            score = minimax(plateau, profondeur + 1, True)
            plateau[r][c] = VIDE # Backtracking
            best_score = min(score, best_score)
        return best_score

def meilleur_coup_ia(plateau, niveau):
    coups = obtenir_coups_possibles(plateau)
    
    # Niveau Facile : 100% Aléatoire
    if niveau == "Facile":
        return random.choice(coups) if coups else None

    # Niveau Moyen : 30% d'erreur, 70% de Minimax
    if niveau == "Moyen":
        if random.random() < 0.3:
            return random.choice(coups)

    # Niveau Impossible (Minimax pur)
    best_score = -1000
    best_move = None
    
    # On mélange les coups pour varier les parties si plusieurs coups se valent
    random.shuffle(coups) 
    
    for (r, c) in coups:
        plateau[r][c] = IA
        score = minimax(plateau, 0, False)
        plateau[r][c] = VIDE
        if score > best_score:
            best_score = score
            best_move = (r, c)
            
    return best_move

# --- INTERFACE STREAMLIT ---
st.set_page_config(page_title="Morpion Pro", page_icon="❌")

st.title("❌ Morpion - Tic Tac Toe ⭕")
st.markdown("Défie l'intelligence artificielle. En mode **Impossible**, tu ne peux pas gagner.")

# Sidebar
st.sidebar.header("Paramètres")
niveau = st.sidebar.select_slider("Niveau de l'IA", options=["Facile", "Moyen", "Impossible"])
if st.sidebar.button("Nouvelle Partie"):
    st.session_state.board = initialiser_plateau()
    st.session_state.game_over = False
    st.session_state.winner = None
    st.session_state.turn = JOUEUR
    st.rerun()

# Initialisation Session
if 'board' not in st.session_state:
    st.session_state.board = initialiser_plateau()
    st.session_state.game_over = False
    st.session_state.winner = None
    st.session_state.turn = JOUEUR

# Fonction de jeu
def jouer(r, c):
    if st.session_state.board[r][c] == VIDE and not st.session_state.game_over:
        # Coup Joueur
        st.session_state.board[r][c] = JOUEUR
        
        if verifier_victoire(st.session_state.board, JOUEUR):
            st.session_state.winner = JOUEUR
            st.session_state.game_over = True
        elif est_plein(st.session_state.board):
            st.session_state.game_over = True
            st.session_state.winner = "Draw"
        else:
            st.session_state.turn = IA
            
            # Coup IA (immédiat pour le Morpion, pas besoin de spinner long)
            move_ia = meilleur_coup_ia(st.session_state.board, niveau)
            if move_ia:
                r_ia, c_ia = move_ia
                st.session_state.board[r_ia][c_ia] = IA
                
                if verifier_victoire(st.session_state.board, IA):
                    st.session_state.winner = IA
                    st.session_state.game_over = True
                elif est_plein(st.session_state.board):
                    st.session_state.game_over = True
                    st.session_state.winner = "Draw"
            
            st.session_state.turn = JOUEUR

# Affichage du message de fin
if st.session_state.game_over:
    if st.session_state.winner == JOUEUR:
        st.success("🎉 Incroyable ! Tu as battu l'IA !")
        st.balloons()
    elif st.session_state.winner == IA:
        st.error("💀 L'IA a gagné. Essaie encore !")
    else:
        st.warning("🤝 Match Nul !")

# Affichage de la grille (Style CSS propre via Streamlit Columns)
# On utilise des colonnes pour centrer un peu la grille
col_gauche, col_grille, col_droite = st.columns([1, 2, 1])

with col_grille:
    for r in range(3):
        cols = st.columns(3)
        for c in range(3):
            case = st.session_state.board[r][c]
            # Label du bouton : X, O ou Espace vide
            label = case if case else " "
            
            # Si la case est vide et jeu en cours, on met un bouton
            if case == VIDE and not st.session_state.game_over:
                if cols[c].button(label, key=f"btn_{r}_{c}", use_container_width=True):
                    jouer(r, c)
                    st.rerun()
            else:
                # Si case occupée ou fin de jeu, on affiche juste un bouton désactivé stylisé
                cols[c].button(label, key=f"btn_{r}_{c}_disabled", disabled=True, use_container_width=True)

st.markdown("---")
st.caption("Développé par M.Siméon Immaculé KONOU avec Python & Streamlit | Algo Minimax")