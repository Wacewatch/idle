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

mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

JWT_SECRET = os.environ.get("JWT_SECRET", secrets.token_hex(32))
JWT_ALGORITHM = "HS256"

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ==================== CONSTANTES JEU (TOUT EN FRANÇAIS) ====================

CLASSES = {
    "BRISEUR": {"name": "Briseur", "desc": "Attaque brute et dégâts critiques dévastateurs", "icon": "⚔", 
                "stats": {"atk": 20, "def": 6, "hp": 200, "spd": 1.0, "crit": 15, "crit_dmg": 175}},
    "GARDIEN": {"name": "Gardien", "desc": "Tank ultime avec régénération et boucliers", "icon": "🛡",
                "stats": {"atk": 8, "def": 22, "hp": 350, "spd": 0.75, "crit": 5, "crit_dmg": 125, "regen": 10, "barriere": 50}},
    "FANTOME": {"name": "Fantôme", "desc": "Assassin furtif avec évasion et critiques mortels", "icon": "👁",
                "stats": {"atk": 14, "def": 5, "hp": 140, "spd": 1.5, "crit": 25, "crit_dmg": 220, "evasion": 25}},
    "CHIFFREUR": {"name": "Chiffreur", "desc": "Spécialiste XP et crédits, collecteur de ressources", "icon": "∑",
                  "stats": {"atk": 10, "def": 10, "hp": 220, "spd": 1.0, "crit": 8, "crit_dmg": 150, "bonus_xp": 30, "bonus_cr": 30}},
    "COUREUR": {"name": "Coureur", "desc": "Équilibré avec bonus de drop et vitesse", "icon": "⚡",
                "stats": {"atk": 15, "def": 12, "hp": 240, "spd": 1.2, "crit": 12, "crit_dmg": 160, "taux_drop": 20}},
    "ARCHITECTE": {"name": "Architecte", "desc": "Survivaliste avec vol de vie et épines", "icon": "🏗",
                   "stats": {"atk": 12, "def": 15, "hp": 280, "spd": 0.85, "crit": 8, "crit_dmg": 145, "vol_vie": 10, "epines": 20}},
}

# 8 Slots d'équipement (comme Idle Hacking)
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

# Zones d'intrusion (inspiré Idle Hacking)
ZONES = [
    {"id": 0, "name": "Serveur PME", "tier": 1, "hp_base": 100, "xp": 15, "cr": 10, "desc": "Sécurité obsolète, cible facile", 
     "bonus_rarete": 1.0, "bonus_cr": 1.0, "softcap_kills": 100},
    {"id": 1, "name": "Réseau Commercial", "tier": 1, "hp_base": 400, "xp": 45, "cr": 35, "desc": "Boutiques en ligne, données clients",
     "bonus_rarete": 1.1, "bonus_cr": 1.1, "softcap_kills": 150},
    {"id": 2, "name": "Réseau Corporatif", "tier": 2, "hp_base": 1500, "xp": 150, "cr": 120, "desc": "Sécurité IDS et monitoring SOC",
     "bonus_rarete": 1.25, "bonus_cr": 1.2, "softcap_kills": 200},
    {"id": 3, "name": "Datacenter", "tier": 2, "hp_base": 6000, "xp": 500, "cr": 400, "desc": "Infrastructure blindée, réponse automatisée",
     "bonus_rarete": 1.4, "bonus_cr": 1.35, "softcap_kills": 300},
    {"id": 4, "name": "Réseau Militaire", "tier": 3, "hp_base": 25000, "xp": 1800, "cr": 1500, "desc": "Défenses de niveau gouvernemental",
     "bonus_rarete": 1.6, "bonus_cr": 1.5, "softcap_kills": 400},
    {"id": 5, "name": "Orbite Satellite", "tier": 3, "hp_base": 100000, "xp": 6000, "cr": 5000, "desc": "Systèmes spatiaux classifiés",
     "bonus_rarete": 1.8, "bonus_cr": 1.7, "softcap_kills": 500},
    {"id": 6, "name": "IA Centrale", "tier": 4, "hp_base": 400000, "xp": 20000, "cr": 18000, "desc": "Noyau de conscience artificielle",
     "bonus_rarete": 2.0, "bonus_cr": 2.0, "softcap_kills": 750},
    {"id": 7, "name": "Vide Numérique", "tier": 4, "hp_base": 1500000, "xp": 75000, "cr": 65000, "desc": "L'infini digital — pas de limite",
     "bonus_rarete": 2.5, "bonus_cr": 2.5, "softcap_kills": 0, "infinite": True},
]

# Raretés
RARETES = {
    "REBUT": {"name": "Rebut", "color": "#556070", "poids": 45, "affixes": 0, "mult": 0.5, "tier_max": 3},
    "COMMUN": {"name": "Commun", "color": "#9aaabb", "poids": 30, "affixes": 1, "mult": 1.0, "tier_max": 5},
    "PEU_COMMUN": {"name": "Peu Commun", "color": "#4caf6e", "poids": 15, "affixes": 2, "mult": 1.4, "tier_max": 7},
    "RARE": {"name": "Rare", "color": "#3d8bff", "poids": 7, "affixes": 3, "mult": 2.0, "tier_max": 9},
    "EPIQUE": {"name": "Épique", "color": "#b44fff", "poids": 2.3, "affixes": 4, "mult": 3.0, "tier_max": 10},
    "LEGENDAIRE": {"name": "Légendaire", "color": "#ff9500", "poids": 0.6, "affixes": 5, "mult": 5.0, "tier_max": 10},
    "MYTHIQUE": {"name": "Mythique", "color": "#ff2d55", "poids": 0.1, "affixes": 6, "mult": 8.0, "tier_max": 10},
}

# Préfixes d'items
PREFIXES = ["Immortel", "Cataclysmique", "Monolithique", "Dévastateur", "Spectral", "Quantique", "Abyssal", 
            "Terminal", "Omniscient", "Fantomatique", "Renforcé", "Guidé", "Aligné", "Brutal", "Ravageur",
            "Citadelle", "Fortifié", "Précis", "Véloce", "Alerte", "Décadent", "Corrompu", "Pointu", "Gardé"]

SUFFIXES = ["de Vélocité", "de Létalité", "de Force", "de Corruption", "de Précision", "de Ciblage", 
            "de Ponction", "d'Oblitération", "d'Infection", "de Non-Détection", "de Pointes", "de Barbes",
            "du Titan", "de Pénétration", "de Santé", "du Vide", "de Singularité", "des Ombres"]

# Pool d'affixes avec tiers (T1-T10)
AFFIXES = [
    {"id": "atk", "name": "Dégâts d'Attaque", "fmt": "%", "tiers": [2, 4, 6, 8, 11, 14, 18, 22, 27, 35]},
    {"id": "def", "name": "Défense", "fmt": "%", "tiers": [2, 4, 6, 8, 11, 14, 18, 22, 27, 35]},
    {"id": "hp", "name": "PV Max", "fmt": "flat", "tiers": [15, 30, 50, 80, 120, 170, 230, 300, 400, 550]},
    {"id": "spd", "name": "Vitesse ATK", "fmt": "%", "tiers": [1, 2, 3, 5, 7, 9, 12, 15, 19, 25]},
    {"id": "crit", "name": "Chance Critique", "fmt": "%", "tiers": [1, 2, 3, 4, 6, 8, 10, 13, 16, 20]},
    {"id": "crit_dmg", "name": "Dégâts Critiques", "fmt": "%", "tiers": [5, 10, 16, 22, 30, 40, 52, 66, 82, 100]},
    {"id": "pen", "name": "Pénétration Armure", "fmt": "%", "tiers": [1, 2, 3, 5, 7, 9, 12, 15, 19, 25]},
    {"id": "evasion", "name": "Évasion", "fmt": "%", "tiers": [1, 2, 3, 4, 6, 8, 10, 13, 16, 20]},
    {"id": "vol_vie", "name": "Vol de Vie", "fmt": "%", "tiers": [0.5, 1, 1.5, 2, 3, 4, 5, 6.5, 8, 10]},
    {"id": "regen", "name": "Régénération", "fmt": "flat", "tiers": [1, 2, 4, 6, 9, 13, 18, 25, 35, 50]},
    {"id": "barriere", "name": "Barrière", "fmt": "flat", "tiers": [5, 12, 22, 35, 55, 80, 115, 160, 220, 300]},
    {"id": "epines", "name": "Épines", "fmt": "flat", "tiers": [2, 5, 10, 18, 30, 48, 72, 105, 150, 210]},
    {"id": "bonus_xp", "name": "Bonus XP Global", "fmt": "%", "tiers": [1, 2, 4, 6, 9, 12, 16, 21, 27, 35]},
    {"id": "bonus_cr", "name": "Bonus Crédits", "fmt": "%", "tiers": [1, 2, 4, 6, 9, 12, 16, 21, 27, 35]},
    {"id": "taux_drop", "name": "Taux de Drop", "fmt": "%", "tiers": [0.5, 1, 1.5, 2.5, 4, 6, 8, 11, 15, 20]},
]

# Activités de ressources (comme CODE, COMPUTE, MINE, SNIFF)
ACTIVITES = {
    "codage": {"name": "Codage", "desc": "Écriture de snippets de code", "ressource": "snippets", "xp_mult": 1.0},
    "calcul": {"name": "Calcul", "desc": "Traitement de cycles CPU", "ressource": "cycles", "xp_mult": 0.8},
    "minage": {"name": "Minage", "desc": "Extraction de hashes crypto", "ressource": "hashes", "xp_mult": 0.6},
    "sniff": {"name": "Sniff", "desc": "Capture de packets réseau", "ressource": "packets", "xp_mult": 0.4},
}

# Boss événements
EVENTS = [
    {"id": "pare_feu_bancaire", "name": "PARE-FEU BANCAIRE", "desc": "Le firewall de la banque centrale s'est réveillé !", 
     "hp_base": 5000000, "heures": [0, 12]},
    {"id": "ia_hostile", "name": "IA HOSTILE", "desc": "Une intelligence artificielle corrompue attaque le réseau !", 
     "hp_base": 3000000, "heures": [6, 18]},
    {"id": "virus_quantique", "name": "VIRUS QUANTIQUE", "desc": "Un virus d'origine inconnue se propage !", 
     "hp_base": 4000000, "heures": [3, 15]},
    {"id": "sentinelle_nexus", "name": "SENTINELLE NEXUS", "desc": "La gardienne du Nexus central est activée !", 
     "hp_base": 6000000, "heures": [9, 21]},
]

ENEMY_NAMES = ["Bot", "Drone", "Sentinelle", "Gardien", "Agent", "Exécuteur", "Chasseur", "Faucheur", "Titan", "Suzerain"]
ENEMY_PREFIXES = ["Volatile", "Chiffré", "Blindé", "Explosif", "Silencieux", "Fortifié", "Miroir", "Traqué", "Rogue", "Corrompu"]

# ==================== HELPERS ====================

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))

def create_access_token(user_id: str, email: str) -> str:
    payload = {"sub": user_id, "email": email, "exp": datetime.now(timezone.utc) + timedelta(hours=24), "type": "access"}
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
        user = await db.users.find_one({"_id": ObjectId(payload["sub"])})
        if not user:
            raise HTTPException(status_code=401, detail="Utilisateur non trouvé")
        return {**user, "_id": str(user["_id"])}
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expiré")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Token invalide")

def xp_pour_niveau(niveau: int) -> int:
    return int(1000 * (niveau ** 1.35))

def generer_item(niveau_joueur: int, zone_id: int = 0, boss: bool = False, event: bool = False) -> dict:
    """Génère un item avec le système de tiers comme Idle Hacking"""
    # Rareté
    roll = random.random() * 100
    if boss: roll *= 0.3
    if event: roll *= 0.15
    
    cumul = 0
    rarete_key = "COMMUN"
    for key, r in RARETES.items():
        cumul += r["poids"]
        if roll <= cumul:
            rarete_key = key
            break
    
    rarete = RARETES[rarete_key]
    slot_key = random.choice(list(SLOTS.keys()))
    slot = SLOTS[slot_key]
    
    # Niveau item (ratio similaire à Idle Hacking)
    zone = ZONES[min(zone_id, len(ZONES)-1)]
    base_ilvl = niveau_joueur + zone_id * 5
    ilvl = max(1, base_ilvl + random.randint(-10, 30))
    ratio = round(1.0 + random.random() * 0.5, 2)
    niveau_requis = max(1, int(ilvl * 0.8))
    stabilite = random.randint(0, 30)
    
    # Stat implicite
    stat_base_id = slot["stat_base"]
    affix_data = next((a for a in AFFIXES if a["id"] == stat_base_id), AFFIXES[0])
    tier_implicite = min(rarete["tier_max"], max(1, int(ilvl / 80) + random.randint(1, 3)))
    valeur_implicite = affix_data["tiers"][min(tier_implicite-1, 9)] * rarete["mult"]
    
    # Affixes avec tiers
    affixes = []
    pool = AFFIXES.copy()
    random.shuffle(pool)
    for i in range(rarete["affixes"]):
        if i >= len(pool): break
        af = pool[i]
        tier = min(rarete["tier_max"], max(1, int(ilvl / 100) + random.randint(1, 4)))
        val = af["tiers"][min(tier-1, 9)] * (0.8 + random.random() * 0.4)
        affixes.append({
            "id": af["id"],
            "name": af["name"],
            "tier": tier,
            "valeur": round(val, 2),
            "fmt": af["fmt"]
        })
    
    # Nom
    prefix = random.choice(PREFIXES)
    suffix = random.choice(SUFFIXES)
    nom = f"{prefix} {slot['name']} {suffix}"
    
    return {
        "id": secrets.token_hex(8),
        "nom": nom,
        "slot": slot_key,
        "slot_nom": slot["name"],
        "slot_icon": slot["icon"],
        "rarete": rarete_key,
        "rarete_nom": rarete["name"],
        "rarete_color": rarete["color"],
        "ilvl": ilvl,
        "ratio": ratio,
        "niveau_requis": niveau_requis,
        "stabilite": stabilite,
        "stat_implicite": {
            "id": stat_base_id,
            "name": affix_data["name"],
            "valeur": round(valeur_implicite, 2),
            "fmt": affix_data["fmt"]
        },
        "affixes": affixes,
        "boss_drop": boss,
        "event_drop": event,
        "cree_le": datetime.now(timezone.utc).isoformat()
    }

def calculer_stats(joueur: dict) -> dict:
    classe = CLASSES.get(joueur.get("classe", "BRISEUR"), CLASSES["BRISEUR"])
    stats = classe["stats"].copy()
    
    niveau = joueur.get("niveau", 1)
    prestige = joueur.get("prestige", 0)
    mult_prestige = 1 + prestige * 0.15
    
    stats["atk"] = (stats.get("atk", 10) + niveau * 2) * mult_prestige
    stats["def"] = (stats.get("def", 5) + niveau * 1) * mult_prestige
    stats["hp"] = (stats.get("hp", 200) + niveau * 25) * mult_prestige
    stats["hp_max"] = stats["hp"]
    
    for s in ["spd", "crit", "crit_dmg", "evasion", "vol_vie", "epines", "regen", "taux_drop", "bonus_xp", "bonus_cr", "pen", "barriere"]:
        if s not in stats: stats[s] = 0
    
    # Équipement
    for slot, item in joueur.get("equipement", {}).items():
        if item:
            imp = item.get("stat_implicite", {})
            if imp.get("id") in stats:
                stats[imp["id"]] += imp.get("valeur", 0)
            for af in item.get("affixes", []):
                if af["id"] in stats:
                    stats[af["id"]] += af["valeur"]
    
    for k in stats:
        if isinstance(stats[k], float):
            stats[k] = round(stats[k], 2)
    
    return stats

def generer_ennemi(zone_id: int, niveau: int, boss: bool = False) -> dict:
    zone = ZONES[min(zone_id, len(ZONES)-1)]
    nom = f"{random.choice(ENEMY_PREFIXES)} {random.choice(ENEMY_NAMES)}"
    scale = 1 + (niveau - 1) * 0.12 + zone_id * 0.4
    hp = int(zone["hp_base"] * scale * (15 if boss else 1))
    return {
        "nom": f"⚠ BOSS — {nom}" if boss else nom,
        "hp": hp,
        "hp_max": hp,
        "atk": int(8 + zone_id * 4 + niveau * 1.5) * (3 if boss else 1),
        "boss": boss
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
    classe: str

class EquipInput(BaseModel):
    item_id: str

class SyncCombatInput(BaseModel):
    kills: int = 0
    damage: int = 0
    boss: bool = False
    streak: int = 0

class AttaqueEventInput(BaseModel):
    event_id: str
    damage: int

class GuildInput(BaseModel):
    nom: str
    description: Optional[str] = ""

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
    if await db.users.find_one({"email": email}):
        raise HTTPException(400, "Email déjà enregistré")
    
    result = await db.users.insert_one({
        "email": email, "username": inp.username,
        "password_hash": hash_password(inp.password),
        "cree_le": datetime.now(timezone.utc).isoformat()
    })
    uid = str(result.inserted_id)
    token = create_access_token(uid, email)
    response.set_cookie("access_token", token, httponly=True, samesite="lax", max_age=86400, path="/")
    return {"id": uid, "email": email, "username": inp.username}

@api.post("/auth/login")
async def login(inp: LoginInput, response: Response):
    email = inp.email.lower()
    user = await db.users.find_one({"email": email})
    if not user or not verify_password(inp.password, user["password_hash"]):
        raise HTTPException(401, "Email ou mot de passe incorrect")
    
    uid = str(user["_id"])
    token = create_access_token(uid, email)
    response.set_cookie("access_token", token, httponly=True, samesite="lax", max_age=86400, path="/")
    return {"id": uid, "email": email, "username": user.get("username", "")}

@api.post("/auth/logout")
async def logout(response: Response):
    response.delete_cookie("access_token", path="/")
    return {"ok": True}

@api.get("/auth/me")
async def me(user: dict = Depends(get_current_user)):
    return {"id": user["_id"], "email": user["email"], "username": user.get("username", "")}

# ==================== JOUEUR ====================

@api.get("/joueur")
async def get_joueur(user: dict = Depends(get_current_user)):
    j = await db.joueurs.find_one({"user_id": user["_id"]}, {"_id": 0})
    if not j:
        return {"existe": False}
    j["stats"] = calculer_stats(j)
    return {"existe": True, "joueur": j}

@api.post("/joueur/creer")
async def creer_joueur(inp: CreateCharacterInput, user: dict = Depends(get_current_user)):
    if await db.joueurs.find_one({"user_id": user["_id"]}):
        raise HTTPException(400, "Personnage existant")
    if inp.classe not in CLASSES:
        raise HTTPException(400, "Classe invalide")
    
    doc = {
        "user_id": user["_id"],
        "pseudo": user.get("username", "Opérateur"),
        "classe": inp.classe,
        "niveau": 1,
        "xp": 0,
        "xp_prochain": xp_pour_niveau(2),
        "prestige": 0,
        "credits": 1000,
        "chips": 0,
        "hackcoin": 0,
        "zone_actuelle": 0,
        "kills": 0,
        "boss_kills": 0,
        "damage_total": 0,
        "streak": 0,
        "inventaire": [],
        "equipement": {slot: None for slot in SLOTS.keys()},
        "ressources": {"snippets": 0, "cycles": 0, "hashes": 0, "packets": 0},
        "activites": {k: {"niveau": 1, "xp": 0, "xp_prochain": 100, "active": False} for k in ACTIVITES.keys()},
        "guilde_id": None,
        "derniere_synchro": datetime.now(timezone.utc).isoformat(),
        "cree_le": datetime.now(timezone.utc).isoformat()
    }
    await db.joueurs.insert_one(doc)
    
    # Item de départ
    item = generer_item(1, 0)
    await db.joueurs.update_one({"user_id": user["_id"]}, {"$push": {"inventaire": item}})
    doc["inventaire"] = [item]
    doc["stats"] = calculer_stats(doc)
    return {"ok": True, "joueur": {k: v for k, v in doc.items() if k != "_id"}}

@api.post("/joueur/sync-combat")
async def sync_combat(inp: SyncCombatInput, user: dict = Depends(get_current_user)):
    j = await db.joueurs.find_one({"user_id": user["_id"]})
    if not j:
        raise HTTPException(404, "Joueur non trouvé")
    
    stats = calculer_stats(j)
    zone = ZONES[min(j["zone_actuelle"], len(ZONES)-1)]
    
    kills = min(inp.kills, 10000)
    dmg = min(inp.damage, 9999999999)
    
    mult_xp = 1 + stats.get("bonus_xp", 0) / 100
    mult_cr = 1 + stats.get("bonus_cr", 0) / 100
    mult_boss = 15 if inp.boss else 1
    
    xp_gain = int(zone["xp"] * max(1, kills) * mult_xp * mult_boss)
    cr_gain = int(zone["cr"] * max(1, kills) * mult_cr * mult_boss)
    
    # Level up
    new_xp = j["xp"] + xp_gain
    new_niveau = j["niveau"]
    xp_next = j["xp_prochain"]
    leveled = False
    
    while new_xp >= xp_next:
        new_xp -= xp_next
        new_niveau += 1
        xp_next = xp_pour_niveau(new_niveau + 1)
        leveled = True
    
    # Drops
    drops = []
    chance = 6 + stats.get("taux_drop", 0)
    chance *= zone.get("bonus_rarete", 1.0)
    for _ in range(min(kills + (1 if inp.boss else 0), 100)):
        if len(j.get("inventaire", [])) >= 100: break
        if random.randint(0, 999) < chance * 10:
            drops.append(generer_item(j["niveau"], j["zone_actuelle"], inp.boss))
            if len(drops) >= 8: break
    
    update = {
        "$set": {"xp": new_xp, "niveau": new_niveau, "xp_prochain": xp_next, 
                 "streak": max(inp.streak, j.get("streak", 0)),
                 "derniere_synchro": datetime.now(timezone.utc).isoformat()},
        "$inc": {"kills": kills, "damage_total": dmg, "credits": cr_gain, "chips": kills // 10}
    }
    if inp.boss:
        update["$inc"]["boss_kills"] = 1
    if drops:
        update["$push"] = {"inventaire": {"$each": drops}}
    
    await db.joueurs.update_one({"user_id": user["_id"]}, update)
    
    if j.get("guilde_id"):
        await db.guildes.update_one({"id": j["guilde_id"]}, {"$inc": {"damage_total": dmg, "kills_total": kills}})
    
    return {"ok": True, "xp_gain": xp_gain, "cr_gain": cr_gain, "niveau_up": new_niveau if leveled else None, "drops": drops}

@api.post("/joueur/changer-zone")
async def changer_zone(zone_id: int, user: dict = Depends(get_current_user)):
    if zone_id < 0 or zone_id >= len(ZONES):
        raise HTTPException(400, "Zone invalide")
    await db.joueurs.update_one({"user_id": user["_id"]}, {"$set": {"zone_actuelle": zone_id, "streak": 0}})
    return {"ok": True, "zone": ZONES[zone_id]}

@api.post("/joueur/equiper")
async def equiper(inp: EquipInput, user: dict = Depends(get_current_user)):
    j = await db.joueurs.find_one({"user_id": user["_id"]})
    if not j:
        raise HTTPException(404, "Joueur non trouvé")
    
    item = next((i for i in j.get("inventaire", []) if i["id"] == inp.item_id), None)
    if not item:
        raise HTTPException(404, "Item non trouvé")
    if item.get("niveau_requis", 1) > j["niveau"]:
        raise HTTPException(400, f"Niveau {item['niveau_requis']} requis")
    
    slot = item["slot"]
    ancien = j["equipement"].get(slot)
    new_inv = [i for i in j["inventaire"] if i["id"] != inp.item_id]
    if ancien:
        new_inv.append(ancien)
    
    new_equip = j["equipement"].copy()
    new_equip[slot] = item
    
    await db.joueurs.update_one({"user_id": user["_id"]}, {"$set": {"equipement": new_equip, "inventaire": new_inv}})
    return {"ok": True, "equipement": new_equip, "inventaire": new_inv}

@api.post("/joueur/desequiper")
async def desequiper(slot: str, user: dict = Depends(get_current_user)):
    j = await db.joueurs.find_one({"user_id": user["_id"]})
    if not j:
        raise HTTPException(404, "Joueur non trouvé")
    
    item = j["equipement"].get(slot)
    if not item:
        raise HTTPException(400, "Slot vide")
    if len(j.get("inventaire", [])) >= 100:
        raise HTTPException(400, "Inventaire plein")
    
    new_equip = j["equipement"].copy()
    new_equip[slot] = None
    new_inv = j["inventaire"] + [item]
    
    await db.joueurs.update_one({"user_id": user["_id"]}, {"$set": {"equipement": new_equip, "inventaire": new_inv}})
    return {"ok": True}

@api.post("/joueur/decompiler")
async def decompiler(item_id: str, user: dict = Depends(get_current_user)):
    """Recycler un item (comme DECOMPILE dans Idle Hacking)"""
    j = await db.joueurs.find_one({"user_id": user["_id"]})
    if not j:
        raise HTTPException(404, "Joueur non trouvé")
    
    item = next((i for i in j.get("inventaire", []) if i["id"] == item_id), None)
    if not item:
        raise HTTPException(404, "Item non trouvé")
    
    gains = {"REBUT": 5, "COMMUN": 15, "PEU_COMMUN": 50, "RARE": 200, "EPIQUE": 800, "LEGENDAIRE": 3500, "MYTHIQUE": 15000}
    cr = gains.get(item["rarete"], 10) * max(1, item["ilvl"] // 10)
    chips = gains.get(item["rarete"], 1) // 5
    
    new_inv = [i for i in j["inventaire"] if i["id"] != item_id]
    await db.joueurs.update_one({"user_id": user["_id"]}, {"$set": {"inventaire": new_inv}, "$inc": {"credits": cr, "chips": chips}})
    return {"ok": True, "credits": cr, "chips": chips}

@api.post("/joueur/decompiler-masse")
async def decompiler_masse(rarete: str, user: dict = Depends(get_current_user)):
    j = await db.joueurs.find_one({"user_id": user["_id"]})
    if not j:
        raise HTTPException(404, "Joueur non trouvé")
    
    gains = {"REBUT": 5, "COMMUN": 15, "PEU_COMMUN": 50, "RARE": 200, "EPIQUE": 800, "LEGENDAIRE": 3500, "MYTHIQUE": 15000}
    total_cr = 0
    total_chips = 0
    count = 0
    new_inv = []
    
    for item in j.get("inventaire", []):
        if item["rarete"] == rarete:
            cr = gains.get(item["rarete"], 10) * max(1, item["ilvl"] // 10)
            total_cr += cr
            total_chips += gains.get(item["rarete"], 1) // 5
            count += 1
        else:
            new_inv.append(item)
    
    await db.joueurs.update_one({"user_id": user["_id"]}, {"$set": {"inventaire": new_inv}, "$inc": {"credits": total_cr, "chips": total_chips}})
    return {"ok": True, "decompiles": count, "credits": total_cr, "chips": total_chips}

# ==================== GUILDES ====================

@api.get("/guildes")
async def get_guildes():
    guildes = await db.guildes.find({}, {"_id": 0}).sort("niveau", -1).limit(30).to_list(30)
    for g in guildes:
        g["nb_membres"] = len(g.get("membres", []))
    return {"guildes": guildes}

@api.post("/guilde/creer")
async def creer_guilde(inp: GuildInput, user: dict = Depends(get_current_user)):
    j = await db.joueurs.find_one({"user_id": user["_id"]})
    if not j:
        raise HTTPException(404, "Joueur non trouvé")
    if j.get("guilde_id"):
        raise HTTPException(400, "Déjà dans un syndicat")
    if await db.guildes.find_one({"nom": inp.nom}):
        raise HTTPException(400, "Nom déjà utilisé")
    
    gid = secrets.token_hex(8)
    doc = {
        "id": gid, "nom": inp.nom, "tag": inp.nom[:4].upper(), "description": inp.description,
        "chef_id": user["_id"], "chef_nom": j["pseudo"],
        "membres": [{"user_id": user["_id"], "pseudo": j["pseudo"], "role": "chef", "depuis": datetime.now(timezone.utc).isoformat()}],
        "max_membres": 30, "niveau": 1, "xp": 0,
        "damage_total": 0, "kills_total": 0, "boss_kills": 0,
        "cree_le": datetime.now(timezone.utc).isoformat()
    }
    await db.guildes.insert_one(doc)
    await db.joueurs.update_one({"user_id": user["_id"]}, {"$set": {"guilde_id": gid}})
    return {"ok": True, "guilde": {k: v for k, v in doc.items() if k != "_id"}}

@api.post("/guilde/rejoindre")
async def rejoindre_guilde(guilde_id: str, user: dict = Depends(get_current_user)):
    j = await db.joueurs.find_one({"user_id": user["_id"]})
    if not j:
        raise HTTPException(404, "Joueur non trouvé")
    if j.get("guilde_id"):
        raise HTTPException(400, "Déjà dans un syndicat")
    
    g = await db.guildes.find_one({"id": guilde_id})
    if not g:
        raise HTTPException(404, "Syndicat non trouvé")
    if len(g.get("membres", [])) >= g.get("max_membres", 30):
        raise HTTPException(400, "Syndicat plein")
    
    await db.guildes.update_one({"id": guilde_id}, {
        "$push": {"membres": {"user_id": user["_id"], "pseudo": j["pseudo"], "role": "membre", "depuis": datetime.now(timezone.utc).isoformat()}}
    })
    await db.joueurs.update_one({"user_id": user["_id"]}, {"$set": {"guilde_id": guilde_id}})
    return {"ok": True}

@api.post("/guilde/quitter")
async def quitter_guilde(user: dict = Depends(get_current_user)):
    j = await db.joueurs.find_one({"user_id": user["_id"]})
    if not j or not j.get("guilde_id"):
        raise HTTPException(400, "Pas dans un syndicat")
    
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
    
    await db.joueurs.update_one({"user_id": user["_id"]}, {"$set": {"guilde_id": None}})
    return {"ok": True}

@api.get("/guilde/moi")
async def ma_guilde(user: dict = Depends(get_current_user)):
    j = await db.joueurs.find_one({"user_id": user["_id"]})
    if not j or not j.get("guilde_id"):
        return {"guilde": None}
    g = await db.guildes.find_one({"id": j["guilde_id"]}, {"_id": 0})
    return {"guilde": g}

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
    
    # Prochain
    prochain = None
    attente_min = 25 * 3600
    for ev in EVENTS:
        for hr in ev["heures"]:
            att = (hr - h) % 24
            if att == 0: att = 24
            secs = att * 3600 - now.minute * 60 - now.second
            if secs < attente_min:
                attente_min = secs
                prochain = ev
    
    return {"event": None, "prochain": prochain, "temps_avant": attente_min, "actif": False}

@api.post("/events/attaquer")
async def attaquer_event(inp: AttaqueEventInput, user: dict = Depends(get_current_user)):
    j = await db.joueurs.find_one({"user_id": user["_id"]})
    if not j:
        raise HTTPException(404, "Joueur non trouvé")
    
    now = datetime.now(timezone.utc)
    key = f"{inp.event_id}_{now.strftime('%Y%m%d_%H')}"
    e = await db.events.find_one({"key": key})
    if not e or e["hp"] <= 0:
        raise HTTPException(400, "Boss vaincu ou inactif")
    
    dmg = min(inp.damage, 50000000)
    new_hp = max(0, e["hp"] - dmg)
    
    contrib = next((c for c in e.get("contributions", []) if c["user_id"] == user["_id"]), None)
    if contrib:
        await db.events.update_one({"key": key, "contributions.user_id": user["_id"]}, 
                                   {"$inc": {"contributions.$.damage": dmg}, "$set": {"hp": new_hp}})
    else:
        await db.events.update_one({"key": key}, {
            "$push": {"contributions": {"user_id": user["_id"], "pseudo": j["pseudo"], "damage": dmg}},
            "$set": {"hp": new_hp}
        })
    
    if j.get("guilde_id"):
        await db.guildes.update_one({"id": j["guilde_id"]}, {"$inc": {"damage_total": dmg}})
    
    return {"ok": True, "damage": dmg, "hp_boss": new_hp, "vaincu": new_hp <= 0}

# ==================== CLASSEMENTS ====================

@api.get("/classement/joueurs")
async def classement_joueurs():
    joueurs = await db.joueurs.find({}, {"_id": 0, "pseudo": 1, "niveau": 1, "classe": 1, "kills": 1, "damage_total": 1, "prestige": 1}).sort("niveau", -1).limit(50).to_list(50)
    return {"joueurs": joueurs}

@api.get("/classement/guildes")
async def classement_guildes():
    guildes = await db.guildes.find({}, {"_id": 0, "nom": 1, "tag": 1, "niveau": 1, "damage_total": 1, "membres": 1}).sort("damage_total", -1).limit(50).to_list(50)
    for g in guildes:
        g["nb_membres"] = len(g.get("membres", []))
        g.pop("membres", None)
    return {"guildes": guildes}

# ==================== DONNÉES JEU ====================

@api.get("/jeu/classes")
async def get_classes():
    return {"classes": CLASSES}

@api.get("/jeu/zones")
async def get_zones():
    return {"zones": ZONES}

@api.get("/jeu/raretes")
async def get_raretes():
    return {"raretes": RARETES}

@api.get("/jeu/slots")
async def get_slots():
    return {"slots": SLOTS}

@api.get("/jeu/activites")
async def get_activites():
    return {"activites": ACTIVITES}

app.include_router(api)
app.add_middleware(CORSMiddleware, allow_credentials=True, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
