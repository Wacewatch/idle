# NEXUS BREACH - Idle RPG Cyberpunk (v3)

## Problem Statement
Créer un jeu idle RPG cyberpunk entièrement en FRANÇAIS avec:
- Système de compte pour jouer
- Tout sauvegardé en BDD MongoDB
- Aucune limite de niveau ou de stats
- Items uniques avec stats et grades/raretés
- Jeu solo ou coop (guildes)
- Événements à heures fixes avec boss mondial
- 6 classes (Briseur, Gardien, Fantôme, Chiffreur, Coureur, Architecte) sélection directe au clic
- Interface "Idle Hacking" avec sidebar, stats détaillées, farming
- Évolution d'items (coût et pourcentage de réussite)
- Farming de ressources (Code, Compute, Mine, Sniff)
- Système de succès (achievements)
- Contrats/quêtes journaliers
- Mécaniques avancées de Syndicat (taxes sur gains, boosts basés sur trésorerie)

## Architecture

### Backend (FastAPI + MongoDB)
- **Auth**: JWT cookies, bcrypt
- **6 Classes**: Briseur, Gardien, Fantôme, Chiffreur, Coureur, Architecte
- **8 Zones**: Serveur PME → Vide Numérique (infini)
- **7 Raretés**: Rebut → Mythique
- **8 Slots équipement**: Charge Utile, Pare-feu, Analyseur, Coque, Pilote, Routeur, Daemon, Noyau
- **15 Affixes possibles**: ATK, DEF, HP, SPD, CRIT, CRIT_DMG, PEN, EVASION, VOL_VIE, REGEN, BARRIERE, EPINES, BONUS_XP, BONUS_CR, TAUX_DROP
- **Guildes**: Création, membres, officiers, taxes, boosts trésorerie
- **4 Boss mondiaux**: Heures fixes rotatifs (0h/12h, 6h/18h, 3h/15h, 9h/21h UTC)
- **4 Activités Farming**: Codage (snippets), Calcul (cycles), Minage (hashes), Sniff (packets)
- **Succès**: 6 catégories (combat, collecte, equipement, economie, progression, contrats)
- **Contrats journaliers**: 4 contrats/jour avec objectifs variables
- **Évolution d'items**: Coût + chance de réussite décroissante
- **Prestige**: Reset niveau 100 avec bonus permanents

### Frontend (React + Tailwind)
- Page Auth FR: Connexion/Inscription
- Sélection classe: Clic direct sur carte
- Dashboard avec sidebar 8 menus:
  1. INTRUSION - Combat auto, zones, stats
  2. INVENTAIRE - Équipement, inventaire, amélioration d'items, décompilation
  3. FARMING - 4 activités avec start/stop, niveaux, XP
  4. CONTRATS - Quêtes journalières avec progression et récompenses
  5. SUCCÈS - Catégories de réalisations avec barres de progression
  6. SYNDICAT - Guildes avec taxes, boosts trésorerie
  7. ÉVÉNEMENTS - Boss mondial avec timer
  8. CLASSEMENT - Top joueurs et guildes

## What's Been Implemented

### V1 (Initial) ✅
- Auth (register/login/logout)
- 6 classes cyberpunk
- Combat auto-idle
- 8 zones de difficulté
- 7 raretés d'items
- Inventaire et équipement

### V2 (UI Redesign) ✅
- Interface "Idle Hacking" avec sidebar
- 100% français
- Sélection classe directe au clic
- Décompilation individuelle et en masse

### V3 (New Features - April 7, 2026) ✅
- Backend: Évolution d'items, farming, succès, contrats, taxes/boosts guilde
- Frontend: FarmingPanel, ContratsPanel, SuccesPanel
- Frontend: ItemTooltip avec section amélioration (coût, chance %)
- Frontend: SyndicatPanel avec taxes, trésorerie, et achat de boosts
- Fix: ProtectedRoute re-fetch joueur après login

## Test Credentials
- Email: hacker@pro.fr / Password: hack123 (BRISEUR, Pseudo: HackerPro)

## Test Results (V3)
- Backend: 100% (17/17 tests)
- Frontend: 100% (tous les tests passent)

## Prioritized Backlog

### P1 (Prochaine Phase)
- Événements mondiaux (World Boss) - vérifier UI complète et interactions
- Arbre de talents avec talent_pts
- Crafting d'items avec ressources

### P2 (Moyen terme)
- PvP arena
- Pet/companion
- Chat de guilde
- Auction house

### P3 (Long terme)
- Sons et musique
- Animations de combat améliorées
- Mobile PWA
- Mode sombre/clair (toggle)
