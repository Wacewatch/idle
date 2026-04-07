from dotenv import load_dotenv
from pathlib import Path

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

from fastapi import FastAPI, APIRouter, HTTPException, Request, Response, Depends
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
from bson import ObjectId
import os
import logging
import bcrypt
import jwt
import secrets
import random
import math
from pydantic import BaseModel, EmailStr
from typing import Optional, Dict
from datetime import datetime, timezone, timedelta
from contextlib import asynccontextmanager

mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

JWT_SECRET = os.environ.get("JWT_SECRET", secrets.token_hex(32))
JWT_ALGORITHM = "HS256"

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ==================== CONSTANTES ====================

CLASSES = {
    "BRISEUR": {"name": "Briseur", "desc": "Attaque brute et critiques dévastateurs", "icon": "⚔", 
                "stats": {"atk": 22, "def": 6, "hp": 220, "spd": 1.0, "crit": 18, "crit_dmg": 180}},
    "GARDIEN": {"name": "Gardien", "desc": "Tank ultime avec régénération", "icon": "🛡",
                "stats": {"atk": 8, "def": 25, "hp": 400, "spd": 0.7, "crit": 5, "crit_dmg": 120, "regen": 12, "barriere": 60}},
    "FANTOME": {"name": "Fantôme", "desc": "Assassin furtif, évasion et critiques", "icon": "👁",
                "stats": {"atk": 16, "def": 4, "hp": 150, "spd": 1.6, "crit": 28, "crit_dmg": 240, "evasion": 30}},
    "CHIFFREUR": {"name": "Chiffreur", "desc": "Bonus XP et crédits massifs", "icon": "∑",
                  "stats": {"atk": 10, "def": 10, "hp": 240, "spd": 1.0, "crit": 8, "crit_dmg": 150, "bonus_xp": 35, "bonus_cr": 35}},
    "COUREUR": {"name": "Coureur", "desc": "Équilibré avec bonus drop", "icon": "⚡",
                "stats": {"atk": 16, "def": 12, "hp": 260, "spd": 1.3, "crit": 14, "crit_dmg": 165, "taux_drop": 25}},
    "ARCHITECTE": {"name": "Architecte", "desc": "Vol de vie et épines", "icon": "🏗",
                   "stats": {"atk": 13, "def": 16, "hp": 300, "spd": 0.85, "crit": 10, "crit_dmg": 150, "vol_vie": 12, "epines": 25}},
}

SLOTS = {
    "charge": {"name": "Charge Utile", "icon": "◆", "stat_base": "atk"},
    "parefeu": {"name": "Pare-feu", "icon": "◈", "stat_base": "def"},
    "analyseur": {"name": "Analyseur", "icon": "◉", "stat_base": "crit"},
    "coque": {"name": "Coque", "icon": "⬡", "stat_base": "hp"},
    "pilote": {"name": "Pilote", "icon": "⚙", "stat_base": "spd"},
    "routeur": {"name": "Routeur", "icon": "◎", "stat_base": "pen"},
    "daemon": {"name": "Daemon", "icon": "❋", "stat_base": "regen"},
    "noyau": {"name": "Noyau", "icon": "✦", "stat_base": "crit_dmg"},
}

ZONES = [
    {"id": 0, "name": "Serveur PME", "tier": 1, "hp_base": 100, "xp": 15, "cr": 10, "bonus_rarete": 1.0, "bonus_cr": 1.0},
    {"id": 1, "name": "Réseau Commercial", "tier": 1, "hp_base": 400, "xp": 50, "cr": 40, "bonus_rarete": 1.1, "bonus_cr": 1.15},
    {"id": 2, "name": "Réseau Corporatif", "tier": 2, "hp_base": 1800, "xp": 180, "cr": 150, "bonus_rarete": 1.25, "bonus_cr": 1.3},
    {"id": 3, "name": "Datacenter", "tier": 2, "hp_base": 7500, "xp": 650, "cr": 550, "bonus_rarete": 1.45, "bonus_cr": 1.5},
    {"id": 4, "name": "Réseau Militaire", "tier": 3, "hp_base": 32000, "xp": 2500, "cr": 2100, "bonus_rarete": 1.7, "bonus_cr": 1.75},
    {"id": 5, "name": "Orbite Satellite", "tier": 3, "hp_base": 135000, "xp": 9000, "cr": 7500, "bonus_rarete": 2.0, "bonus_cr": 2.1},
    {"id": 6, "name": "IA Centrale", "tier": 4, "hp_base": 550000, "xp": 35000, "cr": 30000, "bonus_rarete": 2.5, "bonus_cr": 2.6},
    {"id": 7, "name": "Vide Numérique", "tier": 4, "hp_base": 2200000, "xp": 120000, "cr": 100000, "bonus_rarete": 3.2, "bonus_cr": 3.5, "infinite": True},
]

RARETES = {
    "REBUT": {"name": "Rebut", "color": "#556070", "poids": 42, "affixes": 0, "mult": 0.5, "tier_max": 3},
    "COMMUN": {"name": "Commun", "color": "#9aaabb", "poids": 32, "affixes": 1, "mult": 1.0, "tier_max": 5},
    "PEU_COMMUN": {"name": "Peu Commun", "color": "#4caf6e", "poids": 16, "affixes": 2, "mult": 1.5, "tier_max": 7},
    "RARE": {"name": "Rare", "color": "#3d8bff", "poids": 7, "affixes": 3, "mult": 2.2, "tier_max": 9},
    "EPIQUE": {"name": "Épique", "color": "#b44fff", "poids": 2.3, "affixes": 4, "mult": 3.5, "tier_max": 10},
    "LEGENDAIRE": {"name": "Légendaire", "color": "#ff9500", "poids": 0.6, "affixes": 5, "mult": 5.5, "tier_max": 10},
    "MYTHIQUE": {"name": "Mythique", "color": "#ff2d55", "poids": 0.1, "affixes": 6, "mult": 9.0, "tier_max": 10},
}

PREFIXES = ["Immortel", "Cataclysmique", "Dévastateur", "Spectral", "Quantique", "Abyssal", "Terminal", 
            "Fantomatique", "Renforcé", "Guidé", "Aligné", "Brutal", "Ravageur", "Citadelle", "Fortifié", 
            "Précis", "Véloce", "Pointu", "Gardé", "Sightèd", "Ciblé"]
SUFFIXES = ["de Vélocité", "de Létalité", "de Force", "de Corruption", "de Précision", "de Ciblage", 
            "de Ponction", "d'Oblitération", "de Non-Détection", "de Pointes", "du Titan", "de Pénétration", 
            "de Santé", "du Vide", "de Singularité", "des Ombres", "de Mortalité"]

AFFIXES = [
    {"id": "atk", "name": "Dégâts d'Attaque", "fmt": "%", "tiers": [2, 4, 7, 10, 14, 18, 23, 29, 36, 45]},
    {"id": "def", "name": "Défense", "fmt": "%", "tiers": [2, 4, 7, 10, 14, 18, 23, 29, 36, 45]},
    {"id": "hp", "name": "PV Max", "fmt": "flat", "tiers": [20, 45, 80, 130, 200, 290, 400, 540, 720, 950]},
    {"id": "spd", "name": "Vitesse ATK", "fmt": "%", "tiers": [1, 2, 4, 6, 8, 11, 14, 18, 23, 30]},
    {"id": "crit", "name": "Chance Critique", "fmt": "%", "tiers": [1, 2, 4, 5, 7, 10, 13, 16, 20, 25]},
    {"id": "crit_dmg", "name": "Dégâts Critiques", "fmt": "%", "tiers": [6, 12, 20, 30, 42, 56, 72, 90, 112, 140]},
    {"id": "pen", "name": "Pénétration", "fmt": "%", "tiers": [1, 3, 5, 7, 10, 13, 17, 22, 28, 35]},
    {"id": "evasion", "name": "Évasion", "fmt": "%", "tiers": [1, 2, 4, 6, 8, 11, 14, 18, 23, 30]},
    {"id": "vol_vie", "name": "Vol de Vie", "fmt": "%", "tiers": [0.5, 1, 2, 3, 4, 5.5, 7, 9, 11, 14]},
    {"id": "regen", "name": "Régénération", "fmt": "flat", "tiers": [1, 3, 6, 10, 16, 24, 35, 50, 70, 100]},
    {"id": "barriere", "name": "Barrière", "fmt": "flat", "tiers": [8, 20, 40, 70, 115, 175, 255, 360, 500, 700]},
    {"id": "epines", "name": "Épines", "fmt": "flat", "tiers": [3, 8, 18, 35, 60, 100, 160, 250, 380, 550]},
    {"id": "bonus_xp", "name": "Bonus XP", "fmt": "%", "tiers": [1, 3, 5, 8, 12, 17, 23, 30, 38, 50]},
    {"id": "bonus_cr", "name": "Bonus Crédits", "fmt": "%", "tiers": [1, 3, 5, 8, 12, 17, 23, 30, 38, 50]},
    {"id": "taux_drop", "name": "Taux de Drop", "fmt": "%", "tiers": [0.5, 1, 2, 3, 5, 7, 10, 14, 19, 25]},
]

# Activités de farming
ACTIVITES = {
    "code": {"name": "Codage", "desc": "Écriture de snippets", "ressource": "snippets", "base_rate": 1.0, "xp_mult": 1.0},
    "compute": {"name": "Calcul", "desc": "Traitement CPU", "ressource": "cycles", "base_rate": 0.8, "xp_mult": 0.85},
    "mine": {"name": "Minage", "desc": "Extraction hashes", "ressource": "hashes", "base_rate": 0.6, "xp_mult": 0.7},
    "sniff": {"name": "Sniff", "desc": "Capture packets", "ressource": "packets", "base_rate": 0.4, "xp_mult": 0.55},
}

# Succès/Achievements - avec tiers et récompenses
SUCCES = {
    "combat": {
        "name": "Combat", "succes": [
            {"id": "kills", "name": "Intrusions", "desc": "Réussir des intrusions", "tiers": [100, 500, 2500, 10000, 50000, 100000], "stat": "kills", "recompense_chips": [50, 150, 500, 2000, 8000, 25000]},
            {"id": "boss_kills", "name": "Tueur de Boss", "desc": "Vaincre des boss", "tiers": [5, 25, 100, 500, 2000], "stat": "boss_kills", "recompense_chips": [100, 400, 1500, 5000, 20000]},
            {"id": "damage_total", "name": "Destructeur", "desc": "Infliger des dégâts", "tiers": [100000, 1000000, 50000000, 500000000, 5000000000], "stat": "damage_total", "recompense_chips": [50, 200, 1000, 5000, 25000]},
            {"id": "streak_max", "name": "Séries", "desc": "Meilleure série de kills", "tiers": [10, 50, 200, 1000], "stat": "streak", "recompense_chips": [100, 500, 2000, 10000]},
        ]
    },
    "collecte": {
        "name": "Collecte", "succes": [
            {"id": "snippets", "name": "Codeur", "desc": "Collecter des snippets", "tiers": [500, 5000, 50000, 500000, 5000000], "stat": "snippets", "recompense_chips": [30, 150, 800, 4000, 20000]},
            {"id": "cycles", "name": "Calculateur", "desc": "Collecter des cycles", "tiers": [500, 5000, 50000, 500000, 5000000], "stat": "cycles", "recompense_chips": [30, 150, 800, 4000, 20000]},
            {"id": "hashes", "name": "Mineur", "desc": "Collecter des hashes", "tiers": [500, 5000, 50000, 500000, 5000000], "stat": "hashes", "recompense_chips": [30, 150, 800, 4000, 20000]},
            {"id": "packets", "name": "Sniffeur", "desc": "Collecter des packets", "tiers": [500, 5000, 50000, 500000, 5000000], "stat": "packets", "recompense_chips": [30, 150, 800, 4000, 20000]},
        ]
    },
    "equipement": {
        "name": "Équipement", "succes": [
            {"id": "ameliorations", "name": "Améliorateur", "desc": "Réussir des améliorations", "tiers": [5, 25, 100, 500], "stat": "ameliorations", "recompense_chips": [100, 500, 2000, 10000]},
            {"id": "items_decompiles", "name": "Recycleur", "desc": "Décompiler des items", "tiers": [10, 50, 250, 1000, 5000], "stat": "items_decompiles", "recompense_chips": [30, 150, 800, 4000, 20000]},
        ]
    },
    "economie": {
        "name": "Économie", "succes": [
            {"id": "credits_gagnes", "name": "Capitaliste", "desc": "Gagner des crédits", "tiers": [50000, 500000, 5000000, 50000000, 500000000, 5000000000], "stat": "credits_gagnes", "recompense_chips": [30, 150, 800, 4000, 20000, 100000]},
            {"id": "chips_gagnes", "name": "Chipeur", "desc": "Gagner des chips", "tiers": [500, 5000, 50000, 250000], "stat": "chips_gagnes", "recompense_chips": [50, 250, 1500, 8000]},
        ]
    },
    "progression": {
        "name": "Progression", "succes": [
            {"id": "niveau", "name": "Montée en Puissance", "desc": "Atteindre un niveau", "tiers": [5, 15, 50, 100, 250, 500, 1000], "stat": "niveau", "recompense_chips": [20, 80, 300, 1000, 5000, 15000, 50000]},
            {"id": "prestige", "name": "Renaissance", "desc": "Effectuer des prestiges", "tiers": [1, 3, 5, 10], "stat": "prestige", "recompense_chips": [500, 2000, 8000, 30000]},
        ]
    },
    "contrats": {
        "name": "Contrats", "succes": [
            {"id": "contrats_completes", "name": "Mercenaire", "desc": "Compléter des contrats", "tiers": [5, 25, 100, 500, 2000], "stat": "contrats_completes", "recompense_chips": [50, 250, 1000, 5000, 25000]},
            {"id": "jours_parfaits", "name": "Régulier", "desc": "Jours parfaits (tous contrats)", "tiers": [1, 5, 15, 50, 100], "stat": "jours_parfaits", "recompense_chips": [100, 500, 2000, 10000, 50000]},
        ]
    },
}

# Contrats journaliers - tous basés sur les intrusions
CONTRATS_TEMPLATES = [
    {"type": "kills", "nom": "Élimination Rapide", "desc": "Réussir {objectif} intrusions", "objectifs": [100, 250, 500, 1000], "difficulte": ["RAPIDE", "RAPIDE", "STANDARD", "STANDARD"]},
    {"type": "kills", "nom": "Assaut Massif", "desc": "Réussir {objectif} intrusions", "objectifs": [300, 600, 1200, 2500], "difficulte": ["STANDARD", "ÉTENDU", "ÉTENDU", "MARATHON"]},
    {"type": "kills", "nom": "Frappe Chirurgicale", "desc": "Réussir {objectif} intrusions", "objectifs": [150, 350, 700, 1500], "difficulte": ["RAPIDE", "STANDARD", "ÉTENDU", "MARATHON"]},
    {"type": "kills", "nom": "Opération Fantôme", "desc": "Réussir {objectif} intrusions", "objectifs": [200, 450, 900, 2000], "difficulte": ["RAPIDE", "STANDARD", "ÉTENDU", "MARATHON"]},
    {"type": "kills", "nom": "Blitz Réseau", "desc": "Réussir {objectif} intrusions", "objectifs": [80, 200, 400, 800], "difficulte": ["RAPIDE", "RAPIDE", "STANDARD", "ÉTENDU"]},
    {"type": "kills", "nom": "Protocole Rouge", "desc": "Réussir {objectif} intrusions", "objectifs": [500, 1000, 2000, 5000], "difficulte": ["STANDARD", "ÉTENDU", "MARATHON", "MARATHON"]},
]

# Hardware Shop modules
HARDWARE_MODULES = {
    "ressources": {
        "nom": "RESSOURCES",
        "modules": {
            "multi_snippets": {"nom": "Compilateur", "desc": "Multi Snippets", "effet": "+{val}% Snippets/min", "base": 5.0, "par_niv": 5.0, "cout_type": "mixte"},
            "multi_cycles": {"nom": "Processeur", "desc": "Multi Cycles", "effet": "+{val}% Cycles/min", "base": 5.0, "par_niv": 5.0, "cout_type": "mixte"},
            "multi_hashes": {"nom": "GPU", "desc": "Multi Hashes", "effet": "+{val}% Hashes/min", "base": 5.0, "par_niv": 5.0, "cout_type": "mixte"},
            "multi_packets": {"nom": "Carte Réseau", "desc": "Multi Packets", "effet": "+{val}% Packets/min", "base": 5.0, "par_niv": 5.0, "cout_type": "mixte"},
        }
    },
    "combat": {
        "nom": "COMBAT",
        "modules": {
            "scanner": {"nom": "Scan Vulnérabilité", "desc": "Chance Critique", "effet": "+{val}% Chance Crit", "base": 0.1, "par_niv": 0.1, "cout_type": "credits"},
            "buffer": {"nom": "Buffer Overflow", "desc": "Dégâts Critiques", "effet": "+{val}% Dégâts Crit", "base": 0.1, "par_niv": 0.1, "cout_type": "credits"},
            "overclock": {"nom": "Overclock", "desc": "Vitesse Attaque", "effet": "+{val}% Vitesse ATK", "base": 0.1, "par_niv": 0.1, "cout_type": "credits"},
            "tracking": {"nom": "Tracking", "desc": "Précision", "effet": "+{val}% Précision", "base": 0.5, "par_niv": 0.5, "cout_type": "credits"},
            "tor": {"nom": "Noeud Tor", "desc": "Évasion", "effet": "+{val}% Évasion", "base": 0.5, "par_niv": 0.5, "cout_type": "credits"},
            "encryption": {"nom": "Encryption", "desc": "Défense", "effet": "+{val}% Défense", "base": 0.5, "par_niv": 0.5, "cout_type": "credits"},
        }
    },
    "richesse": {
        "nom": "RICHESSE & XP",
        "modules": {
            "alimentation": {"nom": "Alimentation", "desc": "XP Récolte", "effet": "+{val}% XP Récolte", "base": 0.05, "par_niv": 0.05, "cout_type": "mixte"},
            "filtre_loot": {"nom": "Filtre Loot", "desc": "Rareté Items", "effet": "+{val}% Rareté Items", "base": 0.5, "par_niv": 0.5, "cout_type": "mixte"},
            "amplificateur": {"nom": "Amplificateur Drop", "desc": "Taux de Drop", "effet": "+{val}% Taux Drop", "base": 1.0, "par_niv": 0.5, "cout_type": "mixte"},
            "power_supply": {"nom": "Bloc d'Alim", "desc": "XP Récolte", "effet": "x{val} XP Récolte", "base": 1.0, "par_niv": 0.05, "cout_type": "mixte"},
        }
    },
}

EVENTS = [
    {"id": "pare_feu", "name": "PARE-FEU BANCAIRE", "desc": "Le firewall de la banque centrale!", "hp_base": 8000000, "heures": [0, 12]},
    {"id": "ia_hostile", "name": "IA HOSTILE", "desc": "Intelligence artificielle corrompue!", "hp_base": 5000000, "heures": [6, 18]},
    {"id": "virus_q", "name": "VIRUS QUANTIQUE", "desc": "Virus d'origine inconnue!", "hp_base": 6500000, "heures": [3, 15]},
    {"id": "sentinelle", "name": "SENTINELLE NEXUS", "desc": "Gardienne du Nexus central!", "hp_base": 10000000, "heures": [9, 21]},
]

ENEMY_NAMES = ["Bot", "Drone", "Sentinelle", "Gardien", "Agent", "Exécuteur", "Chasseur", "Faucheur", "Titan", "Suzerain"]
ENEMY_PREFIXES = ["Volatile", "Chiffré", "Blindé", "Explosif", "Silencieux", "Fortifié", "Miroir", "Rogue", "Corrompu", "Élite"]

# ==================== HELPERS ====================

def hash_password(p): return bcrypt.hashpw(p.encode(), bcrypt.gensalt()).decode()
def verify_password(p, h): return bcrypt.checkpw(p.encode(), h.encode())
def create_token(uid, email):
    return jwt.encode({"sub": uid, "email": email, "exp": datetime.now(timezone.utc) + timedelta(hours=24), "type": "access"}, JWT_SECRET, JWT_ALGORITHM)

async def get_user(request: Request):
    token = request.cookies.get("access_token") or (request.headers.get("Authorization", "")[7:] if request.headers.get("Authorization", "").startswith("Bearer ") else None)
    if not token: raise HTTPException(401, "Non connecté")
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        user = await db.users.find_one({"_id": ObjectId(payload["sub"])})
        if not user: raise HTTPException(401, "Utilisateur non trouvé")
        return {**user, "_id": str(user["_id"])}
    except: raise HTTPException(401, "Token invalide")

def xp_niveau(n): return int(1000 * (n ** 1.4))
def xp_activite(n): return int(100 * (n ** 1.25))

def generer_item(niveau, zone_id=0, boss=False, event=False):
    roll = random.random() * 100 * (0.25 if boss else 1) * (0.1 if event else 1)
    cumul, rarete_key = 0, "COMMUN"
    for k, r in RARETES.items():
        cumul += r["poids"]
        if roll <= cumul: rarete_key = k; break
    
    rarete = RARETES[rarete_key]
    slot_key = random.choice(list(SLOTS.keys()))
    slot = SLOTS[slot_key]
    zone = ZONES[min(zone_id, len(ZONES)-1)]
    
    ilvl = max(1, niveau + zone_id * 5 + random.randint(-10, 40))
    ratio = round(1.0 + random.random() * 0.6, 2)
    stabilite = random.randint(0, 30)
    
    af_data = next((a for a in AFFIXES if a["id"] == slot["stat_base"]), AFFIXES[0])
    tier_imp = min(rarete["tier_max"], max(1, int(ilvl / 60) + random.randint(1, 4)))
    val_imp = af_data["tiers"][min(tier_imp-1, 9)] * rarete["mult"]
    
    affixes = []
    pool = AFFIXES.copy()
    random.shuffle(pool)
    for i in range(rarete["affixes"]):
        if i >= len(pool): break
        af = pool[i]
        tier = min(rarete["tier_max"], max(1, int(ilvl / 80) + random.randint(1, 5)))
        val = af["tiers"][min(tier-1, 9)] * (0.75 + random.random() * 0.5)
        affixes.append({"id": af["id"], "name": af["name"], "tier": tier, "valeur": round(val, 2), "fmt": af["fmt"], "verrouille": False})
    
    niv_req = max(1, min(niveau, int(ilvl * 0.75)))
    return {
        "id": secrets.token_hex(8), "nom": f"{random.choice(PREFIXES)} {slot['name']} {random.choice(SUFFIXES)}",
        "slot": slot_key, "slot_nom": slot["name"], "slot_icon": slot["icon"],
        "rarete": rarete_key, "rarete_nom": rarete["name"], "rarete_color": rarete["color"],
        "ilvl": ilvl, "ratio": ratio, "niveau_requis": niv_req, "stabilite": stabilite, "stabilite_max": 30,
        "stat_implicite": {"id": slot["stat_base"], "name": af_data["name"], "valeur": round(val_imp, 2), "fmt": af_data["fmt"]},
        "affixes": affixes, "ameliorations": 0, "amelio_max": 5 + (2 if rarete_key in ["LEGENDAIRE", "MYTHIQUE"] else 0),
        "boss_drop": boss, "event_drop": event, "cree_le": datetime.now(timezone.utc).isoformat()
    }

def calculer_stats(j):
    cls = CLASSES.get(j.get("classe", "BRISEUR"), CLASSES["BRISEUR"])
    stats = cls["stats"].copy()
    niveau, prestige = j.get("niveau", 1), j.get("prestige", 0)
    mult_p = 1 + prestige * 0.2
    
    # Bonus guilde
    guilde = j.get("guilde_boosts", {})
    mult_guilde = {k: 1 + guilde.get(k, 0) / 100 for k in ["atk", "def", "hp", "xp", "cr", "ressources"]}
    
    stats["atk"] = (stats.get("atk", 10) + niveau * 2.5) * mult_p * mult_guilde.get("atk", 1)
    stats["def"] = (stats.get("def", 5) + niveau * 1.2) * mult_p * mult_guilde.get("def", 1)
    stats["hp"] = (stats.get("hp", 200) + niveau * 30) * mult_p * mult_guilde.get("hp", 1)
    stats["hp_max"] = stats["hp"]
    
    for s in ["spd", "crit", "crit_dmg", "evasion", "vol_vie", "epines", "regen", "taux_drop", "bonus_xp", "bonus_cr", "pen", "barriere"]:
        if s not in stats: stats[s] = 0
    
    # Équipement
    for slot, item in j.get("equipement", {}).items():
        if item:
            imp = item.get("stat_implicite", {})
            if imp.get("id") in stats: stats[imp["id"]] += imp.get("valeur", 0)
            for af in item.get("affixes", []):
                if af["id"] in stats: stats[af["id"]] += af["valeur"]
    
    # Boosts guilde
    stats["bonus_xp"] = (stats.get("bonus_xp", 0) + guilde.get("xp", 0))
    stats["bonus_cr"] = (stats.get("bonus_cr", 0) + guilde.get("cr", 0))
    
    for k in stats:
        if isinstance(stats[k], float): stats[k] = round(stats[k], 2)
    return stats

def generer_contrats_journaliers():
    """Génère 6 contrats du jour - tous basés sur les intrusions"""
    contrats = []
    templates = CONTRATS_TEMPLATES.copy()
    random.shuffle(templates)
    
    for i, t in enumerate(templates[:6]):
        diff = random.randint(0, 3)
        obj = t["objectifs"][diff]
        diff_name = t["difficulte"][diff]
        mult = diff + 1
        
        contrats.append({
            "id": f"contrat_{i}_{secrets.token_hex(4)}",
            "type": t["type"],
            "nom": t["nom"],
            "desc": t["desc"].format(objectif=obj),
            "objectif": obj,
            "progres": 0,
            "difficulte": diff_name,
            "recompenses": {
                "credits": int(50000 * mult * (1 + diff * 0.5)),
                "chips": int(500 * mult * (1 + diff * 0.3)),
                "hackcoin": diff + 1
            },
            "complete": False,
            "reclame": False
        })
    return contrats

def cout_hardware(niveau):
    """Calcule le coût d'upgrade hardware"""
    base_chips = 500
    base_credits = 50000
    base_snippets = 5000
    scale = 1.12
    return {
        "chips": int(base_chips * (scale ** niveau)),
        "credits": int(base_credits * (scale ** niveau)),
        "snippets": int(base_snippets * (scale ** niveau)),
        "cycles": int(base_snippets * 0.8 * (scale ** niveau)),
        "hashes": int(base_snippets * 0.6 * (scale ** niveau)),
        "packets": int(base_snippets * 0.4 * (scale ** niveau)),
    }

# ==================== PYDANTIC MODELS ====================

class RegisterInput(BaseModel):
    email: EmailStr
    password: str
    username: str

class LoginInput(BaseModel):
    email: EmailStr
    password: str

class CreateInput(BaseModel):
    classe: str

class EquipInput(BaseModel):
    item_id: str

class AmeliorerInput(BaseModel):
    item_id: str
    slots_verrouilles: list = []

class SyncInput(BaseModel):
    kills: int = 0
    damage: int = 0
    boss: bool = False
    streak: int = 0

class ActiviteInput(BaseModel):
    activite: str
    duree_secondes: int = 0

class AttaqueEventInput(BaseModel):
    event_id: str
    damage: int

class GuildInput(BaseModel):
    nom: str
    description: str = ""

# ==================== APP ====================

@asynccontextmanager
async def lifespan(app: FastAPI):
    await db.users.create_index("email", unique=True)
    await db.joueurs.create_index("user_id", unique=True)
    await db.guildes.create_index("nom", unique=True)
    logger.info("Index créés")
    yield
    client.close()

app = FastAPI(lifespan=lifespan)
api = APIRouter(prefix="/api")

# ==================== AUTH ====================

@api.post("/auth/register")
async def register(inp: RegisterInput, response: Response):
    email = inp.email.lower()
    if await db.users.find_one({"email": email}): raise HTTPException(400, "Email déjà enregistré")
    result = await db.users.insert_one({"email": email, "username": inp.username, "password_hash": hash_password(inp.password), "cree_le": datetime.now(timezone.utc).isoformat()})
    uid = str(result.inserted_id)
    response.set_cookie("access_token", create_token(uid, email), httponly=True, samesite="lax", max_age=86400, path="/")
    return {"id": uid, "email": email, "username": inp.username}

@api.post("/auth/login")
async def login(inp: LoginInput, response: Response):
    email = inp.email.lower()
    user = await db.users.find_one({"email": email})
    if not user or not verify_password(inp.password, user["password_hash"]): raise HTTPException(401, "Identifiants incorrects")
    uid = str(user["_id"])
    response.set_cookie("access_token", create_token(uid, email), httponly=True, samesite="lax", max_age=86400, path="/")
    return {"id": uid, "email": email, "username": user.get("username", "")}

@api.post("/auth/logout")
async def logout(response: Response):
    response.delete_cookie("access_token", path="/")
    return {"ok": True}

@api.get("/auth/me")
async def me(user: dict = Depends(get_user)):
    return {"id": user["_id"], "email": user["email"], "username": user.get("username", "")}

# ==================== JOUEUR ====================

@api.get("/joueur")
async def get_joueur(user: dict = Depends(get_user)):
    j = await db.joueurs.find_one({"user_id": user["_id"]}, {"_id": 0})
    if not j: return {"existe": False}
    
    # Migration: fix old activity keys
    acts = j.get("activites", {})
    key_map = {"codage": "code", "calcul": "compute", "minage": "mine"}
    migrated = False
    for old_key, new_key in key_map.items():
        if old_key in acts:
            if new_key not in acts:
                acts[new_key] = acts[old_key]
            del acts[old_key]
            migrated = True
    # Ensure all 4 activities exist
    for k in ACTIVITES.keys():
        if k not in acts:
            acts[k] = {"niveau": 1, "xp": 0, "xp_prochain": xp_activite(2), "active": False, "dernier_tick": None}
            migrated = True
    # Remove any extra keys that aren't valid
    valid_keys = set(ACTIVITES.keys())
    extra = [k for k in acts if k not in valid_keys]
    for k in extra:
        del acts[k]
        migrated = True
    if migrated:
        await db.joueurs.update_one({"user_id": user["_id"]}, {"$set": {"activites": acts}})
        j["activites"] = acts
    
    # Migration: ensure new fields exist
    updates = {}
    if "contrat_actif" not in j: updates["contrat_actif"] = None
    if "hardware" not in j: updates["hardware"] = {}
    if "logs" not in j: updates["logs"] = []
    if "guilde_taxes" not in j: updates["guilde_taxes"] = {}
    if "guilde_boosts" not in j: updates["guilde_boosts"] = {}
    if "ressources" not in j: updates["ressources"] = {"snippets": 0, "cycles": 0, "hashes": 0, "packets": 0}
    if "statistiques" not in j: updates["statistiques"] = {"credits_gagnes": 0, "chips_gagnes": 0, "items_decompiles": 0, "ameliorations": 0, "contrats_completes": 0, "jours_parfaits": 0}
    if updates:
        await db.joueurs.update_one({"user_id": user["_id"]}, {"$set": updates})
        j.update(updates)
    
    # Vérifier reset contrats journaliers
    aujourdhui = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    if j.get("contrats_date") != aujourdhui:
        contrats = generer_contrats_journaliers()
        await db.joueurs.update_one({"user_id": user["_id"]}, {"$set": {"contrats": contrats, "contrats_date": aujourdhui, "contrat_actif": None}})
        j["contrats"] = contrats
        j["contrats_date"] = aujourdhui
        j["contrat_actif"] = None
    
    j["stats"] = calculer_stats(j)
    return {"existe": True, "joueur": j}

@api.post("/joueur/creer")
async def creer_joueur(inp: CreateInput, user: dict = Depends(get_user)):
    if await db.joueurs.find_one({"user_id": user["_id"]}): raise HTTPException(400, "Personnage existant")
    if inp.classe not in CLASSES: raise HTTPException(400, "Classe invalide")
    
    aujourdhui = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    doc = {
        "user_id": user["_id"], "pseudo": user.get("username", "Opérateur"), "classe": inp.classe,
        "niveau": 1, "xp": 0, "xp_prochain": xp_niveau(2), "prestige": 0,
        "credits": 2000, "chips": 50, "hackcoin": 0, "essences": 0,
        "zone_actuelle": 0, "kills": 0, "boss_kills": 0, "damage_total": 0, "streak": 0,
        "inventaire": [], "equipement": {s: None for s in SLOTS.keys()},
        "ressources": {"snippets": 0, "cycles": 0, "hashes": 0, "packets": 0,
                       "stabilisateurs": 0, "optimisation": 0, "prosperite": 0, "expertise": 0,
                       "precision": 0, "damage_res": 0, "survie": 0, "retribution": 0, "dexterite": 0},
        "activites": {k: {"niveau": 1, "xp": 0, "xp_prochain": xp_activite(2), "active": False, "dernier_tick": None} for k in ACTIVITES.keys()},
        "statistiques": {"credits_gagnes": 0, "chips_gagnes": 0, "items_decompiles": 0, "ameliorations": 0, 
                         "contrats_completes": 0, "jours_parfaits": 0, "equip_rare": 0, "equip_epique": 0,
                         "equip_legendaire": 0, "equip_mythique": 0},
        "succes": {},
        "contrats": generer_contrats_journaliers(),
        "contrats_date": aujourdhui,
        "contrat_actif": None,
        "hardware": {},
        "logs": [],
        "guilde_id": None, "guilde_boosts": {}, "guilde_taxes": {},
        "cree_le": datetime.now(timezone.utc).isoformat()
    }
    await db.joueurs.insert_one(doc)
    
    item = generer_item(1, 0)
    await db.joueurs.update_one({"user_id": user["_id"]}, {"$push": {"inventaire": item}})
    doc["inventaire"] = [item]
    doc["stats"] = calculer_stats(doc)
    return {"ok": True, "joueur": {k: v for k, v in doc.items() if k != "_id"}}

@api.post("/joueur/sync-combat")
async def sync_combat(inp: SyncInput, user: dict = Depends(get_user)):
    j = await db.joueurs.find_one({"user_id": user["_id"]})
    if not j: raise HTTPException(404, "Joueur non trouvé")
    
    stats = calculer_stats(j)
    zone = ZONES[min(j["zone_actuelle"], len(ZONES)-1)]
    zone_tier = min(j["zone_actuelle"] + 1, 8)
    
    kills, dmg = min(inp.kills, 20000), min(inp.damage, 99999999999)
    
    # Taxes guilde
    taxe_cr = j.get("guilde_taxes", {}).get("credits", 0) / 100
    taxe_xp = j.get("guilde_taxes", {}).get("xp", 0) / 100
    
    # Hardware bonuses
    hw = j.get("hardware", {})
    hw_xp_mult = 1 + hw.get("alimentation", {}).get("niveau", 0) * 0.05
    hw_rarity_mult = 1 + hw.get("filtre_loot", {}).get("niveau", 0) * 0.005
    hw_drop_mult = 1 + hw.get("amplificateur", {}).get("niveau", 0) * 0.01
    hw_crit_chance = hw.get("scanner", {}).get("niveau", 0) * 0.001
    hw_crit_dmg = hw.get("buffer", {}).get("niveau", 0) * 0.001
    hw_atk_speed = hw.get("overclock", {}).get("niveau", 0) * 0.001
    hw_accuracy = hw.get("tracking", {}).get("niveau", 0) * 0.005
    hw_evasion = hw.get("tor", {}).get("niveau", 0) * 0.005
    hw_defense = hw.get("encryption", {}).get("niveau", 0) * 0.005
    # Resource multipliers from hardware
    hw_multi_snippets = 1 + hw.get("multi_snippets", {}).get("niveau", 0) * 0.05
    hw_multi_cycles = 1 + hw.get("multi_cycles", {}).get("niveau", 0) * 0.05
    hw_multi_hashes = 1 + hw.get("multi_hashes", {}).get("niveau", 0) * 0.05
    hw_multi_packets = 1 + hw.get("multi_packets", {}).get("niveau", 0) * 0.05
    
    mult_xp = (1 + stats.get("bonus_xp", 0) / 100) * (1 - taxe_xp) * hw_xp_mult
    mult_cr = (1 + stats.get("bonus_cr", 0) / 100) * zone.get("bonus_cr", 1) * (1 - taxe_cr)
    mult_boss = 20 if inp.boss else 1
    
    xp_gain = int(zone["xp"] * max(1, kills) * mult_xp * mult_boss)
    cr_gain = int(zone["cr"] * max(1, kills) * mult_cr * mult_boss)
    chips_gain = kills // 8 + (kills // 3 if inp.boss else 0)
    
    # Ressources gagnées en combat (avec multiplicateurs hardware)
    res_snippets = int(kills * zone_tier * 2 * hw_multi_snippets + (kills * 5 if inp.boss else 0))
    res_cycles = int(kills * max(1, zone_tier - 1) * 2 * hw_multi_cycles + (kills * 3 if inp.boss else 0))
    res_hashes = int(kills * zone_tier * hw_multi_hashes + (kills * 4 if inp.boss else 0))
    res_packets = int(kills * max(1, zone_tier - 1) * hw_multi_packets + (kills * 2 if inp.boss else 0))
    
    # Level up
    new_xp, new_niveau, xp_next = j["xp"] + xp_gain, j["niveau"], j["xp_prochain"]
    leveled = False
    while new_xp >= xp_next:
        new_xp -= xp_next
        new_niveau += 1
        xp_next = xp_niveau(new_niveau + 1)
        leveled = True
    
    # Drops - beaucoup plus rare
    drops = []
    chance = (6 + stats.get("taux_drop", 0)) * zone.get("bonus_rarete", 1) * hw_drop_mult
    for _ in range(min(kills + (3 if inp.boss else 0), 150)):
        if len(j.get("inventaire", [])) >= 100: break
        if random.randint(0, 9999) < chance * 1:  # 10x plus rare
            drops.append(generer_item(j["niveau"], j["zone_actuelle"], inp.boss))
            if len(drops) >= 5: break
    
    # Mise à jour contrats - seulement le contrat actif
    contrats = j.get("contrats", [])
    contrat_actif_id = j.get("contrat_actif", None)
    for c in contrats:
        if c.get("id") != contrat_actif_id: continue
        if c.get("reclame") or c.get("complete"): continue
        if c["type"] == "kills":
            c["progres"] = min(c["progres"] + kills, c["objectif"])
            if c["progres"] >= c["objectif"]: c["complete"] = True
    
    # Auto-farming: récolter les activités actives automatiquement
    farm_gains = {"snippets": 0, "cycles": 0, "hashes": 0, "packets": 0}
    farm_xp = 0
    activites = j.get("activites", {})
    resource_map = {"code": "snippets", "compute": "cycles", "mine": "hashes", "sniff": "packets"}
    now = datetime.now(timezone.utc)
    for act_id, act_data in activites.items():
        if not act_data.get("active"): continue
        if act_id not in ACTIVITES: continue
        act_def = ACTIVITES[act_id]
        niv = act_data.get("niveau", 1)
        rate = act_def["base_rate"] * (1 + (niv - 1) * 0.15)
        # Simulate 3 seconds of farming (same as combat tick)
        gain = int(rate * 3 / 60 * 100)  # 3 seconds worth
        res_key = resource_map.get(act_id)
        if res_key:
            farm_gains[res_key] += gain
        # XP for activity
        act_xp = int(gain * act_def["xp_mult"])
        farm_xp += act_xp
        act_data["xp"] = act_data.get("xp", 0) + act_xp
        if act_data["xp"] >= act_data.get("xp_prochain", xp_activite(niv + 1)):
            act_data["xp"] -= act_data["xp_prochain"]
            act_data["niveau"] = niv + 1
            act_data["xp_prochain"] = xp_activite(niv + 2)
    
    update = {
        "$set": {"xp": new_xp, "niveau": new_niveau, "xp_prochain": xp_next, 
                 "streak": max(inp.streak, j.get("streak", 0)), "contrats": contrats,
                 "activites": activites},
        "$inc": {"kills": kills, "damage_total": dmg, "credits": cr_gain, "chips": chips_gain,
                 "statistiques.credits_gagnes": cr_gain, "statistiques.chips_gagnes": chips_gain,
                 "ressources.snippets": res_snippets + farm_gains["snippets"],
                 "ressources.cycles": res_cycles + farm_gains["cycles"],
                 "ressources.hashes": res_hashes + farm_gains["hashes"],
                 "ressources.packets": res_packets + farm_gains["packets"]}
    }
    if inp.boss: update["$inc"]["boss_kills"] = 1
    if drops: update["$push"] = {"inventaire": {"$each": drops}}
    
    await db.joueurs.update_one({"user_id": user["_id"]}, update)
    
    # Contribution guilde + trésorerie
    if j.get("guilde_id"):
        taxe_amount = int(cr_gain * taxe_cr)
        await db.guildes.update_one({"id": j["guilde_id"]}, {
            "$inc": {"damage_total": dmg, "kills_total": kills, "tresorerie": taxe_amount, "xp": kills // 10}
        })
    
    return {"ok": True, "xp_gain": xp_gain, "cr_gain": cr_gain, "chips_gain": chips_gain,
            "res_snippets": res_snippets, "res_cycles": res_cycles, "res_hashes": res_hashes, "res_packets": res_packets,
            "niveau_up": new_niveau if leveled else None, "drops": drops}

@api.post("/joueur/changer-zone")
async def changer_zone(zone_id: int, user: dict = Depends(get_user)):
    if zone_id < 0 or zone_id >= len(ZONES): raise HTTPException(400, "Zone invalide")
    await db.joueurs.update_one({"user_id": user["_id"]}, {"$set": {"zone_actuelle": zone_id, "streak": 0}})
    return {"ok": True, "zone": ZONES[zone_id]}

@api.post("/joueur/equiper")
async def equiper(inp: EquipInput, user: dict = Depends(get_user)):
    j = await db.joueurs.find_one({"user_id": user["_id"]})
    if not j: raise HTTPException(404, "Joueur non trouvé")
    
    item = next((i for i in j.get("inventaire", []) if i["id"] == inp.item_id), None)
    if not item: raise HTTPException(404, "Item non trouvé")
    if item.get("niveau_requis", 1) > j["niveau"]: raise HTTPException(400, f"Niveau {item['niveau_requis']} requis")
    
    slot = item["slot"]
    ancien = j["equipement"].get(slot)
    new_inv = [i for i in j["inventaire"] if i["id"] != inp.item_id]
    if ancien: new_inv.append(ancien)
    
    new_equip = j["equipement"].copy()
    new_equip[slot] = item
    
    # Stats équipement
    stat_update = {}
    rarete_map = {"RARE": "equip_rare", "EPIQUE": "equip_epique", "LEGENDAIRE": "equip_legendaire", "MYTHIQUE": "equip_mythique"}
    if item["rarete"] in rarete_map:
        stat_update[f"statistiques.{rarete_map[item['rarete']]}"] = 1
    
    update = {"$set": {"equipement": new_equip, "inventaire": new_inv}}
    if stat_update: update["$max"] = stat_update
    
    await db.joueurs.update_one({"user_id": user["_id"]}, update)
    return {"ok": True, "equipement": new_equip, "inventaire": new_inv}

@api.post("/joueur/desequiper")
async def desequiper(slot: str, user: dict = Depends(get_user)):
    j = await db.joueurs.find_one({"user_id": user["_id"]})
    if not j: raise HTTPException(404)
    item = j["equipement"].get(slot)
    if not item: raise HTTPException(400, "Slot vide")
    if len(j.get("inventaire", [])) >= 100: raise HTTPException(400, "Inventaire plein")
    
    new_equip = j["equipement"].copy()
    new_equip[slot] = None
    await db.joueurs.update_one({"user_id": user["_id"]}, {"$set": {"equipement": new_equip}, "$push": {"inventaire": item}})
    return {"ok": True}

@api.post("/joueur/ameliorer")
async def ameliorer_item(inp: AmeliorerInput, user: dict = Depends(get_user)):
    """Améliorer un item avec coût et % de réussite"""
    j = await db.joueurs.find_one({"user_id": user["_id"]})
    if not j: raise HTTPException(404, "Joueur non trouvé")
    
    # Trouver l'item (inventaire ou équipé)
    item = None
    in_inventory = False
    for i in j.get("inventaire", []):
        if i["id"] == inp.item_id: item = i; in_inventory = True; break
    if not item:
        for slot, eq in j.get("equipement", {}).items():
            if eq and eq["id"] == inp.item_id: item = eq; break
    
    if not item: raise HTTPException(404, "Item non trouvé")
    
    amelio = item.get("ameliorations", 0)
    amelio_max = item.get("amelio_max", 5)
    if amelio >= amelio_max: raise HTTPException(400, "Améliorations max atteintes")
    
    # Calcul coût et % réussite
    rarete_mult = {"REBUT": 0.5, "COMMUN": 1, "PEU_COMMUN": 2, "RARE": 4, "EPIQUE": 8, "LEGENDAIRE": 20, "MYTHIQUE": 50}
    mult = rarete_mult.get(item["rarete"], 1)
    
    cout_credits = int(10000 * mult * (1 + amelio * 0.5))
    cout_snippets = int(50 * mult * (1 + amelio * 0.3))
    cout_cycles = int(30 * mult * (1 + amelio * 0.3))
    
    # % réussite diminue avec les améliorations
    chance_base = {0: 90, 1: 80, 2: 65, 3: 50, 4: 35, 5: 25, 6: 15}
    chance = chance_base.get(amelio, 10)
    
    # Bonus par rareté
    if item["rarete"] in ["LEGENDAIRE", "MYTHIQUE"]: chance += 10
    
    # Vérifier ressources
    if j["credits"] < cout_credits: raise HTTPException(400, "Crédits insuffisants")
    if j["ressources"].get("snippets", 0) < cout_snippets: raise HTTPException(400, "Snippets insuffisants")
    if j["ressources"].get("cycles", 0) < cout_cycles: raise HTTPException(400, "Cycles insuffisants")
    
    # Consommer ressources
    update = {"$inc": {"credits": -cout_credits, "ressources.snippets": -cout_snippets, "ressources.cycles": -cout_cycles}}
    
    # Tentative d'amélioration
    reussite = random.randint(1, 100) <= chance
    
    if reussite:
        # Améliorer les affixes non verrouillés
        for af in item.get("affixes", []):
            if af["id"] not in inp.slots_verrouilles and not af.get("verrouille"):
                af["valeur"] = round(af["valeur"] * 1.15, 2)
                if af["tier"] < 10: af["tier"] = min(10, af["tier"] + 1)
        
        # Améliorer stat implicite
        item["stat_implicite"]["valeur"] = round(item["stat_implicite"]["valeur"] * 1.12, 2)
        item["ameliorations"] = amelio + 1
        
        # Mise à jour contrat
        contrats = j.get("contrats", [])
        for c in contrats:
            if c["type"] == "amelioration" and not c["complete"]:
                c["progres"] = min(c["progres"] + 1, c["objectif"])
                if c["progres"] >= c["objectif"]: c["complete"] = True
        update["$set"] = {"contrats": contrats}
        update["$inc"]["statistiques.ameliorations"] = 1
    
    # Mettre à jour l'item
    if in_inventory:
        new_inv = [i if i["id"] != inp.item_id else item for i in j["inventaire"]]
        update.setdefault("$set", {})["inventaire"] = new_inv
    else:
        for slot, eq in j["equipement"].items():
            if eq and eq["id"] == inp.item_id:
                update.setdefault("$set", {})[f"equipement.{slot}"] = item
                break
    
    await db.joueurs.update_one({"user_id": user["_id"]}, update)
    
    return {"ok": True, "reussite": reussite, "chance": chance, "item": item,
            "cout": {"credits": cout_credits, "snippets": cout_snippets, "cycles": cout_cycles}}

@api.post("/joueur/decompiler")
async def decompiler(item_id: str, user: dict = Depends(get_user)):
    j = await db.joueurs.find_one({"user_id": user["_id"]})
    if not j: raise HTTPException(404)
    
    item = next((i for i in j.get("inventaire", []) if i["id"] == item_id), None)
    if not item: raise HTTPException(404, "Item non trouvé")
    
    gains = {"REBUT": 8, "COMMUN": 25, "PEU_COMMUN": 80, "RARE": 300, "EPIQUE": 1200, "LEGENDAIRE": 5000, "MYTHIQUE": 25000}
    base = gains.get(item["rarete"], 15)
    cr = base * max(1, item["ilvl"] // 8)
    chips = base // 4
    essences = 1 + (item.get("ameliorations", 0) * 2)
    
    # Ressources bonus
    snippets = random.randint(0, base // 2)
    cycles = random.randint(0, base // 3)
    
    # Mise à jour contrat
    contrats = j.get("contrats", [])
    for c in contrats:
        if c["type"] == "decompilation" and not c["complete"]:
            c["progres"] = min(c["progres"] + 1, c["objectif"])
            if c["progres"] >= c["objectif"]: c["complete"] = True
    
    new_inv = [i for i in j["inventaire"] if i["id"] != item_id]
    await db.joueurs.update_one({"user_id": user["_id"]}, {
        "$set": {"inventaire": new_inv, "contrats": contrats},
        "$inc": {"credits": cr, "chips": chips, "essences": essences,
                 "ressources.snippets": snippets, "ressources.cycles": cycles,
                 "statistiques.items_decompiles": 1}
    })
    return {"ok": True, "credits": cr, "chips": chips, "essences": essences, "snippets": snippets, "cycles": cycles}

@api.post("/joueur/decompiler-masse")
async def decompiler_masse(rarete: str, user: dict = Depends(get_user)):
    j = await db.joueurs.find_one({"user_id": user["_id"]})
    if not j: raise HTTPException(404)
    
    gains = {"REBUT": 8, "COMMUN": 25, "PEU_COMMUN": 80, "RARE": 300, "EPIQUE": 1200, "LEGENDAIRE": 5000, "MYTHIQUE": 25000}
    total_cr, total_chips, total_essences, count = 0, 0, 0, 0
    new_inv = []
    
    for item in j.get("inventaire", []):
        if item["rarete"] == rarete:
            base = gains.get(item["rarete"], 15)
            total_cr += base * max(1, item["ilvl"] // 8)
            total_chips += base // 4
            total_essences += 1 + (item.get("ameliorations", 0) * 2)
            count += 1
        else:
            new_inv.append(item)
    
    await db.joueurs.update_one({"user_id": user["_id"]}, {
        "$set": {"inventaire": new_inv},
        "$inc": {"credits": total_cr, "chips": total_chips, "essences": total_essences,
                 "statistiques.items_decompiles": count}
    })
    return {"ok": True, "count": count, "credits": total_cr, "chips": total_chips, "essences": total_essences}

# ==================== ACTIVITÉS ====================

@api.post("/joueur/activite/toggle")
async def toggle_activite(inp: ActiviteInput, user: dict = Depends(get_user)):
    """Démarrer/arrêter une activité de farming"""
    j = await db.joueurs.find_one({"user_id": user["_id"]})
    if not j: raise HTTPException(404)
    
    if inp.activite not in ACTIVITES: raise HTTPException(400, "Activité invalide")
    
    act = j["activites"].get(inp.activite, {})
    now = datetime.now(timezone.utc)
    
    if act.get("active"):
        # Arrêter et collecter
        dernier = datetime.fromisoformat(act["dernier_tick"]) if act.get("dernier_tick") else now
        duree = (now - dernier).total_seconds()
        
        activite_data = ACTIVITES[inp.activite]
        niveau_act = act.get("niveau", 1)
        rate = activite_data["base_rate"] * (1 + niveau_act * 0.1)
        
        ressources_gagnees = int(duree / 60 * rate * 10)  # Par minute
        xp_gagnees = int(duree / 60 * activite_data["xp_mult"] * 5)
        
        # XP activité
        new_xp = act.get("xp", 0) + xp_gagnees
        new_niveau = act.get("niveau", 1)
        xp_next = act.get("xp_prochain", xp_activite(2))
        
        while new_xp >= xp_next:
            new_xp -= xp_next
            new_niveau += 1
            xp_next = xp_activite(new_niveau + 1)
        
        act["active"] = False
        act["niveau"] = new_niveau
        act["xp"] = new_xp
        act["xp_prochain"] = xp_next
        act["dernier_tick"] = None
        
        # Mise à jour contrat collecte
        contrats = j.get("contrats", [])
        for c in contrats:
            if c["type"] == "collecte" and not c["complete"]:
                c["progres"] = min(c["progres"] + max(1, int(duree / 60)), c["objectif"])
                if c["progres"] >= c["objectif"]: c["complete"] = True
        
        await db.joueurs.update_one({"user_id": user["_id"]}, {
            "$set": {f"activites.{inp.activite}": act, "contrats": contrats},
            "$inc": {f"ressources.{activite_data['ressource']}": ressources_gagnees}
        })
        
        return {"ok": True, "active": False, "ressources_gagnees": ressources_gagnees, 
                "xp_gagnees": xp_gagnees, "niveau": new_niveau}
    else:
        # Démarrer
        act["active"] = True
        act["dernier_tick"] = now.isoformat()
        
        await db.joueurs.update_one({"user_id": user["_id"]}, {"$set": {f"activites.{inp.activite}": act}})
        return {"ok": True, "active": True}

@api.get("/joueur/activite/status")
async def activite_status(user: dict = Depends(get_user)):
    """Obtenir le statut de toutes les activités"""
    j = await db.joueurs.find_one({"user_id": user["_id"]})
    if not j: raise HTTPException(404)
    
    status = {}
    now = datetime.now(timezone.utc)
    
    for act_id, act in j.get("activites", {}).items():
        activite_data = ACTIVITES.get(act_id, {})
        niveau = act.get("niveau", 1)
        rate = activite_data.get("base_rate", 1) * (1 + niveau * 0.1)
        
        pending = 0
        if act.get("active") and act.get("dernier_tick"):
            dernier = datetime.fromisoformat(act["dernier_tick"])
            duree = (now - dernier).total_seconds()
            pending = int(duree / 60 * rate * 10)
        
        status[act_id] = {
            "nom": activite_data.get("name", act_id),
            "desc": activite_data.get("desc", ""),
            "ressource": activite_data.get("ressource", ""),
            "niveau": niveau,
            "xp": act.get("xp", 0),
            "xp_prochain": act.get("xp_prochain", 100),
            "active": act.get("active", False),
            "taux_par_min": round(rate * 10, 1),
            "en_attente": pending
        }
    
    return {"activites": status}

# ==================== CONTRATS ====================

@api.get("/joueur/contrats")
async def get_contrats(user: dict = Depends(get_user)):
    j = await db.joueurs.find_one({"user_id": user["_id"]})
    if not j: raise HTTPException(404)
    
    aujourdhui = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    if j.get("contrats_date") != aujourdhui:
        contrats = generer_contrats_journaliers()
        await db.joueurs.update_one({"user_id": user["_id"]}, {"$set": {"contrats": contrats, "contrats_date": aujourdhui, "contrat_actif": None}})
        return {"contrats": contrats, "date": aujourdhui, "contrat_actif": None, "bonus_clear": 6}
    
    return {"contrats": j.get("contrats", []), "date": j.get("contrats_date"), "contrat_actif": j.get("contrat_actif"), "bonus_clear": 6}

@api.post("/joueur/contrats/activer")
async def activer_contrat(contrat_id: str, user: dict = Depends(get_user)):
    j = await db.joueurs.find_one({"user_id": user["_id"]})
    if not j: raise HTTPException(404)
    
    contrats = j.get("contrats", [])
    contrat = next((c for c in contrats if c["id"] == contrat_id), None)
    if not contrat: raise HTTPException(404, "Contrat non trouvé")
    if contrat.get("reclame"): raise HTTPException(400, "Contrat déjà réclamé")
    
    await db.joueurs.update_one({"user_id": user["_id"]}, {"$set": {"contrat_actif": contrat_id}})
    return {"ok": True, "contrat_actif": contrat_id}

@api.post("/joueur/contrats/reclamer")
async def reclamer_contrat(contrat_id: str, user: dict = Depends(get_user)):
    j = await db.joueurs.find_one({"user_id": user["_id"]})
    if not j: raise HTTPException(404)
    
    contrats = j.get("contrats", [])
    contrat = next((c for c in contrats if c["id"] == contrat_id), None)
    if not contrat: raise HTTPException(404, "Contrat non trouvé")
    if not contrat["complete"]: raise HTTPException(400, "Contrat non complété")
    if contrat["reclame"]: raise HTTPException(400, "Déjà réclamé")
    
    contrat["reclame"] = True
    recompenses = contrat["recompenses"]
    
    tous_completes = all(c.get("reclame") for c in contrats)
    bonus_clear = 0
    
    update = {
        "$set": {"contrats": contrats},
        "$inc": {"credits": recompenses["credits"], "chips": recompenses["chips"], 
                 "hackcoin": recompenses["hackcoin"], "statistiques.contrats_completes": 1}
    }
    if tous_completes:
        bonus_clear = 6
        update["$inc"]["hackcoin"] = recompenses["hackcoin"] + bonus_clear
        update["$inc"]["statistiques.jours_parfaits"] = 1
    
    await db.joueurs.update_one({"user_id": user["_id"]}, update)
    return {"ok": True, "recompenses": recompenses, "bonus_clear": bonus_clear if tous_completes else 0}

# ==================== HARDWARE SHOP ====================

@api.get("/joueur/hardware")
async def get_hardware(user: dict = Depends(get_user)):
    j = await db.joueurs.find_one({"user_id": user["_id"]})
    if not j: raise HTTPException(404)
    
    hw = j.get("hardware", {})
    result = {}
    
    for cat_id, cat in HARDWARE_MODULES.items():
        modules = {}
        for mod_id, mod in cat["modules"].items():
            niveau = hw.get(mod_id, {}).get("niveau", 0)
            valeur = mod["base"] + niveau * mod["par_niv"]
            cout = cout_hardware(niveau)
            modules[mod_id] = {
                "nom": mod["nom"],
                "desc": mod["desc"],
                "effet": mod["effet"].format(val=round(valeur, 2)),
                "niveau": niveau,
                "valeur": round(valeur, 2),
                "cout": cout,
                "par_niv": mod["par_niv"]
            }
        result[cat_id] = {"nom": cat["nom"], "modules": modules}
    
    return {"hardware": result}

@api.post("/joueur/hardware/upgrade")
async def upgrade_hardware(module_id: str, quantite: int = 1, user: dict = Depends(get_user)):
    j = await db.joueurs.find_one({"user_id": user["_id"]})
    if not j: raise HTTPException(404)
    
    # Trouver le module
    mod_data = None
    for cat in HARDWARE_MODULES.values():
        if module_id in cat["modules"]:
            mod_data = cat["modules"][module_id]
            break
    if not mod_data: raise HTTPException(404, "Module inconnu")
    
    hw = j.get("hardware", {})
    niveau_actuel = hw.get(module_id, {}).get("niveau", 0)
    quantite = min(quantite, 25)
    
    total_cost = {"chips": 0, "credits": 0, "snippets": 0, "cycles": 0, "hashes": 0, "packets": 0}
    for i in range(quantite):
        cout = cout_hardware(niveau_actuel + i)
        for k, v in cout.items():
            total_cost[k] += v
    
    # Vérifier les ressources
    if j.get("chips", 0) < total_cost["chips"]: raise HTTPException(400, "Pas assez de chips")
    if j.get("credits", 0) < total_cost["credits"]: raise HTTPException(400, "Pas assez de crédits")
    res = j.get("ressources", {})
    for r in ["snippets", "cycles", "hashes", "packets"]:
        if res.get(r, 0) < total_cost[r]: raise HTTPException(400, f"Pas assez de {r}")
    
    nouveau_niveau = niveau_actuel + quantite
    valeur = mod_data["base"] + nouveau_niveau * mod_data["par_niv"]
    
    update = {
        "$set": {f"hardware.{module_id}.niveau": nouveau_niveau},
        "$inc": {
            "chips": -total_cost["chips"],
            "credits": -total_cost["credits"],
            "ressources.snippets": -total_cost["snippets"],
            "ressources.cycles": -total_cost["cycles"],
            "ressources.hashes": -total_cost["hashes"],
            "ressources.packets": -total_cost["packets"],
        }
    }
    await db.joueurs.update_one({"user_id": user["_id"]}, update)
    
    return {"ok": True, "module": module_id, "nouveau_niveau": nouveau_niveau, "valeur": round(valeur, 2), "cout_total": total_cost}

# ==================== JOURNAL/LOGS ====================

@api.get("/joueur/logs")
async def get_logs(user: dict = Depends(get_user)):
    j = await db.joueurs.find_one({"user_id": user["_id"]})
    if not j: raise HTTPException(404)
    
    logs = j.get("logs", [])[-100:]
    return {"logs": logs}

# ==================== SUCCÈS ====================

@api.get("/joueur/succes")
async def get_succes(user: dict = Depends(get_user)):
    j = await db.joueurs.find_one({"user_id": user["_id"]})
    if not j: raise HTTPException(404)
    
    result = {}
    stats_joueur = {
        "kills": j.get("kills", 0),
        "boss_kills": j.get("boss_kills", 0),
        "damage_total": j.get("damage_total", 0),
        "niveau": j.get("niveau", 1),
        "prestige": j.get("prestige", 0),
        "streak": j.get("streak", 0),
        **j.get("ressources", {}),
        **j.get("statistiques", {})
    }
    
    total_succes = 0
    total_complete = 0
    total_tiers = 0
    tiers_complete = 0
    
    for cat_id, cat in SUCCES.items():
        cat_succes = []
        for s in cat["succes"]:
            progres = stats_joueur.get(s["stat"], 0)
            tiers = s["tiers"]
            tier_actuel = 0
            for i, seuil in enumerate(tiers):
                if progres >= seuil:
                    tier_actuel = i + 1
            
            total_tiers += len(tiers)
            tiers_complete += tier_actuel
            total_succes += 1
            if tier_actuel == len(tiers):
                total_complete += 1
            
            prochain_objectif = tiers[min(tier_actuel, len(tiers) - 1)]
            
            cat_succes.append({
                "id": s["id"],
                "nom": s["name"],
                "desc": s["desc"],
                "tiers": tiers,
                "tier_actuel": tier_actuel,
                "tier_max": len(tiers),
                "objectif": prochain_objectif,
                "progres": min(progres, prochain_objectif),
                "progres_total": progres,
                "complete": tier_actuel == len(tiers),
                "recompense_chips": s["recompense_chips"]
            })
        result[cat_id] = {"nom": cat["name"], "succes": cat_succes}
    
    chip_mult = round(1.0 + tiers_complete * 0.015, 2)
    
    return {"succes": result, "total_succes": total_succes, "total_complete": total_complete,
            "total_tiers": total_tiers, "tiers_complete": tiers_complete, "chip_mult": chip_mult}

# ==================== GUILDES/SYNDICATS ====================

@api.get("/guildes")
async def get_guildes():
    guildes = await db.guildes.find({}, {"_id": 0}).sort("niveau", -1).limit(30).to_list(30)
    for g in guildes:
        g["nb_membres"] = len(g.get("membres", []))
    return {"guildes": guildes}

@api.post("/guilde/creer")
async def creer_guilde(inp: GuildInput, user: dict = Depends(get_user)):
    j = await db.joueurs.find_one({"user_id": user["_id"]})
    if not j: raise HTTPException(404)
    if j.get("guilde_id"): raise HTTPException(400, "Déjà dans un syndicat")
    if await db.guildes.find_one({"nom": inp.nom}): raise HTTPException(400, "Nom déjà utilisé")
    
    gid = secrets.token_hex(8)
    doc = {
        "id": gid, "nom": inp.nom, "tag": inp.nom[:4].upper(), "description": inp.description,
        "chef_id": user["_id"], "chef_nom": j["pseudo"],
        "membres": [{"user_id": user["_id"], "pseudo": j["pseudo"], "role": "chef", "depuis": datetime.now(timezone.utc).isoformat()}],
        "officiers": [user["_id"]], "max_membres": 30,
        "niveau": 1, "xp": 0, "xp_prochain": 5000, "prestige": 0,
        "tresorerie": 0, "damage_total": 0, "kills_total": 0, "boss_kills": 0, "events_gagnes": 0,
        "taxes": {"credits": 5, "xp": 2, "ressources": 1},
        "boosts": {"atk": 0, "def": 0, "hp": 0, "xp": 0, "cr": 0, "ressources": 0},
        "boosts_actifs": [],
        "cree_le": datetime.now(timezone.utc).isoformat()
    }
    await db.guildes.insert_one(doc)
    await db.joueurs.update_one({"user_id": user["_id"]}, {
        "$set": {"guilde_id": gid, "guilde_taxes": doc["taxes"], "guilde_boosts": doc["boosts"]}
    })
    return {"ok": True, "guilde": {k: v for k, v in doc.items() if k != "_id"}}

@api.post("/guilde/rejoindre")
async def rejoindre_guilde(guilde_id: str, user: dict = Depends(get_user)):
    j = await db.joueurs.find_one({"user_id": user["_id"]})
    if not j: raise HTTPException(404)
    if j.get("guilde_id"): raise HTTPException(400, "Déjà dans un syndicat")
    
    g = await db.guildes.find_one({"id": guilde_id})
    if not g: raise HTTPException(404)
    if len(g.get("membres", [])) >= g.get("max_membres", 30): raise HTTPException(400, "Syndicat plein")
    
    await db.guildes.update_one({"id": guilde_id}, {
        "$push": {"membres": {"user_id": user["_id"], "pseudo": j["pseudo"], "role": "membre", "depuis": datetime.now(timezone.utc).isoformat()}}
    })
    await db.joueurs.update_one({"user_id": user["_id"]}, {
        "$set": {"guilde_id": guilde_id, "guilde_taxes": g["taxes"], "guilde_boosts": g["boosts"]}
    })
    return {"ok": True}

@api.post("/guilde/quitter")
async def quitter_guilde(user: dict = Depends(get_user)):
    j = await db.joueurs.find_one({"user_id": user["_id"]})
    if not j or not j.get("guilde_id"): raise HTTPException(400, "Pas dans un syndicat")
    
    g = await db.guildes.find_one({"id": j["guilde_id"]})
    if g:
        if g["chef_id"] == user["_id"] and len(g["membres"]) > 1:
            nouveau = [m for m in g["membres"] if m["user_id"] != user["_id"]][0]
            await db.guildes.update_one({"id": j["guilde_id"]}, {
                "$set": {"chef_id": nouveau["user_id"], "chef_nom": nouveau["pseudo"]},
                "$pull": {"membres": {"user_id": user["_id"]}}
            })
        elif len(g["membres"]) <= 1:
            await db.guildes.delete_one({"id": j["guilde_id"]})
        else:
            await db.guildes.update_one({"id": j["guilde_id"]}, {"$pull": {"membres": {"user_id": user["_id"]}}})
    
    await db.joueurs.update_one({"user_id": user["_id"]}, {"$set": {"guilde_id": None, "guilde_taxes": {}, "guilde_boosts": {}}})
    return {"ok": True}

@api.get("/guilde/moi")
async def ma_guilde(user: dict = Depends(get_user)):
    j = await db.joueurs.find_one({"user_id": user["_id"]})
    if not j or not j.get("guilde_id"): return {"guilde": None}
    g = await db.guildes.find_one({"id": j["guilde_id"]}, {"_id": 0})
    return {"guilde": g}

@api.post("/guilde/acheter-boost")
async def acheter_boost(boost_type: str, user: dict = Depends(get_user)):
    """Acheter un boost de guilde avec la trésorerie"""
    j = await db.joueurs.find_one({"user_id": user["_id"]})
    if not j or not j.get("guilde_id"): raise HTTPException(400, "Pas dans un syndicat")
    
    g = await db.guildes.find_one({"id": j["guilde_id"]})
    if not g: raise HTTPException(404)
    if user["_id"] not in g.get("officiers", []): raise HTTPException(403, "Officier requis")
    
    boost_types = {"atk": 100000, "def": 100000, "hp": 80000, "xp": 150000, "cr": 150000, "ressources": 120000}
    if boost_type not in boost_types: raise HTTPException(400, "Type de boost invalide")
    
    cout = boost_types[boost_type]
    if g["tresorerie"] < cout: raise HTTPException(400, "Trésorerie insuffisante")
    
    current_boost = g["boosts"].get(boost_type, 0)
    if current_boost >= 20: raise HTTPException(400, "Boost max atteint")
    
    await db.guildes.update_one({"id": j["guilde_id"]}, {
        "$inc": {"tresorerie": -cout, f"boosts.{boost_type}": 2}
    })
    
    # Mettre à jour tous les membres
    await db.joueurs.update_many({"guilde_id": j["guilde_id"]}, {
        "$inc": {f"guilde_boosts.{boost_type}": 2}
    })
    
    return {"ok": True, "nouveau_boost": current_boost + 2}

# ==================== EVENTS ====================

@api.get("/events/actuel")
async def event_actuel():
    now = datetime.now(timezone.utc)
    h = now.hour
    
    for ev in EVENTS:
        if h in ev["heures"]:
            key = f"{ev['id']}_{now.strftime('%Y%m%d_%H')}"
            e = await db.events.find_one({"key": key}, {"_id": 0})
            if not e:
                e = {"key": key, "event_id": ev["id"], "nom": ev["name"], "desc": ev["desc"],
                     "hp": ev["hp_base"], "hp_max": ev["hp_base"], "contributions": [], "actif": True,
                     "debut": now.isoformat()}
                await db.events.insert_one(e)
                e.pop("_id", None)
            return {"event": e, "temps_restant": 3600 - now.minute * 60 - now.second, "actif": True}
    
    prochain = min(EVENTS, key=lambda ev: min(((h2 - h) % 24 or 24) for h2 in ev["heures"]))
    wait = min(((h2 - h) % 24 or 24) for h2 in prochain["heures"]) * 3600 - now.minute * 60 - now.second
    return {"event": None, "prochain": prochain, "temps_avant": wait, "actif": False}

@api.post("/events/attaquer")
async def attaquer_event(inp: AttaqueEventInput, user: dict = Depends(get_user)):
    j = await db.joueurs.find_one({"user_id": user["_id"]})
    if not j: raise HTTPException(404)
    
    now = datetime.now(timezone.utc)
    key = f"{inp.event_id}_{now.strftime('%Y%m%d_%H')}"
    e = await db.events.find_one({"key": key})
    if not e or e["hp"] <= 0: raise HTTPException(400, "Boss vaincu ou inactif")
    
    stats = calculer_stats(j)
    dmg = min(int(stats.get("atk", 100) * 10), 100000000)
    new_hp = max(0, e["hp"] - dmg)
    xp_gain = int(dmg * 0.1)
    cr_gain = int(dmg * 0.5)
    
    contrib = next((c for c in e.get("contributions", []) if c["user_id"] == user["_id"]), None)
    if contrib:
        await db.events.update_one({"key": key, "contributions.user_id": user["_id"]}, 
                                   {"$inc": {"contributions.$.damage": dmg}, "$set": {"hp": new_hp}})
    else:
        await db.events.update_one({"key": key}, {
            "$push": {"contributions": {"user_id": user["_id"], "pseudo": j["pseudo"], "damage": dmg}},
            "$set": {"hp": new_hp}
        })
    
    await db.joueurs.update_one({"user_id": user["_id"]}, {"$inc": {"xp": xp_gain, "credits": cr_gain}})
    
    if j.get("guilde_id"):
        await db.guildes.update_one({"id": j["guilde_id"]}, {"$inc": {"damage_total": dmg}})
    
    return {"ok": True, "damage": dmg, "hp_boss": new_hp, "vaincu": new_hp <= 0, 
            "xp_gain": xp_gain, "cr_gain": cr_gain}

# ==================== CLASSEMENTS ====================

@api.get("/classement/joueurs")
async def classement_joueurs():
    joueurs = await db.joueurs.find({}, {"_id": 0, "pseudo": 1, "niveau": 1, "classe": 1, "kills": 1, "damage_total": 1, "prestige": 1}).sort("niveau", -1).limit(50).to_list(50)
    return {"joueurs": joueurs}

@api.get("/classement/guildes")
async def classement_guildes():
    guildes = await db.guildes.find({}, {"_id": 0, "nom": 1, "tag": 1, "niveau": 1, "damage_total": 1, "membres": 1, "prestige": 1}).sort("damage_total", -1).limit(50).to_list(50)
    for g in guildes:
        g["nb_membres"] = len(g.get("membres", []))
        g.pop("membres", None)
    return {"guildes": guildes}

# ==================== DATA JEU ====================

@api.get("/jeu/classes")
async def get_classes(): return {"classes": CLASSES}

@api.get("/jeu/zones")
async def get_zones(): return {"zones": ZONES}

@api.get("/jeu/slots")
async def get_slots(): return {"slots": SLOTS}

@api.get("/jeu/raretes")
async def get_raretes(): return {"raretes": RARETES}

@api.get("/jeu/activites")
async def get_activites(): return {"activites": ACTIVITES}

@api.get("/jeu/succes")
async def get_succes_data(): return {"succes": SUCCES}

@api.get("/jeu/hardware")
async def get_hardware_data(): return {"modules": HARDWARE_MODULES}

# ==================== GUILD TAXES CONFIG ====================

@api.post("/guilde/configurer-taxes")
async def configurer_taxes(credits: int = 5, xp: int = 2, ressources: int = 1, user: dict = Depends(get_user)):
    j = await db.joueurs.find_one({"user_id": user["_id"]})
    if not j or not j.get("guilde_id"): raise HTTPException(400, "Pas dans un syndicat")
    
    g = await db.guildes.find_one({"id": j["guilde_id"]})
    if not g: raise HTTPException(404)
    if g["chef_id"] != user["_id"]: raise HTTPException(403, "Chef requis")
    
    credits = max(0, min(20, credits))
    xp = max(0, min(20, xp))
    ressources = max(0, min(20, ressources))
    
    taxes = {"credits": credits, "xp": xp, "ressources": ressources}
    await db.guildes.update_one({"id": j["guilde_id"]}, {"$set": {"taxes": taxes}})
    await db.joueurs.update_many({"guilde_id": j["guilde_id"]}, {"$set": {"guilde_taxes": taxes}})
    
    return {"ok": True, "taxes": taxes}

app.include_router(api)
app.add_middleware(CORSMiddleware, allow_credentials=True, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
