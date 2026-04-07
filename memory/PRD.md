# NEXUS BREACH - Idle RPG Cyberpunk

## Problem Statement
Créer un jeu idle RPG cyberpunk avec:
- Système de compte pour jouer
- Tout sauvegardé en BDD MongoDB (vraiment tout)
- Aucune limite de niveau ou de stats
- Items uniques avec stats et grades/raretés
- Jeu solo ou coop (guildes)
- Événements à heures fixes avec boss mondial

## User Choices
- Thème: Cyberpunk/Hacking
- Classes: Hacker, Netrunner, Cipher, Ghost, Architect
- Combat: Automatique en temps réel avec progression de zones
- Style: Unique cyberpunk neon

## Architecture

### Backend (FastAPI + MongoDB)
- **Auth**: JWT cookies, bcrypt password hashing
- **Players**: Stats, niveau, XP, équipement, inventaire
- **Items**: Génération procédurale avec 6 raretés
- **Zones**: 7 zones de difficulté progressive
- **Guilds**: Création, membres, stats cumulées
- **Events**: Boss mondiaux à heures fixes (8h, 10h, 12h, 14h, 16h, 18h, 20h, 22h UTC)
- **Leaderboards**: Classements joueurs et guildes

### Frontend (React + Tailwind)
- Page Auth: Login/Register avec fond cyberpunk
- Character Creation: 5 classes avec stats
- Dashboard: Combat auto, stats, équipement, zones
- Guild Panel: Création, gestion, membres
- Events Panel: Boss mondial avec timer
- Leaderboard: Classements

## What's Been Implemented (April 7, 2026)

### Backend Features ✅
- User registration/login with JWT auth
- 5 character classes with unique stats
- 7 combat zones with scaling difficulty
- Real-time auto-combat system
- Item generation with 6 rarity levels
- Equipment system (6 slots)
- Guild system with leadership
- World boss events (3 bosses, hourly schedule)
- Player and guild leaderboards

### Frontend Features ✅
- Cyberpunk terminal-style UI
- Auth page with neon effects
- Class selection with stat preview
- Combat dashboard with real-time updates
- Inventory management
- Guild creation and management
- Event boss panel
- Leaderboard tabs

### Data Models
- Users: email, username, password_hash
- Players: class, level, xp, stats, inventory, equipment, guild_id
- Items: name, type, slot, rarity, ilvl, base_stat, affixes
- Guilds: name, leader, members, level, total_damage
- World Events: boss hp, contributors, rewards

## Prioritized Backlog

### P0 (Critical)
- ✅ Auth system
- ✅ Combat system
- ✅ Item generation
- ✅ Guild system
- ✅ World events

### P1 (High Priority - Next Phase)
- Prestige/Rebirth system
- Trading between players
- Guild wars
- Daily quests
- Achievement system

### P2 (Medium Priority)
- PvP arena
- Crafting system
- Pet/companion system
- Skill tree
- Boss dungeons

### P3 (Nice to Have)
- Chat system
- Auction house
- Cosmetics
- Mobile optimization
- Sound effects

## Test Credentials
- Email: test@nexus.com / Password: test123
- Email: ninja@nexus.com / Password: ninja123

## API Endpoints
See /app/memory/test_credentials.md for full list
