# NEXUS BREACH - Idle RPG Cyberpunk (v2)

## Problem Statement
Créer un jeu idle RPG cyberpunk entièrement en FRANÇAIS avec:
- Système de compte pour jouer
- Tout sauvegardé en BDD MongoDB
- Aucune limite de niveau ou de stats
- Items uniques avec stats et grades/raretés
- Jeu solo ou coop (guildes)
- Événements à heures fixes avec boss mondial
- 6 classes au lieu de 5
- Sélection de classe DIRECTE au clic (sans bouton)

## User Choices (v2)
- Interface 100% FRANÇAIS
- 6 Classes: Breacher, Guardian, Phantom, Cipher, Netrunner, Architect
- Sélection directe au clic sans bouton "Créer"
- Plus de zones, stats, raretés, ressources

## Architecture

### Backend (FastAPI + MongoDB)
- **Auth**: JWT cookies, bcrypt
- **6 Classes**: Breacher, Guardian, Phantom, Cipher, Netrunner, Architect
- **8 Zones**: Sous-Réseau Alpha → Vide Numérique ∞
- **7 Raretés**: Rebut → Mythique
- **6 Slots équipement**: Core, Shield, Neural, Crypto, Daemon, Exploit
- **15 Affixes possibles**: ATK, DEF, SPD, CRIT, CRIT_DMG, HP, REGEN, PEN, XP_BONUS, CR_BONUS, EVASION, THORNS, BARRIER, LIFESTEAL, DROP_RATE
- **Guildes**: Création, membres, officers, logs
- **4 Boss mondiaux**: Heures fixes (0h, 3h, 6h, 9h, 12h, 15h, 18h, 21h UTC)
- **Ressources**: Data Shards, Crypto Bits, Net Packets
- **Prestige**: Reset niveau 100 avec bonus permanents

### Frontend (React + Tailwind)
- Page Auth FR: Connexion/Inscription
- Sélection classe: Clic direct sans bouton
- Dashboard: Combat auto, stats, équipement, zones
- Inventaire: Recyclage individuel et en masse
- Guilde: Création, membres, stats
- Événements: Boss mondial avec timer
- Classement: Joueurs et guildes

## What's Been Implemented (April 7, 2026)

### V2 Features ✅
- 6 classes cyberpunk avec stats uniques
- Interface 100% français
- Sélection classe directe au clic
- 8 zones de difficulté croissante
- 7 raretés d'items (Rebut → Mythique)
- 15 affixes possibles sur les items
- Combat côté client avec sync serveur
- Système de recyclage (individuel + masse)
- 4 événements mondiaux rotatifs
- Ressources passives (Data Shards, Crypto Bits, Net Packets)
- Système de prestige (niveau 100)
- Guildes avec logs d'activité

## Test Credentials
- Email: operateur@nexus.fr / Password: nexus123 (BREACHER)
- Email: test@nexus.com / Password: test123

## Test Results
- Backend: 88.5% (23/26 tests)
- Frontend: 100% (tous les tests passent)

## Prioritized Backlog

### P1 (Prochaine Phase)
- Arbre de talents avec talent_pts
- Crafting d'items avec ressources
- Chat de guilde
- Quêtes journalières

### P2 (Moyen terme)
- PvP arena
- Pet/companion
- Enchantments
- Auction house

### P3 (Long terme)
- Sons et musique
- Animations de combat
- Mode sombre/clair
- Mobile PWA
