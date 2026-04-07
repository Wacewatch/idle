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
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional, Dict, Any
from datetime import datetime, timezone, timedelta
from contextlib import asynccontextmanager

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# JWT Config
JWT_SECRET = os.environ.get("JWT_SECRET", secrets.token_hex(32))
JWT_ALGORITHM = "HS256"

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# ==================== CONSTANTES DU JEU ====================

# 6 Classes cyberpunk
CLASSES = {
    "BREACHER": {
        "name": "Breacher", 
        "desc": "Attaque brute, critique élevé",
        "icon": "⚔",
        "stats": {"atk": 18, "def": 5, "hp": 180, "spd": 1.0, "crit": 12, "crit_dmg": 160}
    },
    "GUARDIAN": {
        "name": "Guardian", 
        "desc": "Tank, régénération massive",
        "icon": "🛡",
        "stats": {"atk": 8, "def": 18, "hp": 300, "spd": 0.8, "crit": 5, "crit_dmg": 130, "regen": 8}
    },
    "PHANTOM": {
        "name": "Phantom", 
        "desc": "Vitesse, évasion, furtivité",
        "icon": "👁",
        "stats": {"atk": 12, "def": 6, "hp": 150, "spd": 1.4, "crit": 15, "crit_dmg": 180, "evasion": 20}
    },
    "CIPHER": {
        "name": "Cipher", 
        "desc": "Bonus XP et Crédits, collecteur",
        "icon": "∑",
        "stats": {"atk": 10, "def": 8, "hp": 200, "spd": 1.0, "crit": 8, "crit_dmg": 150, "xp_bonus": 25, "cr_bonus": 25}
    },
    "NETRUNNER": {
        "name": "Netrunner", 
        "desc": "Équilibré, bonus drop rate",
        "icon": "⚡",
        "stats": {"atk": 14, "def": 10, "hp": 220, "spd": 1.1, "crit": 10, "crit_dmg": 155, "drop_rate": 15}
    },
    "ARCHITECT": {
        "name": "Architect", 
        "desc": "Vol de vie, épines, survie",
        "icon": "🏗",
        "stats": {"atk": 11, "def": 12, "hp": 250, "spd": 0.9, "crit": 7, "crit_dmg": 140, "lifesteal": 8, "thorns": 15}
    },
}

# 8 Zones avec difficulté progressive
ZONES = [
    {"id": 0, "name": "Sous-Réseau Alpha", "tier": 1, "hp_base": 80, "xp": 12, "cr": 8, "icon": "◉"},
    {"id": 1, "name": "Nexus Commercial", "tier": 1, "hp_base": 300, "xp": 35, "cr": 25, "icon": "◈"},
    {"id": 2, "name": "Datacenter Omega", "tier": 2, "hp_base": 1200, "xp": 100, "cr": 80, "icon": "◆"},
    {"id": 3, "name": "Réseau Militaire", "tier": 2, "hp_base": 4500, "xp": 280, "cr": 220, "icon": "⬡"},
    {"id": 4, "name": "Orbite Satellite", "tier": 3, "hp_base": 18000, "xp": 850, "cr": 650, "icon": "◎"},
    {"id": 5, "name": "IA Centrale Nexus", "tier": 3, "hp_base": 75000, "xp": 3000, "cr": 2400, "icon": "✦"},
    {"id": 6, "name": "Noyau Quantique", "tier": 4, "hp_base": 300000, "xp": 12000, "cr": 9500, "icon": "❋"},
    {"id": 7, "name": "Vide Numérique ∞", "tier": 4, "hp_base": 1000000, "xp": 50000, "cr": 40000, "icon": "∞", "infinite": True},
]

# 7 Raretés
RARITIES = {
    "JUNK": {"name": "Rebut", "color": "#556070", "weight": 40, "affix_count": 0, "stat_mult": 0.5},
    "COMMON": {"name": "Commun", "color": "#9aaabb", "weight": 35, "affix_count": 1, "stat_mult": 1.0},
    "UNCOMMON": {"name": "Peu commun", "color": "#4caf6e", "weight": 15, "affix_count": 2, "stat_mult": 1.3},
    "RARE": {"name": "Rare", "color": "#3d8bff", "weight": 7, "affix_count": 3, "stat_mult": 1.7},
    "EPIC": {"name": "Épique", "color": "#b44fff", "weight": 2, "affix_count": 4, "stat_mult": 2.5},
    "LEGENDARY": {"name": "Légendaire", "color": "#ff9500", "weight": 0.8, "affix_count": 5, "stat_mult": 4.0},
    "MYTHIC": {"name": "Mythique", "color": "#ff2d55", "weight": 0.2, "affix_count": 6, "stat_mult": 7.0},
}

# 6 Types d'items
ITEM_TYPES = {
    "CORE": {"slot": "core", "name": "Noyau", "base_stat": "atk"},
    "SHIELD": {"slot": "shield", "name": "Bouclier", "base_stat": "def"},
    "NEURAL": {"slot": "neural", "name": "Interface", "base_stat": "spd"},
    "CRYPTO": {"slot": "crypto", "name": "Chiffrement", "base_stat": "crit"},
    "DAEMON": {"slot": "daemon", "name": "Daemon", "base_stat": "hp"},
    "EXPLOIT": {"slot": "exploit", "name": "Exploit", "base_stat": "pen"},
}

# Pool d'affixes (15 stats possibles)
AFFIX_POOL = [
    {"id": "atk", "name": "Puissance", "fmt": "%", "min": 2, "max": 25},
    {"id": "def", "name": "Défense", "fmt": "%", "min": 2, "max": 25},
    {"id": "spd", "name": "Vitesse ATK", "fmt": "%", "min": 1, "max": 15},
    {"id": "crit", "name": "Chance Critique", "fmt": "%", "min": 1, "max": 12},
    {"id": "crit_dmg", "name": "Dégâts Critiques", "fmt": "%", "min": 5, "max": 50},
    {"id": "hp", "name": "PV Max", "fmt": "flat", "min": 10, "max": 200},
    {"id": "regen", "name": "Régénération", "fmt": "flat", "min": 1, "max": 20},
    {"id": "pen", "name": "Pénétration", "fmt": "%", "min": 1, "max": 15},
    {"id": "xp_bonus", "name": "Bonus XP", "fmt": "%", "min": 2, "max": 20},
    {"id": "cr_bonus", "name": "Bonus Crédits", "fmt": "%", "min": 2, "max": 20},
    {"id": "evasion", "name": "Évasion", "fmt": "%", "min": 1, "max": 15},
    {"id": "thorns", "name": "Épines", "fmt": "flat", "min": 2, "max": 40},
    {"id": "barrier", "name": "Barrière", "fmt": "flat", "min": 5, "max": 100},
    {"id": "lifesteal", "name": "Vol de vie", "fmt": "%", "min": 1, "max": 8},
    {"id": "drop_rate", "name": "Taux de drop", "fmt": "%", "min": 1, "max": 10},
]

# Préfixes/suffixes pour noms d'items
PREFIXES = ["Corrompu", "Spectral", "Quantique", "Abyssal", "Fractal", "Nexus", "Vortex", "Cipher", "Ghost", "Phantom", "Viral", "Rogue", "Zero-Day", "Kernel", "Root"]
SUFFIXES = ["d'Annihilation", "du Vide", "de Singularité", "des Ombres", "de Corruption", "du Nexus", "de Fulgurance", "de la Matrice", "du Protocole", "du Zéro Absolu", "de Rupture", "de Convergence"]

# Noms d'ennemis
ENEMY_PREFIXES = ["Corrompu", "Rogue", "Infecté", "Hostile", "Volatile", "Chiffré", "Ombre", "Fantôme", "Viral", "Malware"]
ENEMY_NAMES = ["Bot", "Drone", "Sentinelle", "Gardien", "Veilleur", "Exécuteur", "Chasseur", "Faucheur", "Titan", "Suzerain"]

# 4 Événements mondiaux (heures UTC)
WORLD_EVENTS = [
    {"id": "core_singularity", "name": "SINGULARITÉ DU NOYAU", "desc": "Le noyau IA se réveille — toutes les guildes attaquent ensemble !", "hours": [0, 12], "hp_base": 5000000, "rewards": {"cr": 500000, "grade": "MYTHIC"}},
    {"id": "phantom_surge", "name": "VAGUE FANTÔME", "desc": "Une vague de daemons envahit le réseau — défendez les serveurs !", "hours": [6, 18], "hp_base": 2000000, "rewards": {"cr": 200000, "grade": "LEGENDARY"}},
    {"id": "data_storm", "name": "TEMPÊTE DE DONNÉES", "desc": "Tempête de données — les joueurs s'entraident pour survivre !", "hours": [3, 15], "hp_base": 3000000, "rewards": {"cr": 350000, "grade": "LEGENDARY"}},
    {"id": "ghost_protocol", "name": "PROTOCOLE FANTÔME", "desc": "Protocole fantôme activé — boss furtif, frappes massives !", "hours": [9, 21], "hp_base": 2500000, "rewards": {"cr": 300000, "grade": "EPIC"}},
]

# Skills passifs
SKILLS = {
    "mining": {"name": "Minage", "desc": "Génère des Data Shards passivement", "base_rate": 0.3},
    "hacking": {"name": "Hacking", "desc": "Génère des Crypto Bits passivement", "base_rate": 0.25},
    "trading": {"name": "Trading", "desc": "Génère des Net Packets passivement", "base_rate": 0.2},
}

# ==================== FONCTIONS HELPER ====================

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))

def create_access_token(user_id: str, email: str) -> str:
    payload = {"sub": user_id, "email": email, "exp": datetime.now(timezone.utc) + timedelta(hours=24), "type": "access"}
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

def create_refresh_token(user_id: str) -> str:
    payload = {"sub": user_id, "exp": datetime.now(timezone.utc) + timedelta(days=7), "type": "refresh"}
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

async def get_current_user(request: Request) -> dict:
    token = request.cookies.get("access_token")
    if not token:
        auth_header = request.headers.get("Authorization", "")
        if auth_header.startswith("Bearer "):
            token = auth_header[7:]
    if not token:
        raise HTTPException(status_code=401, detail="Non connecté")
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        if payload.get("type") != "access":
            raise HTTPException(status_code=401, detail="Token invalide")
        user = await db.users.find_one({"_id": ObjectId(payload["sub"])})
        if not user:
            raise HTTPException(status_code=401, detail="Utilisateur non trouvé")
        return {**user, "_id": str(user["_id"])}
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expiré")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Token invalide")

def calculate_xp_for_level(level: int) -> int:
    """XP nécessaire pour le prochain niveau"""
    return int(1000 * (level ** 1.4))

def generate_item(player_level: int, zone_id: int = 0, boss_drop: bool = False, event_drop: bool = False, forced_rarity: str = None) -> dict:
    """Génère un item aléatoire avec stats et affixes"""
    # Déterminer la rareté
    if forced_rarity and forced_rarity in RARITIES:
        rarity_key = forced_rarity
    else:
        roll = random.random() * 100
        if boss_drop:
            roll = roll * 0.4
        if event_drop:
            roll = roll * 0.2
        
        cumulative = 0
        rarity_key = "COMMON"
        for key, rarity in RARITIES.items():
            cumulative += rarity["weight"]
            if roll <= cumulative:
                rarity_key = key
                break
    
    rarity = RARITIES[rarity_key]
    item_type_key = random.choice(list(ITEM_TYPES.keys()))
    item_type = ITEM_TYPES[item_type_key]
    
    # Niveau d'item
    ilvl = max(1, player_level + random.randint(-5, 15) + zone_id * 2)
    scale = max(0.3, min(5.0, ilvl / 30.0))
    
    # Stat de base
    base_stat_value = round(3 + ilvl * 0.8 * scale * rarity["stat_mult"], 1)
    
    # Affixes
    affix_count = rarity["affix_count"]
    if boss_drop:
        affix_count = min(len(AFFIX_POOL), affix_count + 1)
    if event_drop:
        affix_count = min(len(AFFIX_POOL), affix_count + 2)
    
    affix_pool = AFFIX_POOL.copy()
    random.shuffle(affix_pool)
    affixes = []
    for i in range(affix_count):
        if i < len(affix_pool):
            affix = affix_pool[i]
            base = affix["min"] + (affix["max"] - affix["min"]) * scale * (random.randint(50, 100) / 100)
            affixes.append({
                "id": affix["id"],
                "name": affix["name"],
                "value": round(base * rarity["stat_mult"], 1),
                "fmt": affix["fmt"]
            })
    
    # Nom unique
    prefix = random.choice(PREFIXES)
    suffix = random.choice(SUFFIXES)
    rarity_prefix = "★ " if rarity_key == "MYTHIC" else ("✦✦✦ " if rarity_key == "LEGENDARY" else ("✦✦ " if rarity_key == "EPIC" else ("✦ " if rarity_key == "RARE" else "")))
    name = f"{rarity_prefix}{prefix} {item_type['name']} {suffix}"
    
    return {
        "id": secrets.token_hex(8),
        "name": name,
        "type": item_type_key,
        "slot": item_type["slot"],
        "rarity": rarity_key,
        "ilvl": ilvl,
        "req_level": max(1, ilvl - 10),
        "base_stat": item_type["base_stat"],
        "base_value": base_stat_value,
        "affixes": affixes,
        "boss_drop": boss_drop,
        "event_drop": event_drop,
        "created_at": datetime.now(timezone.utc).isoformat()
    }

def calculate_player_stats(player: dict) -> dict:
    """Calcule les stats totales du joueur"""
    class_data = CLASSES.get(player.get("class", "BREACHER"), CLASSES["BREACHER"])
    base_stats = class_data["stats"].copy()
    
    # Scaling par niveau
    level = player.get("level", 1)
    prestige = player.get("prestige", 0)
    prestige_mult = 1 + prestige * 0.1
    
    base_stats["atk"] = (base_stats.get("atk", 10) + level * 1.5) * prestige_mult
    base_stats["def"] = (base_stats.get("def", 5) + level * 0.8) * prestige_mult
    base_stats["hp"] = (base_stats.get("hp", 200) + level * 20) * prestige_mult
    base_stats["hp_max"] = base_stats["hp"]
    
    # Stats par défaut
    for stat in ["spd", "crit", "crit_dmg", "evasion", "lifesteal", "thorns", "regen", "drop_rate", "xp_bonus", "cr_bonus", "pen", "barrier"]:
        if stat not in base_stats:
            base_stats[stat] = 0
    
    # Bonus équipement
    equipment = player.get("equipment", {})
    for slot, item in equipment.items():
        if item:
            # Stat implicite
            if item["base_stat"] in base_stats:
                base_stats[item["base_stat"]] += item["base_value"]
            # Affixes
            for affix in item.get("affixes", []):
                stat_id = affix["id"]
                if stat_id in base_stats:
                    base_stats[stat_id] += affix["value"]
    
    # Arrondir les stats
    for key in base_stats:
        if isinstance(base_stats[key], float):
            base_stats[key] = round(base_stats[key], 1)
    
    return base_stats

def generate_enemy(zone_id: int, player_level: int, is_boss: bool = False) -> dict:
    """Génère un ennemi pour le combat"""
    zone = ZONES[min(zone_id, len(ZONES) - 1)]
    prefix = random.choice(ENEMY_PREFIXES)
    name = random.choice(ENEMY_NAMES)
    
    hp_scale = 1 + (player_level - 1) * 0.15 + zone_id * 0.5
    
    if is_boss:
        hp = int(zone["hp_base"] * hp_scale * 10)
        return {
            "name": f"⚠ BOSS — {prefix} {name}",
            "hp": hp,
            "max_hp": hp,
            "atk": int(10 + zone_id * 5 + player_level * 2),
            "is_boss": True
        }
    
    hp = int(zone["hp_base"] * hp_scale)
    return {
        "name": f"{prefix} {name}",
        "hp": hp,
        "max_hp": hp,
        "atk": int(5 + zone_id * 3 + player_level),
        "is_boss": False
    }

# ==================== PYDANTIC MODELS ====================

class RegisterInput(BaseModel):
    email: EmailStr
    password: str
    username: str

class LoginInput(BaseModel):
    email: EmailStr
    password: str

class CreateCharacterInput(BaseModel):
    player_class: str

class EquipItemInput(BaseModel):
    item_id: str

class GuildCreateInput(BaseModel):
    name: str
    description: Optional[str] = ""

class GuildJoinInput(BaseModel):
    guild_id: str

class CombatSyncInput(BaseModel):
    kills: int = 0
    damage: int = 0
    is_boss: bool = False
    streak: int = 0

class EventAttackInput(BaseModel):
    event_id: str
    damage: int

# ==================== APP SETUP ====================

@asynccontextmanager
async def lifespan(app: FastAPI):
    await db.users.create_index("email", unique=True)
    await db.players.create_index("user_id", unique=True)
    await db.guilds.create_index("name", unique=True)
    await db.world_events.create_index("event_id")
    logger.info("Index de base de données créés")
    yield
    client.close()

app = FastAPI(lifespan=lifespan)
api_router = APIRouter(prefix="/api")

# ==================== ROUTES AUTH ====================

@api_router.post("/auth/register")
async def register(input: RegisterInput, response: Response):
    email = input.email.lower()
    existing = await db.users.find_one({"email": email})
    if existing:
        raise HTTPException(status_code=400, detail="Email déjà enregistré")
    
    user_doc = {
        "email": email,
        "username": input.username,
        "password_hash": hash_password(input.password),
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    result = await db.users.insert_one(user_doc)
    user_id = str(result.inserted_id)
    
    access_token = create_access_token(user_id, email)
    refresh_token = create_refresh_token(user_id)
    
    response.set_cookie(key="access_token", value=access_token, httponly=True, secure=False, samesite="lax", max_age=86400, path="/")
    response.set_cookie(key="refresh_token", value=refresh_token, httponly=True, secure=False, samesite="lax", max_age=604800, path="/")
    
    return {"id": user_id, "email": email, "username": input.username}

@api_router.post("/auth/login")
async def login(input: LoginInput, response: Response):
    email = input.email.lower()
    user = await db.users.find_one({"email": email})
    if not user or not verify_password(input.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Email ou mot de passe incorrect")
    
    user_id = str(user["_id"])
    access_token = create_access_token(user_id, email)
    refresh_token = create_refresh_token(user_id)
    
    response.set_cookie(key="access_token", value=access_token, httponly=True, secure=False, samesite="lax", max_age=86400, path="/")
    response.set_cookie(key="refresh_token", value=refresh_token, httponly=True, secure=False, samesite="lax", max_age=604800, path="/")
    
    return {"id": user_id, "email": email, "username": user.get("username", "")}

@api_router.post("/auth/logout")
async def logout(response: Response):
    response.delete_cookie("access_token", path="/")
    response.delete_cookie("refresh_token", path="/")
    return {"ok": True}

@api_router.get("/auth/me")
async def get_me(user: dict = Depends(get_current_user)):
    return {"id": user["_id"], "email": user["email"], "username": user.get("username", "")}

# ==================== ROUTES JOUEUR ====================

@api_router.get("/player")
async def get_player(user: dict = Depends(get_current_user)):
    player = await db.players.find_one({"user_id": user["_id"]}, {"_id": 0})
    if not player:
        return {"exists": False}
    player["stats"] = calculate_player_stats(player)
    return {"exists": True, "player": player}

@api_router.post("/player/create")
async def create_player(input: CreateCharacterInput, user: dict = Depends(get_current_user)):
    existing = await db.players.find_one({"user_id": user["_id"]})
    if existing:
        raise HTTPException(status_code=400, detail="Personnage déjà existant")
    
    if input.player_class not in CLASSES:
        raise HTTPException(status_code=400, detail="Classe invalide")
    
    player_doc = {
        "user_id": user["_id"],
        "username": user.get("username", "Opérateur"),
        "class": input.player_class,
        "level": 1,
        "xp": 0,
        "xp_to_next": calculate_xp_for_level(2),
        "prestige": 0,
        "credits": 500,
        "gems": 10,
        "current_zone": 0,
        "kills": 0,
        "boss_kills": 0,
        "total_damage": 0,
        "streak": 0,
        "kills_to_boss": 30,
        "kills_since_boss": 0,
        "inventory": [],
        "equipment": {
            "core": None, "shield": None, "neural": None,
            "crypto": None, "daemon": None, "exploit": None
        },
        "skills": {
            "mining": {"level": 1, "xp": 0, "xp_next": 100},
            "hacking": {"level": 1, "xp": 0, "xp_next": 100},
            "trading": {"level": 1, "xp": 0, "xp_next": 100},
        },
        "resources": {
            "data_shards": 0,
            "crypto_bits": 0,
            "net_packets": 0,
        },
        "talent_pts": 0,
        "guild_id": None,
        "last_tick": datetime.now(timezone.utc).isoformat(),
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    await db.players.insert_one(player_doc)
    
    # Item de départ
    starting_item = generate_item(1, 0)
    await db.players.update_one({"user_id": user["_id"]}, {"$push": {"inventory": starting_item}})
    player_doc["inventory"] = [starting_item]
    player_doc["stats"] = calculate_player_stats(player_doc)
    
    return {"ok": True, "player": {k: v for k, v in player_doc.items() if k != "_id"}}

@api_router.post("/player/combat-sync")
async def combat_sync(input: CombatSyncInput, user: dict = Depends(get_current_user)):
    """Synchronise le combat côté client avec le serveur"""
    player = await db.players.find_one({"user_id": user["_id"]})
    if not player:
        raise HTTPException(status_code=404, detail="Joueur non trouvé")
    
    stats = calculate_player_stats(player)
    zone = ZONES[min(player["current_zone"], len(ZONES) - 1)]
    
    kills = min(input.kills, 5000)
    dmg = min(input.damage, 999999999)
    
    # Calcul des gains
    xp_mult = 1 + stats.get("xp_bonus", 0) / 100
    cr_mult = 1 + stats.get("cr_bonus", 0) / 100
    boss_mult = 10 if input.is_boss else 1
    
    xp_gain = int(zone["xp"] * max(1, kills) * xp_mult * boss_mult)
    cr_gain = int(zone["cr"] * max(1, kills) * cr_mult * boss_mult)
    
    # Level up
    new_xp = player["xp"] + xp_gain
    new_level = player["level"]
    xp_to_next = player["xp_to_next"]
    leveled = False
    
    while new_xp >= xp_to_next:
        new_xp -= xp_to_next
        new_level += 1
        xp_to_next = calculate_xp_for_level(new_level + 1)
        leveled = True
        if new_level % 5 == 0:
            await db.players.update_one({"user_id": user["_id"]}, {"$inc": {"talent_pts": 1}})
    
    # Drops
    drops = []
    drop_chance = 8 + stats.get("drop_rate", 0)
    attempts = kills + (1 if input.is_boss else 0)
    for i in range(min(attempts, 50)):
        if len(player.get("inventory", [])) >= 200:
            break
        if random.randint(0, 999) < drop_chance * 10:
            item = generate_item(player["level"], player["current_zone"], input.is_boss)
            drops.append(item)
            if len(drops) >= 6:
                break
    
    # Mise à jour
    update_data = {
        "$set": {
            "xp": new_xp,
            "level": new_level,
            "xp_to_next": xp_to_next,
            "streak": max(input.streak, player.get("streak", 0)),
            "last_tick": datetime.now(timezone.utc).isoformat()
        },
        "$inc": {
            "kills": kills,
            "total_damage": dmg,
            "credits": cr_gain,
            "kills_since_boss": kills
        }
    }
    
    if input.is_boss:
        update_data["$inc"]["boss_kills"] = 1
    
    if drops:
        update_data["$push"] = {"inventory": {"$each": drops}}
    
    await db.players.update_one({"user_id": user["_id"]}, update_data)
    
    # Contrib guilde
    if player.get("guild_id"):
        await db.guilds.update_one(
            {"id": player["guild_id"]},
            {"$inc": {"total_damage": dmg, "total_kills": kills}}
        )
    
    return {
        "ok": True,
        "xp_gain": xp_gain,
        "cr_gain": cr_gain,
        "leveled": new_level if leveled else False,
        "drops": drops
    }

@api_router.post("/player/change-zone")
async def change_zone(zone_id: int, user: dict = Depends(get_current_user)):
    if zone_id < 0 or zone_id >= len(ZONES):
        raise HTTPException(status_code=400, detail="Zone invalide")
    
    await db.players.update_one(
        {"user_id": user["_id"]},
        {"$set": {"current_zone": zone_id, "streak": 0, "kills_since_boss": 0}}
    )
    return {"ok": True, "zone": ZONES[zone_id]}

@api_router.post("/player/equip")
async def equip_item(input: EquipItemInput, user: dict = Depends(get_current_user)):
    player = await db.players.find_one({"user_id": user["_id"]})
    if not player:
        raise HTTPException(status_code=404, detail="Joueur non trouvé")
    
    # Trouver l'item
    item = None
    for inv_item in player.get("inventory", []):
        if inv_item["id"] == input.item_id:
            item = inv_item
            break
    
    if not item:
        raise HTTPException(status_code=404, detail="Item non trouvé")
    
    # Vérifier niveau requis
    if item.get("req_level", 1) > player["level"]:
        raise HTTPException(status_code=400, detail="Niveau insuffisant")
    
    slot = item["slot"]
    
    # Déséquiper l'ancien
    current_equipped = player["equipment"].get(slot)
    new_inventory = [i for i in player["inventory"] if i["id"] != input.item_id]
    if current_equipped:
        new_inventory.append(current_equipped)
    
    # Équiper le nouveau
    new_equipment = player["equipment"].copy()
    new_equipment[slot] = item
    
    await db.players.update_one(
        {"user_id": user["_id"]},
        {"$set": {"equipment": new_equipment, "inventory": new_inventory}}
    )
    
    return {"ok": True, "equipment": new_equipment, "inventory": new_inventory}

@api_router.post("/player/unequip")
async def unequip_item(slot: str, user: dict = Depends(get_current_user)):
    player = await db.players.find_one({"user_id": user["_id"]})
    if not player:
        raise HTTPException(status_code=404, detail="Joueur non trouvé")
    
    current_equipped = player["equipment"].get(slot)
    if not current_equipped:
        raise HTTPException(status_code=400, detail="Aucun item équipé")
    
    if len(player.get("inventory", [])) >= 200:
        raise HTTPException(status_code=400, detail="Inventaire plein")
    
    new_equipment = player["equipment"].copy()
    new_equipment[slot] = None
    new_inventory = player["inventory"] + [current_equipped]
    
    await db.players.update_one(
        {"user_id": user["_id"]},
        {"$set": {"equipment": new_equipment, "inventory": new_inventory}}
    )
    
    return {"ok": True}

@api_router.post("/player/salvage")
async def salvage_item(item_id: str, user: dict = Depends(get_current_user)):
    """Recycler un item pour crédits et ressources"""
    player = await db.players.find_one({"user_id": user["_id"]})
    if not player:
        raise HTTPException(status_code=404, detail="Joueur non trouvé")
    
    item = None
    for inv_item in player.get("inventory", []):
        if inv_item["id"] == item_id:
            item = inv_item
            break
    
    if not item:
        raise HTTPException(status_code=404, detail="Item non trouvé")
    
    gain_map = {"JUNK": 0, "COMMON": 1, "UNCOMMON": 3, "RARE": 10, "EPIC": 35, "LEGENDARY": 120, "MYTHIC": 500}
    gain = gain_map.get(item["rarity"], 0)
    
    cr_gain = gain * 100
    shard_gain = gain
    
    new_inventory = [i for i in player["inventory"] if i["id"] != item_id]
    await db.players.update_one(
        {"user_id": user["_id"]},
        {
            "$set": {"inventory": new_inventory},
            "$inc": {"credits": cr_gain, "resources.data_shards": shard_gain}
        }
    )
    
    return {"ok": True, "cr_gain": cr_gain, "shard_gain": shard_gain}

@api_router.post("/player/salvage-bulk")
async def salvage_bulk(rarity: str, user: dict = Depends(get_current_user)):
    """Recycler tous les items d'une rareté"""
    player = await db.players.find_one({"user_id": user["_id"]})
    if not player:
        raise HTTPException(status_code=404, detail="Joueur non trouvé")
    
    gain_map = {"JUNK": 0, "COMMON": 1, "UNCOMMON": 3, "RARE": 10, "EPIC": 35, "LEGENDARY": 120, "MYTHIC": 500}
    
    total_cr = 0
    total_shards = 0
    count = 0
    new_inventory = []
    
    for item in player.get("inventory", []):
        if item["rarity"] == rarity:
            g = gain_map.get(item["rarity"], 0)
            total_cr += g * 100
            total_shards += g
            count += 1
        else:
            new_inventory.append(item)
    
    await db.players.update_one(
        {"user_id": user["_id"]},
        {
            "$set": {"inventory": new_inventory},
            "$inc": {"credits": total_cr, "resources.data_shards": total_shards}
        }
    )
    
    return {"ok": True, "salvaged": count, "cr_gain": total_cr, "shard_gain": total_shards}

@api_router.post("/player/prestige")
async def prestige(user: dict = Depends(get_current_user)):
    """Système de prestige - remet à niveau 1 avec bonus permanents"""
    player = await db.players.find_one({"user_id": user["_id"]})
    if not player:
        raise HTTPException(status_code=404, detail="Joueur non trouvé")
    
    if player["level"] < 100:
        raise HTTPException(status_code=400, detail="Niveau 100 requis pour le prestige")
    
    new_prestige = player.get("prestige", 0) + 1
    gems_reward = 50 + new_prestige * 25
    
    await db.players.update_one(
        {"user_id": user["_id"]},
        {
            "$set": {
                "level": 1,
                "xp": 0,
                "xp_to_next": calculate_xp_for_level(2),
                "prestige": new_prestige,
                "kills": 0,
                "streak": 0,
                "current_zone": 0
            },
            "$inc": {"gems": gems_reward}
        }
    )
    
    return {"ok": True, "prestige": new_prestige, "gems_reward": gems_reward}

# ==================== ROUTES GUILDE ====================

@api_router.get("/guilds")
async def get_guilds():
    guilds = await db.guilds.find({}, {"_id": 0}).sort("level", -1).limit(30).to_list(30)
    for g in guilds:
        g["member_count"] = len(g.get("members", []))
    return {"guilds": guilds}

@api_router.post("/guild/create")
async def create_guild(input: GuildCreateInput, user: dict = Depends(get_current_user)):
    player = await db.players.find_one({"user_id": user["_id"]})
    if not player:
        raise HTTPException(status_code=404, detail="Joueur non trouvé")
    
    if player.get("guild_id"):
        raise HTTPException(status_code=400, detail="Déjà dans une guilde")
    
    if len(input.name) < 3 or len(input.name) > 30:
        raise HTTPException(status_code=400, detail="Nom: 3-30 caractères")
    
    existing = await db.guilds.find_one({"name": input.name})
    if existing:
        raise HTTPException(status_code=400, detail="Nom déjà utilisé")
    
    guild_id = secrets.token_hex(8)
    guild_doc = {
        "id": guild_id,
        "name": input.name,
        "tag": input.name[:4].upper(),
        "description": input.description,
        "leader_id": user["_id"],
        "leader_name": player["username"],
        "members": [{
            "user_id": user["_id"],
            "username": player["username"],
            "role": "leader",
            "joined_at": datetime.now(timezone.utc).isoformat()
        }],
        "officers": [user["_id"]],
        "max_members": 25,
        "level": 1,
        "xp": 0,
        "xp_next": 5000,
        "total_damage": 0,
        "total_kills": 0,
        "boss_kills": 0,
        "event_wins": 0,
        "log": [{"ts": datetime.now(timezone.utc).isoformat(), "msg": f"🏛 Guilde fondée par {player['username']}"}],
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    await db.guilds.insert_one(guild_doc)
    await db.players.update_one({"user_id": user["_id"]}, {"$set": {"guild_id": guild_id}})
    
    return {"ok": True, "guild": {k: v for k, v in guild_doc.items() if k != "_id"}}

@api_router.post("/guild/join")
async def join_guild(input: GuildJoinInput, user: dict = Depends(get_current_user)):
    player = await db.players.find_one({"user_id": user["_id"]})
    if not player:
        raise HTTPException(status_code=404, detail="Joueur non trouvé")
    
    if player.get("guild_id"):
        raise HTTPException(status_code=400, detail="Déjà dans une guilde")
    
    guild = await db.guilds.find_one({"id": input.guild_id})
    if not guild:
        raise HTTPException(status_code=404, detail="Guilde non trouvée")
    
    if len(guild.get("members", [])) >= guild.get("max_members", 25):
        raise HTTPException(status_code=400, detail="Guilde pleine")
    
    member_doc = {
        "user_id": user["_id"],
        "username": player["username"],
        "role": "member",
        "joined_at": datetime.now(timezone.utc).isoformat()
    }
    log_entry = {"ts": datetime.now(timezone.utc).isoformat(), "msg": f"➕ {player['username']} a rejoint la guilde"}
    
    await db.guilds.update_one(
        {"id": input.guild_id},
        {"$push": {"members": member_doc, "log": {"$each": [log_entry], "$slice": -50}}}
    )
    await db.players.update_one({"user_id": user["_id"]}, {"$set": {"guild_id": input.guild_id}})
    
    return {"ok": True}

@api_router.post("/guild/leave")
async def leave_guild(user: dict = Depends(get_current_user)):
    player = await db.players.find_one({"user_id": user["_id"]})
    if not player or not player.get("guild_id"):
        raise HTTPException(status_code=400, detail="Pas dans une guilde")
    
    guild = await db.guilds.find_one({"id": player["guild_id"]})
    if guild:
        log_entry = {"ts": datetime.now(timezone.utc).isoformat(), "msg": f"➖ {player['username']} a quitté la guilde"}
        
        if guild["leader_id"] == user["_id"] and len(guild["members"]) > 1:
            # Transférer le leadership
            new_leader = [m for m in guild["members"] if m["user_id"] != user["_id"]][0]
            await db.guilds.update_one(
                {"id": player["guild_id"]},
                {
                    "$set": {"leader_id": new_leader["user_id"], "leader_name": new_leader["username"]},
                    "$pull": {"members": {"user_id": user["_id"]}},
                    "$push": {"log": {"$each": [log_entry], "$slice": -50}}
                }
            )
        elif len(guild["members"]) <= 1:
            await db.guilds.delete_one({"id": player["guild_id"]})
        else:
            await db.guilds.update_one(
                {"id": player["guild_id"]},
                {
                    "$pull": {"members": {"user_id": user["_id"]}},
                    "$push": {"log": {"$each": [log_entry], "$slice": -50}}
                }
            )
    
    await db.players.update_one({"user_id": user["_id"]}, {"$set": {"guild_id": None}})
    return {"ok": True}

@api_router.get("/guild/my")
async def get_my_guild(user: dict = Depends(get_current_user)):
    player = await db.players.find_one({"user_id": user["_id"]})
    if not player or not player.get("guild_id"):
        return {"guild": None}
    
    guild = await db.guilds.find_one({"id": player["guild_id"]}, {"_id": 0})
    
    # Infos membres enrichies
    if guild:
        members_info = []
        for member in guild.get("members", []):
            mp = await db.players.find_one({"user_id": member["user_id"]}, {"_id": 0, "username": 1, "level": 1, "class": 1})
            if mp:
                members_info.append({
                    **member,
                    "level": mp.get("level", 1),
                    "class": mp.get("class", "BREACHER")
                })
        guild["members_info"] = sorted(members_info, key=lambda x: x.get("level", 0), reverse=True)
    
    return {"guild": guild}

# ==================== ROUTES ÉVÉNEMENTS ====================

@api_router.get("/events/current")
async def get_current_event():
    now = datetime.now(timezone.utc)
    current_hour = now.hour
    
    # Chercher un événement actif
    for event_template in WORLD_EVENTS:
        if current_hour in event_template["hours"]:
            event_key = f"{event_template['id']}_{now.strftime('%Y%m%d_%H')}"
            
            event = await db.world_events.find_one({"event_key": event_key}, {"_id": 0})
            if not event:
                event = {
                    "event_key": event_key,
                    "event_id": event_template["id"],
                    "name": event_template["name"],
                    "desc": event_template["desc"],
                    "hp": event_template["hp_base"],
                    "max_hp": event_template["hp_base"],
                    "rewards": event_template["rewards"],
                    "contributions": [],
                    "claimed": [],
                    "active": True,
                    "started_at": now.isoformat()
                }
                await db.world_events.insert_one(event)
                event.pop("_id", None)
            
            time_remaining = 3600 - (now.minute * 60 + now.second)
            return {"event": event, "time_remaining": time_remaining, "active": True}
    
    # Prochain événement
    next_event = None
    min_wait = 25 * 3600
    for event_template in WORLD_EVENTS:
        for hour in event_template["hours"]:
            wait = (hour - current_hour) % 24
            if wait == 0:
                wait = 24
            wait_secs = wait * 3600 - now.minute * 60 - now.second
            if wait_secs < min_wait:
                min_wait = wait_secs
                next_event = event_template
    
    return {"event": None, "next_event": next_event, "time_until_next": min_wait, "active": False}

@api_router.post("/events/attack")
async def attack_event(input: EventAttackInput, user: dict = Depends(get_current_user)):
    player = await db.players.find_one({"user_id": user["_id"]})
    if not player:
        raise HTTPException(status_code=404, detail="Joueur non trouvé")
    
    now = datetime.now(timezone.utc)
    current_hour = now.hour
    
    # Vérifier que l'événement est actif
    event_template = None
    for et in WORLD_EVENTS:
        if et["id"] == input.event_id and current_hour in et["hours"]:
            event_template = et
            break
    
    if not event_template:
        raise HTTPException(status_code=400, detail="Événement pas actif")
    
    event_key = f"{input.event_id}_{now.strftime('%Y%m%d_%H')}"
    event = await db.world_events.find_one({"event_key": event_key})
    
    if not event:
        raise HTTPException(status_code=404, detail="Événement non trouvé")
    
    if event["hp"] <= 0:
        raise HTTPException(status_code=400, detail="Boss déjà vaincu !")
    
    damage = min(input.damage, 10000000)
    new_hp = max(0, event["hp"] - damage)
    
    # Mise à jour contribution
    user_contrib = next((c for c in event.get("contributions", []) if c["user_id"] == user["_id"]), None)
    if user_contrib:
        await db.world_events.update_one(
            {"event_key": event_key, "contributions.user_id": user["_id"]},
            {"$inc": {"contributions.$.damage": damage}, "$set": {"hp": new_hp}}
        )
    else:
        await db.world_events.update_one(
            {"event_key": event_key},
            {
                "$push": {"contributions": {"user_id": user["_id"], "username": player["username"], "damage": damage}},
                "$set": {"hp": new_hp}
            }
        )
    
    # Contrib guilde
    if player.get("guild_id"):
        await db.guilds.update_one({"id": player["guild_id"]}, {"$inc": {"total_damage": damage}})
    
    defeated = new_hp <= 0
    if defeated:
        await db.world_events.update_one({"event_key": event_key}, {"$set": {"active": False}})
    
    return {"ok": True, "damage": damage, "boss_hp": new_hp, "defeated": defeated}

@api_router.post("/events/claim")
async def claim_event(event_id: str, user: dict = Depends(get_current_user)):
    """Réclamer les récompenses d'un événement terminé"""
    player = await db.players.find_one({"user_id": user["_id"]})
    if not player:
        raise HTTPException(status_code=404, detail="Joueur non trouvé")
    
    now = datetime.now(timezone.utc)
    event_key = f"{event_id}_{now.strftime('%Y%m%d_%H')}"
    event = await db.world_events.find_one({"event_key": event_key})
    
    if not event:
        raise HTTPException(status_code=404, detail="Événement non trouvé")
    
    if event["hp"] > 0:
        raise HTTPException(status_code=400, detail="Boss pas encore vaincu")
    
    if user["_id"] in event.get("claimed", []):
        raise HTTPException(status_code=400, detail="Déjà réclamé")
    
    user_contrib = next((c for c in event.get("contributions", []) if c["user_id"] == user["_id"]), None)
    if not user_contrib:
        raise HTTPException(status_code=400, detail="Vous n'avez pas participé")
    
    # Calcul récompenses proportionnelles
    total_dmg = sum(c["damage"] for c in event.get("contributions", []))
    share = user_contrib["damage"] / total_dmg if total_dmg > 0 else 0
    cr_reward = int(event["rewards"]["cr"] * max(0.05, share))
    
    # Item événement
    event_item = generate_item(player["level"], player["current_zone"], False, True, event["rewards"]["grade"])
    
    await db.world_events.update_one({"event_key": event_key}, {"$push": {"claimed": user["_id"]}})
    
    update = {"$inc": {"credits": cr_reward}}
    if len(player.get("inventory", [])) < 200:
        update["$push"] = {"inventory": event_item}
    
    await db.players.update_one({"user_id": user["_id"]}, update)
    
    return {"ok": True, "cr_reward": cr_reward, "item": event_item}

# ==================== ROUTES CLASSEMENT ====================

@api_router.get("/leaderboard/players")
async def get_player_leaderboard():
    players = await db.players.find(
        {},
        {"_id": 0, "username": 1, "level": 1, "class": 1, "kills": 1, "total_damage": 1, "prestige": 1, "guild_id": 1}
    ).sort("level", -1).limit(50).to_list(50)
    return {"players": players}

@api_router.get("/leaderboard/guilds")
async def get_guild_leaderboard():
    guilds = await db.guilds.find(
        {},
        {"_id": 0, "name": 1, "tag": 1, "level": 1, "total_damage": 1, "total_kills": 1, "members": 1}
    ).sort("level", -1).limit(50).to_list(50)
    for g in guilds:
        g["member_count"] = len(g.get("members", []))
        g.pop("members", None)
    return {"guilds": guilds}

# ==================== ROUTES DONNÉES JEU ====================

@api_router.get("/game/classes")
async def get_classes():
    return {"classes": CLASSES}

@api_router.get("/game/zones")
async def get_zones():
    return {"zones": ZONES}

@api_router.get("/game/rarities")
async def get_rarities():
    return {"rarities": RARITIES}

@api_router.get("/game/skills")
async def get_skills():
    return {"skills": SKILLS}

# Include router
app.include_router(api_router)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
