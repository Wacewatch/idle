# NEXUS BREACH - Idle RPG Cyberpunk

## Problem Statement
Jeu idle RPG cyberpunk 100% FRANÇAIS avec progression infinie, farming, items, succès, contrats, syndicats.

## Architecture
- Backend: FastAPI + PyMongo async (MongoDB), JWT cookies
- Frontend: React + Tailwind CSS + Phosphor Icons
- Single file: server.py + App.js

## Implemented Features (V5 - April 7, 2026)

### Core
- Auth (register/login/logout), 6 classes cyberpunk, 8 zones combat
- 7 raretés items, inventaire/équipement, décompilation (masse + individuelle)
- Prestige system, classements joueurs/guildes

### V4-V5 Features
- **Intrusion**: Terminal animé (nmap, ssh, curl, SQL), toujours succès, gains ressources
- **Contrats**: 6/jour (tous intrusions), 1 actif à la fois, ACTIVER/RÉCLAMER, bonus clear +6 HC
- **Boutique Hardware**: RESSOURCES (multi snippets/cycles/hashes/packets +5%/niv), COMBAT (crit/def/speed), RICHESSE (XP/Loot/Drop)
- **Succès**: Tiers dots colorés, récompenses chips, multiplicateur global
- **Syndicat**: Taxes configurables (sliders 0-20%), boosts via trésorerie
- **Farming**: 4 activités (Code, Compute, Mine, Sniff), auto-collection pendant combat
- **Items**: niveau_requis adapté au joueur, drops 10x plus rares
- **Events**: Boss mondial avec récompenses XP/CR

### Bug Fixes (V5)
- Migration old activity keys (codage->code, calcul->compute, minage->mine)
- Fix sync-combat 422 errors for old player data
- Fix Syndicat crash (React error with Pydantic error objects)
- Fix events attack response (added xp_gain, cr_gain)
- Fix items drop rate (10x less common)
- Hardware categories reorganized (resource multipliers separate from XP/Loot)

## Test Results
- Backend: 100% (23/23)
- Frontend: 100%

## Backlog
### P1
- Arbre de talents, Crafting, Marketplace
### P2
- PvP arena, Pet/companion, Chat guilde
### P3
- Sons/musique, Mobile PWA
