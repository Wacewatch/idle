# NEXUS BREACH - Idle RPG Cyberpunk

## Problem Statement
Jeu idle RPG cyberpunk 100% FRANÇAIS avec:
- Système de compte complet (tout sauvegardé en BDD)
- Progression infinie (aucune limite de niveau/stats)
- Items uniques avec stats, grades, raretés (7 niveaux)
- Solo ou coop (guildes/syndicats)
- Événements mondiaux à heures fixes
- 6 classes (Briseur, Gardien, Fantôme, Chiffreur, Coureur, Architecte)
- Interface "Idle Hacking" avec sidebar, terminal animé, stats détaillées
- Évolution d'items (coût et % de réussite)
- Farming de ressources (Code, Compute, Mine, Sniff)
- Boutique Hardware (modules améliorables)
- Système de succès avec tiers et récompenses
- Contrats journaliers (1 actif à la fois, bonus clear)
- Syndicat avec taxes configurables et boosts

## Architecture
- Backend: FastAPI + PyMongo async (MongoDB)
- Frontend: React + Tailwind CSS + Phosphor Icons
- Auth: JWT cookies (httponly, samesite=lax)
- Single file architecture: server.py + App.js

## What's Been Implemented

### V1-V2: Core Game ✅
- Auth, 6 classes, combat auto, 8 zones, 7 raretés, inventaire/équipement
- Interface "Idle Hacking" sidebar + 100% français

### V3: New Features ✅ (April 7, 2026)
- Backend: Évolution items, farming, succès, contrats, taxes/boosts guilde

### V4: Massive Overhaul ✅ (April 7, 2026)
- **Intrusion**: Terminal animé (nmap, ssh, curl, SQL commands), toujours succès, gains de ressources
- **Contrats**: 6 contrats/jour (tous intrusions), 1 actif à la fois, ACTIVER/RÉCLAMER/RÉCLAMÉ, bonus clear +6 HC
- **Boutique Hardware**: 3 catégories (Ressources, Combat, Richesse), modules améliorables, x5/x10/x25 bulk
- **Succès**: Tiers avec dots colorés, récompenses chips, multiplicateur global
- **Syndicat**: Taxes configurables (sliders), boosts trésorerie
- **Fix items**: niveau_requis adapté au joueur
- **Combat**: Gains de ressources (snippets, cycles, hashes, packets)
- **Widget contrat**: Sidebar affiche le contrat actif

## Test Results (V4)
- Backend: 100% (14/14)
- Frontend: 100%

## Prioritized Backlog

### P1
- Événements mondiaux (UI + interactions complètes)
- Arbre de talents
- Crafting d'items avec ressources

### P2
- PvP arena, Marketplace, Pet/companion
- Chat de guilde, Auction house
- Activity log (historique événements)

### P3
- Sons/musique, animations améliorées
- Mobile PWA, Mode sombre/clair
