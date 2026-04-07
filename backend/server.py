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
from pydantic import BaseModel, Field, ConfigDict, EmailStr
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

# ==================== GAME CONSTANTS ====================

CLASSES = {
    "HACKER": {"name": "Hacker", "desc": "Master of offensive data breaches", "stats": {"ATK": 15, "DEF": 5, "HP": 80, "SPD": 1.0, "CRIT": 10, "CRIT_DMG": 150}},
    "NETRUNNER": {"name": "Netrunner", "desc": "Swift digital infiltrator", "stats": {"ATK": 10, "DEF": 5, "HP": 70, "SPD": 1.3, "CRIT": 8, "CRIT_DMG": 140, "XP_BONUS": 15}},
    "CIPHER": {"name": "Cipher", "desc": "Defensive encryption specialist", "stats": {"ATK": 8, "DEF": 12, "HP": 120, "SPD": 0.9, "CRIT": 5, "CRIT_DMG": 130}},
    "GHOST": {"name": "Ghost", "desc": "Invisible assassin of the net", "stats": {"ATK": 12, "DEF": 4, "HP": 60, "SPD": 1.1, "CRIT": 20, "CRIT_DMG": 200, "EVASION": 15}},
    "ARCHITECT": {"name": "Architect", "desc": "Builder of digital fortresses", "stats": {"ATK": 7, "DEF": 8, "HP": 100, "SPD": 0.85, "CRIT": 5, "CRIT_DMG": 130, "REGEN": 3, "DROP_RATE": 10}},
}

ZONES = [
    {"id": 0, "name": "Training Grid", "desc": "Entry-level neural network", "hp_base": 20, "xp": 10, "cr": 5},
    {"id": 1, "name": "Data Mines", "desc": "Abandoned server farms", "hp_base": 50, "xp": 25, "cr": 15},
    {"id": 2, "name": "Corporate Firewall", "desc": "MegaCorp security layer", "hp_base": 120, "xp": 60, "cr": 40},
    {"id": 3, "name": "Black Market Hub", "desc": "Underground data trading", "hp_base": 300, "xp": 150, "cr": 100},
    {"id": 4, "name": "Government Archive", "desc": "Classified intel vaults", "hp_base": 750, "xp": 400, "cr": 250},
    {"id": 5, "name": "Neural Nexus", "desc": "AI consciousness network", "hp_base": 2000, "xp": 1000, "cr": 600},
    {"id": 6, "name": "The Void", "desc": "Infinite digital abyss", "hp_base": 5000, "xp": 2500, "cr": 1500, "infinite": True},
]

RARITIES = {
    "COMMON": {"name": "Common", "color": "#8A8A9E", "weight": 60, "affix_count": 0, "stat_mult": 1.0},
    "UNCOMMON": {"name": "Uncommon", "color": "#00FF41", "weight": 25, "affix_count": 1, "stat_mult": 1.2},
    "RARE": {"name": "Rare", "color": "#00F0FF", "weight": 10, "affix_count": 2, "stat_mult": 1.5},
    "EPIC": {"name": "Epic", "color": "#9D4CDD", "weight": 4, "affix_count": 3, "stat_mult": 2.0},
    "LEGENDARY": {"name": "Legendary", "color": "#FCEE0A", "weight": 0.9, "affix_count": 4, "stat_mult": 3.0},
    "MYTHIC": {"name": "Mythic", "color": "#FF003C", "weight": 0.1, "affix_count": 5, "stat_mult": 5.0},
}

ITEM_TYPES = {
    "CORE": {"name": "Neural Core", "slot": "core", "stat": "ATK"},
    "SHIELD": {"name": "Firewall Shield", "slot": "shield", "stat": "DEF"},
    "IMPLANT": {"name": "Bio Implant", "slot": "implant", "stat": "HP"},
    "BOOSTER": {"name": "Speed Booster", "slot": "booster", "stat": "SPD"},
    "OPTIC": {"name": "Cyber Optic", "slot": "optic", "stat": "CRIT"},
    "AMPLIFIER": {"name": "Damage Amplifier", "slot": "amplifier", "stat": "CRIT_DMG"},
}

AFFIX_POOL = [
    {"name": "Overclocked", "stat": "ATK", "min": 3, "max": 15},
    {"name": "Hardened", "stat": "DEF", "min": 2, "max": 10},
    {"name": "Reinforced", "stat": "HP", "min": 10, "max": 50},
    {"name": "Accelerated", "stat": "SPD", "min": 0.05, "max": 0.2},
    {"name": "Precise", "stat": "CRIT", "min": 2, "max": 8},
    {"name": "Devastating", "stat": "CRIT_DMG", "min": 10, "max": 40},
    {"name": "Vampiric", "stat": "LIFESTEAL", "min": 1, "max": 5},
    {"name": "Reflective", "stat": "THORNS", "min": 2, "max": 8},
    {"name": "Evasive", "stat": "EVASION", "min": 2, "max": 10},
    {"name": "Regenerative", "stat": "REGEN", "min": 1, "max": 5},
    {"name": "Prosperous", "stat": "DROP_RATE", "min": 3, "max": 15},
    {"name": "Enlightened", "stat": "XP_BONUS", "min": 3, "max": 15},
]

ENEMY_PREFIXES = ["Corrupted", "Rogue", "Infected", "Hostile", "Volatile", "Encrypted", "Shadow", "Phantom", "Viral", "Malware"]
ENEMY_NAMES = ["Bot", "Drone", "Sentinel", "Guardian", "Watcher", "Enforcer", "Hunter", "Reaper", "Titan", "Overlord"]

WORLD_EVENTS = [
    {"id": "breach_titan", "name": "BREACH TITAN", "desc": "Massive firewall construct", "hp_base": 1000000, "hours": [8, 14, 20]},
    {"id": "data_leviathan", "name": "DATA LEVIATHAN", "desc": "Ancient data entity", "hp_base": 2000000, "hours": [10, 16, 22]},
    {"id": "void_king", "name": "VOID KING", "desc": "Ruler of the digital abyss", "hp_base": 5000000, "hours": [12, 18, 0]},
]

# ==================== HELPER FUNCTIONS ====================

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
        raise HTTPException(status_code=401, detail="Not authenticated")
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        if payload.get("type") != "access":
            raise HTTPException(status_code=401, detail="Invalid token type")
        user = await db.users.find_one({"_id": ObjectId(payload["sub"])})
        if not user:
            raise HTTPException(status_code=401, detail="User not found")
        return {**user, "_id": str(user["_id"])}
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

def generate_item(player_level: int, zone_id: int = 0, boss_drop: bool = False) -> dict:
    """Generate a random item with stats and affixes"""
    # Determine rarity
    roll = random.random() * 100
    if boss_drop:
        roll = roll * 0.5  # Better drops from bosses
    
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
    
    # Calculate item level
    ilvl = max(1, player_level + random.randint(-2, 5) + zone_id * 2)
    
    # Base stat value
    base_stat_value = round(5 * rarity["stat_mult"] * (1 + ilvl * 0.1), 1)
    
    # Generate affixes
    affixes = []
    affix_pool = AFFIX_POOL.copy()
    random.shuffle(affix_pool)
    for i in range(rarity["affix_count"]):
        if i < len(affix_pool):
            affix = affix_pool[i]
            value = round(random.uniform(affix["min"], affix["max"]) * rarity["stat_mult"], 2)
            affixes.append({"name": affix["name"], "stat": affix["stat"], "value": value})
    
    # Generate unique name
    prefix = random.choice(["Neural", "Cyber", "Quantum", "Void", "Shadow", "Plasma", "Nano", "Hyper"])
    suffix = random.choice(["Mk-" + str(random.randint(1, 99)), "Prime", "Ultra", "X", "Zero", "Alpha", "Omega"])
    
    return {
        "id": secrets.token_hex(8),
        "name": f"{prefix} {item_type['name']} {suffix}",
        "type": item_type_key,
        "slot": item_type["slot"],
        "rarity": rarity_key,
        "ilvl": ilvl,
        "base_stat": item_type["stat"],
        "base_value": base_stat_value,
        "affixes": affixes,
        "created_at": datetime.now(timezone.utc).isoformat()
    }

def calculate_player_stats(player: dict) -> dict:
    """Calculate total player stats including equipment bonuses"""
    class_data = CLASSES.get(player.get("class", "HACKER"), CLASSES["HACKER"])
    base_stats = class_data["stats"].copy()
    
    # Level scaling
    level = player.get("level", 1)
    base_stats["ATK"] = base_stats.get("ATK", 10) + level * 2
    base_stats["DEF"] = base_stats.get("DEF", 5) + level * 1
    base_stats["HP"] = base_stats.get("HP", 100) + level * 10
    base_stats["MAX_HP"] = base_stats["HP"]
    
    # Default stats
    for stat in ["SPD", "CRIT", "CRIT_DMG", "EVASION", "LIFESTEAL", "THORNS", "REGEN", "DROP_RATE", "XP_BONUS"]:
        if stat not in base_stats:
            base_stats[stat] = 0
    
    # Apply equipment bonuses
    equipment = player.get("equipment", {})
    for slot, item in equipment.items():
        if item:
            base_stats[item["base_stat"]] = base_stats.get(item["base_stat"], 0) + item["base_value"]
            for affix in item.get("affixes", []):
                base_stats[affix["stat"]] = base_stats.get(affix["stat"], 0) + affix["value"]
    
    return base_stats

def generate_enemy(zone_id: int, player_level: int, is_boss: bool = False) -> dict:
    """Generate an enemy for combat"""
    zone = ZONES[min(zone_id, len(ZONES) - 1)]
    prefix = random.choice(ENEMY_PREFIXES)
    name = random.choice(ENEMY_NAMES)
    
    level_mult = 1 + player_level * 0.1
    zone_mult = 1 + zone_id * 0.5
    
    if is_boss:
        hp = int(zone["hp_base"] * level_mult * zone_mult * 10)
        return {"name": f"[BOSS] {prefix} {name}", "hp": hp, "max_hp": hp, "atk": int(5 + zone_id * 3 + player_level), "is_boss": True}
    
    hp = int(zone["hp_base"] * level_mult * zone_mult)
    return {"name": f"{prefix} {name}", "hp": hp, "max_hp": hp, "atk": int(3 + zone_id * 2 + player_level * 0.5), "is_boss": False}

def calculate_xp_for_level(level: int) -> int:
    """Calculate XP required for a specific level"""
    return int(100 * (level ** 1.5))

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
    slot: str

class GuildCreateInput(BaseModel):
    name: str
    description: Optional[str] = ""

class GuildJoinInput(BaseModel):
    guild_id: str

class EventDamageInput(BaseModel):
    event_id: str
    damage: int

# ==================== APP SETUP ====================

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await db.users.create_index("email", unique=True)
    await db.players.create_index("user_id", unique=True)
    await db.guilds.create_index("name", unique=True)
    await db.world_events.create_index("event_id")
    logger.info("Database indexes created")
    yield
    # Shutdown
    client.close()

app = FastAPI(lifespan=lifespan)
api_router = APIRouter(prefix="/api")

# ==================== AUTH ROUTES ====================

@api_router.post("/auth/register")
async def register(input: RegisterInput, response: Response):
    email = input.email.lower()
    existing = await db.users.find_one({"email": email})
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    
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
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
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

# ==================== PLAYER ROUTES ====================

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
        raise HTTPException(status_code=400, detail="Player already exists")
    
    if input.player_class not in CLASSES:
        raise HTTPException(status_code=400, detail="Invalid class")
    
    player_doc = {
        "user_id": user["_id"],
        "username": user.get("username", "Player"),
        "class": input.player_class,
        "level": 1,
        "xp": 0,
        "xp_to_next": calculate_xp_for_level(2),
        "credits": 100,
        "current_zone": 0,
        "kills": 0,
        "total_damage": 0,
        "inventory": [],
        "equipment": {"core": None, "shield": None, "implant": None, "booster": None, "optic": None, "amplifier": None},
        "guild_id": None,
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    await db.players.insert_one(player_doc)
    
    # Give starting item
    starting_item = generate_item(1, 0)
    await db.players.update_one({"user_id": user["_id"]}, {"$push": {"inventory": starting_item}})
    player_doc["inventory"] = [starting_item]
    player_doc["stats"] = calculate_player_stats(player_doc)
    
    return {"ok": True, "player": {k: v for k, v in player_doc.items() if k != "_id"}}

@api_router.post("/player/combat")
async def player_combat(user: dict = Depends(get_current_user)):
    """Process a combat tick and return results"""
    player = await db.players.find_one({"user_id": user["_id"]})
    if not player:
        raise HTTPException(status_code=404, detail="Player not found")
    
    stats = calculate_player_stats(player)
    zone = ZONES[min(player["current_zone"], len(ZONES) - 1)]
    
    # Generate enemy if not exists or dead
    enemy = player.get("current_enemy")
    if not enemy or enemy.get("hp", 0) <= 0:
        is_boss = player["kills"] > 0 and player["kills"] % 10 == 0
        enemy = generate_enemy(player["current_zone"], player["level"], is_boss)
    
    # Calculate damage
    base_dmg = stats["ATK"]
    is_crit = random.random() * 100 < stats.get("CRIT", 0)
    if is_crit:
        base_dmg = int(base_dmg * stats.get("CRIT_DMG", 150) / 100)
    
    enemy["hp"] -= base_dmg
    
    results = {
        "damage_dealt": base_dmg,
        "is_crit": is_crit,
        "enemy": enemy,
        "killed": False,
        "loot": None,
        "xp_gained": 0,
        "credits_gained": 0,
        "level_up": False
    }
    
    if enemy["hp"] <= 0:
        results["killed"] = True
        xp_mult = 1 + stats.get("XP_BONUS", 0) / 100
        xp_gained = int(zone["xp"] * xp_mult * (3 if enemy.get("is_boss") else 1))
        cr_gained = int(zone["cr"] * (5 if enemy.get("is_boss") else 1))
        
        results["xp_gained"] = xp_gained
        results["credits_gained"] = cr_gained
        
        # Check for loot drop
        drop_chance = 15 + stats.get("DROP_RATE", 0) + (30 if enemy.get("is_boss") else 0)
        if random.random() * 100 < drop_chance:
            loot = generate_item(player["level"], player["current_zone"], enemy.get("is_boss", False))
            results["loot"] = loot
            await db.players.update_one({"user_id": user["_id"]}, {"$push": {"inventory": loot}})
        
        # Update player
        new_xp = player["xp"] + xp_gained
        new_level = player["level"]
        xp_to_next = player["xp_to_next"]
        
        while new_xp >= xp_to_next:
            new_xp -= xp_to_next
            new_level += 1
            xp_to_next = calculate_xp_for_level(new_level + 1)
            results["level_up"] = True
        
        await db.players.update_one(
            {"user_id": user["_id"]},
            {
                "$set": {
                    "xp": new_xp,
                    "level": new_level,
                    "xp_to_next": xp_to_next,
                    "current_enemy": None
                },
                "$inc": {"kills": 1, "credits": cr_gained, "total_damage": base_dmg}
            }
        )
        
        results["new_level"] = new_level
        results["new_xp"] = new_xp
        results["xp_to_next"] = xp_to_next
    else:
        await db.players.update_one(
            {"user_id": user["_id"]},
            {"$set": {"current_enemy": enemy}, "$inc": {"total_damage": base_dmg}}
        )
    
    return results

@api_router.post("/player/change-zone")
async def change_zone(zone_id: int, user: dict = Depends(get_current_user)):
    if zone_id < 0 or zone_id >= len(ZONES):
        raise HTTPException(status_code=400, detail="Invalid zone")
    
    await db.players.update_one(
        {"user_id": user["_id"]},
        {"$set": {"current_zone": zone_id, "current_enemy": None}}
    )
    return {"ok": True, "zone": ZONES[zone_id]}

@api_router.post("/player/equip")
async def equip_item(input: EquipItemInput, user: dict = Depends(get_current_user)):
    player = await db.players.find_one({"user_id": user["_id"]})
    if not player:
        raise HTTPException(status_code=404, detail="Player not found")
    
    # Find item in inventory
    item = None
    for inv_item in player.get("inventory", []):
        if inv_item["id"] == input.item_id:
            item = inv_item
            break
    
    if not item:
        raise HTTPException(status_code=404, detail="Item not found in inventory")
    
    if item["slot"] != input.slot:
        raise HTTPException(status_code=400, detail="Item cannot be equipped in this slot")
    
    # Unequip current item if any
    current_equipped = player["equipment"].get(input.slot)
    new_inventory = [i for i in player["inventory"] if i["id"] != input.item_id]
    if current_equipped:
        new_inventory.append(current_equipped)
    
    # Equip new item
    new_equipment = player["equipment"].copy()
    new_equipment[input.slot] = item
    
    await db.players.update_one(
        {"user_id": user["_id"]},
        {"$set": {"equipment": new_equipment, "inventory": new_inventory}}
    )
    
    return {"ok": True, "equipment": new_equipment, "inventory": new_inventory}

@api_router.post("/player/unequip")
async def unequip_item(slot: str, user: dict = Depends(get_current_user)):
    player = await db.players.find_one({"user_id": user["_id"]})
    if not player:
        raise HTTPException(status_code=404, detail="Player not found")
    
    current_equipped = player["equipment"].get(slot)
    if not current_equipped:
        raise HTTPException(status_code=400, detail="No item equipped in this slot")
    
    new_equipment = player["equipment"].copy()
    new_equipment[slot] = None
    new_inventory = player["inventory"] + [current_equipped]
    
    await db.players.update_one(
        {"user_id": user["_id"]},
        {"$set": {"equipment": new_equipment, "inventory": new_inventory}}
    )
    
    return {"ok": True, "equipment": new_equipment, "inventory": new_inventory}

@api_router.post("/player/sell-item")
async def sell_item(item_id: str, user: dict = Depends(get_current_user)):
    player = await db.players.find_one({"user_id": user["_id"]})
    if not player:
        raise HTTPException(status_code=404, detail="Player not found")
    
    item = None
    for inv_item in player.get("inventory", []):
        if inv_item["id"] == item_id:
            item = inv_item
            break
    
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    
    # Calculate sell price based on rarity and ilvl
    rarity_mult = {"COMMON": 1, "UNCOMMON": 2, "RARE": 5, "EPIC": 15, "LEGENDARY": 50, "MYTHIC": 200}
    sell_price = int(item["ilvl"] * rarity_mult.get(item["rarity"], 1) * 5)
    
    new_inventory = [i for i in player["inventory"] if i["id"] != item_id]
    await db.players.update_one(
        {"user_id": user["_id"]},
        {"$set": {"inventory": new_inventory}, "$inc": {"credits": sell_price}}
    )
    
    return {"ok": True, "credits_gained": sell_price}

# ==================== GUILD ROUTES ====================

@api_router.get("/guilds")
async def get_guilds():
    guilds = await db.guilds.find({}, {"_id": 0}).to_list(100)
    return {"guilds": guilds}

@api_router.post("/guild/create")
async def create_guild(input: GuildCreateInput, user: dict = Depends(get_current_user)):
    player = await db.players.find_one({"user_id": user["_id"]})
    if not player:
        raise HTTPException(status_code=404, detail="Player not found")
    
    if player.get("guild_id"):
        raise HTTPException(status_code=400, detail="Already in a guild")
    
    existing = await db.guilds.find_one({"name": input.name})
    if existing:
        raise HTTPException(status_code=400, detail="Guild name already taken")
    
    guild_id = secrets.token_hex(8)
    guild_doc = {
        "id": guild_id,
        "name": input.name,
        "description": input.description,
        "leader_id": user["_id"],
        "leader_name": player["username"],
        "members": [{"user_id": user["_id"], "username": player["username"], "role": "leader", "joined_at": datetime.now(timezone.utc).isoformat()}],
        "level": 1,
        "xp": 0,
        "total_damage": 0,
        "total_kills": 0,
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    await db.guilds.insert_one(guild_doc)
    await db.players.update_one({"user_id": user["_id"]}, {"$set": {"guild_id": guild_id}})
    
    return {"ok": True, "guild": {k: v for k, v in guild_doc.items() if k != "_id"}}

@api_router.post("/guild/join")
async def join_guild(input: GuildJoinInput, user: dict = Depends(get_current_user)):
    player = await db.players.find_one({"user_id": user["_id"]})
    if not player:
        raise HTTPException(status_code=404, detail="Player not found")
    
    if player.get("guild_id"):
        raise HTTPException(status_code=400, detail="Already in a guild")
    
    guild = await db.guilds.find_one({"id": input.guild_id})
    if not guild:
        raise HTTPException(status_code=404, detail="Guild not found")
    
    member_doc = {"user_id": user["_id"], "username": player["username"], "role": "member", "joined_at": datetime.now(timezone.utc).isoformat()}
    await db.guilds.update_one({"id": input.guild_id}, {"$push": {"members": member_doc}})
    await db.players.update_one({"user_id": user["_id"]}, {"$set": {"guild_id": input.guild_id}})
    
    return {"ok": True}

@api_router.post("/guild/leave")
async def leave_guild(user: dict = Depends(get_current_user)):
    player = await db.players.find_one({"user_id": user["_id"]})
    if not player or not player.get("guild_id"):
        raise HTTPException(status_code=400, detail="Not in a guild")
    
    guild = await db.guilds.find_one({"id": player["guild_id"]})
    if guild and guild["leader_id"] == user["_id"]:
        # Transfer leadership or delete guild
        if len(guild["members"]) > 1:
            new_leader = [m for m in guild["members"] if m["user_id"] != user["_id"]][0]
            await db.guilds.update_one(
                {"id": player["guild_id"]},
                {
                    "$set": {"leader_id": new_leader["user_id"], "leader_name": new_leader["username"]},
                    "$pull": {"members": {"user_id": user["_id"]}}
                }
            )
        else:
            await db.guilds.delete_one({"id": player["guild_id"]})
    else:
        await db.guilds.update_one({"id": player["guild_id"]}, {"$pull": {"members": {"user_id": user["_id"]}}})
    
    await db.players.update_one({"user_id": user["_id"]}, {"$set": {"guild_id": None}})
    return {"ok": True}

@api_router.get("/guild/my")
async def get_my_guild(user: dict = Depends(get_current_user)):
    player = await db.players.find_one({"user_id": user["_id"]})
    if not player or not player.get("guild_id"):
        return {"guild": None}
    
    guild = await db.guilds.find_one({"id": player["guild_id"]}, {"_id": 0})
    return {"guild": guild}

# ==================== WORLD EVENT ROUTES ====================

@api_router.get("/events/current")
async def get_current_event():
    now = datetime.now(timezone.utc)
    current_hour = now.hour
    
    # Find active event
    for event_template in WORLD_EVENTS:
        if current_hour in event_template["hours"]:
            # Check if event exists in DB
            event = await db.world_events.find_one(
                {"event_id": event_template["id"], "hour": current_hour, "date": now.strftime("%Y-%m-%d")},
                {"_id": 0}
            )
            if not event:
                # Create new event
                event = {
                    "event_id": event_template["id"],
                    "name": event_template["name"],
                    "desc": event_template["desc"],
                    "hp": event_template["hp_base"],
                    "max_hp": event_template["hp_base"],
                    "hour": current_hour,
                    "date": now.strftime("%Y-%m-%d"),
                    "contributors": [],
                    "active": True,
                    "started_at": now.isoformat()
                }
                await db.world_events.insert_one(event)
                event.pop("_id", None)
            
            time_remaining = 3600 - (now.minute * 60 + now.second)
            return {"event": event, "time_remaining": time_remaining}
    
    # Find next event
    next_event = None
    min_wait = 25 * 3600
    for event_template in WORLD_EVENTS:
        for hour in event_template["hours"]:
            wait = (hour - current_hour) % 24
            if wait == 0:
                wait = 24
            if wait < min_wait:
                min_wait = wait
                next_event = event_template
    
    return {"event": None, "next_event": next_event, "time_until_next": min_wait * 3600}

@api_router.post("/events/attack")
async def attack_event(input: EventDamageInput, user: dict = Depends(get_current_user)):
    player = await db.players.find_one({"user_id": user["_id"]})
    if not player:
        raise HTTPException(status_code=404, detail="Player not found")
    
    now = datetime.now(timezone.utc)
    event = await db.world_events.find_one(
        {"event_id": input.event_id, "date": now.strftime("%Y-%m-%d"), "active": True}
    )
    if not event:
        raise HTTPException(status_code=404, detail="Event not found or inactive")
    
    # Apply damage
    damage = min(input.damage, event["hp"])
    new_hp = max(0, event["hp"] - damage)
    
    # Update contributor
    contributor_found = False
    for contrib in event.get("contributors", []):
        if contrib["user_id"] == user["_id"]:
            contrib["damage"] += damage
            contributor_found = True
            break
    
    if not contributor_found:
        event["contributors"].append({
            "user_id": user["_id"],
            "username": player["username"],
            "damage": damage
        })
    
    update_data = {"hp": new_hp, "contributors": event["contributors"]}
    if new_hp <= 0:
        update_data["active"] = False
        update_data["completed_at"] = now.isoformat()
    
    await db.world_events.update_one({"_id": event["_id"]}, {"$set": update_data})
    
    # Update guild stats if in guild
    if player.get("guild_id"):
        await db.guilds.update_one(
            {"id": player["guild_id"]},
            {"$inc": {"total_damage": damage}}
        )
    
    return {"ok": True, "damage": damage, "boss_hp": new_hp, "defeated": new_hp <= 0}

# ==================== LEADERBOARD ROUTES ====================

@api_router.get("/leaderboard/players")
async def get_player_leaderboard():
    players = await db.players.find(
        {},
        {"_id": 0, "username": 1, "level": 1, "class": 1, "kills": 1, "total_damage": 1}
    ).sort("level", -1).limit(50).to_list(50)
    return {"players": players}

@api_router.get("/leaderboard/guilds")
async def get_guild_leaderboard():
    guilds = await db.guilds.find(
        {},
        {"_id": 0, "name": 1, "level": 1, "total_damage": 1, "total_kills": 1, "members": 1}
    ).sort("total_damage", -1).limit(50).to_list(50)
    for g in guilds:
        g["member_count"] = len(g.get("members", []))
        g.pop("members", None)
    return {"guilds": guilds}

# ==================== GAME DATA ROUTES ====================

@api_router.get("/game/classes")
async def get_classes():
    return {"classes": CLASSES}

@api_router.get("/game/zones")
async def get_zones():
    return {"zones": ZONES}

@api_router.get("/game/rarities")
async def get_rarities():
    return {"rarities": RARITIES}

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
