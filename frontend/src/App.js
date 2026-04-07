import { useState, useEffect, createContext, useContext, useCallback, useRef } from "react";
import "@/App.css";
import { BrowserRouter, Routes, Route, Navigate, useNavigate } from "react-router-dom";
import axios from "axios";
import { Toaster, toast } from "sonner";
import { 
  Sword, Shield, Heart, Zap, Target, Skull, 
  Package, Users, Trophy, Clock, SignOut, Play, Stop,
  Crosshair, Ghost, Cpu, Lightning, Eye, Hammer,
  CaretRight, X, Star, Drop, Coins, Diamond, Recycle,
  ChartLineUp, GameController, Sparkle
} from "@phosphor-icons/react";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

axios.defaults.withCredentials = true;

// ==================== CONTEXTS ====================

const AuthContext = createContext(null);
const useAuth = () => useContext(AuthContext);

const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  const checkAuth = useCallback(async () => {
    try {
      const response = await axios.get(`${API}/auth/me`);
      setUser(response.data);
    } catch {
      setUser(null);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { checkAuth(); }, [checkAuth]);

  const login = async (email, password) => {
    const response = await axios.post(`${API}/auth/login`, { email, password });
    setUser(response.data);
    return response.data;
  };

  const register = async (email, password, username) => {
    const response = await axios.post(`${API}/auth/register`, { email, password, username });
    setUser(response.data);
    return response.data;
  };

  const logout = async () => {
    await axios.post(`${API}/auth/logout`);
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, loading, login, register, logout, checkAuth }}>
      {children}
    </AuthContext.Provider>
  );
};

const GameContext = createContext(null);
const useGame = () => useContext(GameContext);

const GameProvider = ({ children }) => {
  const [player, setPlayer] = useState(null);
  const [classes, setClasses] = useState({});
  const [zones, setZones] = useState([]);
  const [rarities, setRarities] = useState({});
  const [loading, setLoading] = useState(true);

  const fetchGameData = useCallback(async () => {
    try {
      const [classesRes, zonesRes, raritiesRes] = await Promise.all([
        axios.get(`${API}/game/classes`),
        axios.get(`${API}/game/zones`),
        axios.get(`${API}/game/rarities`)
      ]);
      setClasses(classesRes.data.classes);
      setZones(zonesRes.data.zones);
      setRarities(raritiesRes.data.rarities);
    } catch (err) {
      console.error("Erreur chargement données:", err);
    }
  }, []);

  const fetchPlayer = useCallback(async () => {
    try {
      const response = await axios.get(`${API}/player`);
      if (response.data.exists) {
        setPlayer(response.data.player);
      } else {
        setPlayer(null);
      }
    } catch (err) {
      console.error("Erreur chargement joueur:", err);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchGameData();
    fetchPlayer();
  }, [fetchGameData, fetchPlayer]);

  const createCharacter = async (playerClass) => {
    const response = await axios.post(`${API}/player/create`, { player_class: playerClass });
    setPlayer(response.data.player);
    return response.data.player;
  };

  const refreshPlayer = async () => {
    const response = await axios.get(`${API}/player`);
    if (response.data.exists) {
      setPlayer(response.data.player);
    }
    return response.data.player;
  };

  return (
    <GameContext.Provider value={{ player, setPlayer, classes, zones, rarities, loading, createCharacter, refreshPlayer, fetchPlayer }}>
      {children}
    </GameContext.Provider>
  );
};

// ==================== AUTH PAGE ====================

const AuthPage = () => {
  const [isLogin, setIsLogin] = useState(true);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [username, setUsername] = useState("");
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const { login, register } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      if (isLogin) {
        await login(email, password);
      } else {
        await register(email, password, username);
      }
      navigate("/game");
    } catch (err) {
      const detail = err.response?.data?.detail;
      setError(Array.isArray(detail) ? detail.map(e => e.msg).join(" ") : (detail || err.message));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="auth-background min-h-screen flex items-center justify-center p-4">
      <div className="relative z-10 w-full max-w-md">
        <div className="card-terminal p-8">
          <div className="text-center mb-8">
            <h1 className="text-3xl font-bold text-glow-primary mb-2">NEXUS BREACH</h1>
            <p className="font-mono text-xs text-[var(--text-secondary)] tracking-[0.2em]">[ IDLE RPG CYBERPUNK ]</p>
          </div>

          <form onSubmit={handleSubmit} className="space-y-6">
            {!isLogin && (
              <div>
                <label className="font-mono text-xs text-[var(--text-secondary)] tracking-[0.2em] block mb-2">NOM D'OPÉRATEUR</label>
                <input type="text" value={username} onChange={(e) => setUsername(e.target.value)}
                  className="input-terminal w-full" placeholder="Entrez votre nom" data-testid="register-username-input" required={!isLogin} />
              </div>
            )}
            
            <div>
              <label className="font-mono text-xs text-[var(--text-secondary)] tracking-[0.2em] block mb-2">EMAIL</label>
              <input type="email" value={email} onChange={(e) => setEmail(e.target.value)}
                className="input-terminal w-full" placeholder="Entrez votre email" data-testid="auth-email-input" required />
            </div>

            <div>
              <label className="font-mono text-xs text-[var(--text-secondary)] tracking-[0.2em] block mb-2">MOT DE PASSE</label>
              <input type="password" value={password} onChange={(e) => setPassword(e.target.value)}
                className="input-terminal w-full" placeholder="Entrez votre mot de passe" data-testid="auth-password-input" required />
            </div>

            {error && <div className="text-[var(--accent-danger)] text-sm font-mono" data-testid="auth-error">[ ERREUR ] {error}</div>}

            <button type="submit" disabled={submitting} className="btn-terminal w-full" data-testid="auth-submit-btn">
              {submitting ? "[ CONNEXION... ]" : isLogin ? "[ CONNEXION ]" : "[ CRÉER UN COMPTE ]"}
            </button>
          </form>

          <div className="mt-6 text-center">
            <button onClick={() => setIsLogin(!isLogin)} className="text-[var(--secondary)] hover:text-[var(--primary)] font-mono text-xs transition-colors" data-testid="auth-toggle-btn">
              {isLogin ? "NOUVEAU ? CRÉER UN COMPTE" : "DÉJÀ UN COMPTE ? CONNEXION"}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

// ==================== CHARACTER CREATION ====================

const CharacterCreation = () => {
  const [creating, setCreating] = useState(false);
  const { classes, createCharacter } = useGame();
  const navigate = useNavigate();

  const classIcons = {
    BREACHER: <Sword size={32} weight="duotone" />,
    GUARDIAN: <Shield size={32} weight="duotone" />,
    PHANTOM: <Ghost size={32} weight="duotone" />,
    CIPHER: <Cpu size={32} weight="duotone" />,
    NETRUNNER: <Lightning size={32} weight="duotone" />,
    ARCHITECT: <Hammer size={32} weight="duotone" />
  };

  const handleSelectClass = async (classKey) => {
    if (creating) return;
    setCreating(true);
    try {
      await createCharacter(classKey);
      toast.success("Opérateur initialisé !");
      navigate("/game");
    } catch (err) {
      toast.error(err.response?.data?.detail || "Erreur création personnage");
      setCreating(false);
    }
  };

  return (
    <div className="min-h-screen bg-[var(--background)] p-8">
      <div className="max-w-5xl mx-auto">
        <div className="text-center mb-12">
          <h1 className="text-4xl font-bold text-glow-secondary mb-4">CHOISISSEZ VOTRE CLASSE</h1>
          <p className="font-mono text-sm text-[var(--text-secondary)]">Cliquez sur une classe pour commencer l'infiltration</p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {Object.entries(classes).map(([key, cls]) => (
            <div key={key} onClick={() => handleSelectClass(key)}
              className={`class-card card-terminal p-6 cursor-pointer ${creating ? "opacity-50 pointer-events-none" : ""}`}
              data-testid={`class-card-${key.toLowerCase()}`}>
              <div className="flex items-center gap-4 mb-4">
                <div className="text-[var(--secondary)]">{classIcons[key]}</div>
                <div>
                  <h3 className="text-xl font-bold">{cls.name}</h3>
                  <span className="font-mono text-2xl">{cls.icon}</span>
                </div>
              </div>
              <p className="text-[var(--text-secondary)] text-sm mb-4">{cls.desc}</p>
              <div className="space-y-1">
                {Object.entries(cls.stats).map(([stat, value]) => (
                  <div key={stat} className="stat-row">
                    <span className="stat-label">{stat.toUpperCase()}</span>
                    <span className="stat-value">{typeof value === "number" && value < 10 ? value.toFixed(1) : value}</span>
                  </div>
                ))}
              </div>
              <div className="mt-4 pt-4 border-t border-[var(--border)] text-center">
                <span className="font-mono text-xs text-[var(--primary)]">[ CLIQUER POUR SÉLECTIONNER ]</span>
              </div>
            </div>
          ))}
        </div>

        {creating && (
          <div className="text-center mt-8">
            <div className="loading-spinner mx-auto mb-4" />
            <p className="font-mono text-[var(--secondary)]">[ INITIALISATION EN COURS... ]</p>
          </div>
        )}
      </div>
    </div>
  );
};

// ==================== HELPERS ====================

const getRarityColor = (rarity) => ({
  JUNK: "#556070", COMMON: "#9aaabb", UNCOMMON: "#4caf6e", RARE: "#3d8bff",
  EPIC: "#b44fff", LEGENDARY: "#ff9500", MYTHIC: "#ff2d55"
}[rarity] || "#9aaabb");

const getRarityName = (rarity) => ({
  JUNK: "Rebut", COMMON: "Commun", UNCOMMON: "Peu commun", RARE: "Rare",
  EPIC: "Épique", LEGENDARY: "Légendaire", MYTHIC: "Mythique"
}[rarity] || rarity);

const formatNumber = (n) => {
  if (n >= 1000000) return (n / 1000000).toFixed(1) + "M";
  if (n >= 1000) return (n / 1000).toFixed(1) + "K";
  return n.toLocaleString();
};

// ==================== ITEM CARD ====================

const ItemCard = ({ item, onEquip, onSalvage, equipped = false, small = false }) => {
  const [showTooltip, setShowTooltip] = useState(false);
  if (!item) return null;

  return (
    <div className="relative" onMouseEnter={() => setShowTooltip(true)} onMouseLeave={() => setShowTooltip(false)}>
      <div className={`inventory-slot filled border-2 ${small ? "w-10 h-10" : "w-14 h-14"}`}
        style={{ borderColor: getRarityColor(item.rarity) }} data-testid={`item-${item.id}`}>
        <div className="text-center">
          <Cpu size={small ? 16 : 20} style={{ color: getRarityColor(item.rarity) }} />
          <div className="font-mono text-[8px] mt-0.5" style={{ color: getRarityColor(item.rarity) }}>{item.ilvl}</div>
        </div>
      </div>

      {showTooltip && (
        <div className="item-tooltip absolute left-full ml-2 top-0 w-72 p-4 z-50 border" style={{ borderColor: getRarityColor(item.rarity) }}>
          <div className="font-bold mb-1 text-sm" style={{ color: getRarityColor(item.rarity) }}>{item.name}</div>
          <div className="font-mono text-xs text-[var(--text-secondary)] mb-3">
            {getRarityName(item.rarity)} • iLvl {item.ilvl} • Req. Niv {item.req_level || 1}
          </div>
          
          <div className="space-y-1 mb-3">
            <div className="stat-row">
              <span className="stat-label text-[var(--primary)]">{item.base_stat?.toUpperCase()}</span>
              <span className="stat-value">+{item.base_value}</span>
            </div>
            {item.affixes?.map((affix, i) => (
              <div key={i} className="stat-row">
                <span className="stat-label text-[var(--secondary)]">{affix.name}</span>
                <span className="stat-value">+{affix.value?.toFixed(1)}{affix.fmt === "%" ? "%" : ""}</span>
              </div>
            ))}
          </div>

          {!equipped && (
            <div className="flex gap-2">
              <button onClick={() => onEquip?.(item)} className="btn-terminal text-xs flex-1 py-1" data-testid={`equip-${item.id}`}>ÉQUIPER</button>
              <button onClick={() => onSalvage?.(item)} className="btn-terminal-danger text-xs flex-1 py-1" data-testid={`salvage-${item.id}`}>RECYCLER</button>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

// ==================== GAME DASHBOARD ====================

const GameDashboard = () => {
  const { user, logout } = useAuth();
  const { player, setPlayer, zones, refreshPlayer } = useGame();
  const [activeTab, setActiveTab] = useState("combat");
  const [combatLog, setCombatLog] = useState([]);
  const [combatActive, setCombatActive] = useState(false);
  const [currentEnemy, setCurrentEnemy] = useState(null);
  const [localKills, setLocalKills] = useState(0);
  const [localDamage, setLocalDamage] = useState(0);
  const [localStreak, setLocalStreak] = useState(0);
  const syncIntervalRef = useRef(null);
  const navigate = useNavigate();

  // Combat loop côté client
  useEffect(() => {
    if (!combatActive || !player) return;

    const stats = player.stats || {};
    const zone = zones[player.current_zone] || zones[0];
    const attackSpeed = 1000 / Math.max(0.5, stats.spd || 1);

    const combatTick = () => {
      setCurrentEnemy(prev => {
        let enemy = prev;
        if (!enemy || enemy.hp <= 0) {
          // Générer nouvel ennemi
          const hpScale = 1 + (player.level - 1) * 0.15 + player.current_zone * 0.5;
          const hp = Math.max(10, Math.floor(zone.hp_base * hpScale));
          const isBoss = (localKills + player.kills) % 30 === 29;
          enemy = {
            name: isBoss ? `⚠ BOSS — Sentinelle ${zone.name}` : `Drone ${zone.name}`,
            hp: isBoss ? hp * 10 : hp,
            max_hp: isBoss ? hp * 10 : hp,
            is_boss: isBoss
          };
        }

        // Calcul dégâts
        const atk = stats.atk || 10;
        const crit = Math.min(90, stats.crit || 5);
        const critDmg = stats.crit_dmg || 150;
        const isCrit = Math.random() * 100 < crit;
        let dmg = Math.floor(atk * (0.85 + Math.random() * 0.3) * (isCrit ? critDmg / 100 : 1));
        
        enemy.hp -= dmg;
        setLocalDamage(d => d + dmg);

        // Log
        const logEntry = {
          id: Date.now() + Math.random(),
          text: isCrit ? `CRITIQUE ! ${formatNumber(dmg)} dégâts !` : `${formatNumber(dmg)} dégâts`,
          type: isCrit ? "crit" : "damage"
        };
        setCombatLog(prev => [logEntry, ...prev].slice(0, 30));

        if (enemy.hp <= 0) {
          setLocalKills(k => k + 1);
          setLocalStreak(s => s + 1);
          
          const xpGain = Math.floor(zone.xp * (1 + (stats.xp_bonus || 0) / 100) * (enemy.is_boss ? 10 : 1));
          const crGain = Math.floor(zone.cr * (1 + (stats.cr_bonus || 0) / 100) * (enemy.is_boss ? 10 : 1));
          
          setCombatLog(prev => [
            { id: Date.now() + 1, text: `${enemy.name} vaincu !`, type: "xp" },
            { id: Date.now() + 2, text: `+${formatNumber(xpGain)} XP | +${formatNumber(crGain)} CR`, type: "xp" },
            ...prev
          ].slice(0, 30));

          return null;
        }

        return { ...enemy };
      });
    };

    const interval = setInterval(combatTick, attackSpeed);
    return () => clearInterval(interval);
  }, [combatActive, player, zones, localKills]);

  // Sync avec serveur toutes les 5 secondes
  useEffect(() => {
    if (!combatActive) return;

    syncIntervalRef.current = setInterval(async () => {
      if (localKills > 0 || localDamage > 0) {
        try {
          const response = await axios.post(`${API}/player/combat-sync`, {
            kills: localKills,
            damage: localDamage,
            is_boss: false,
            streak: localStreak
          });
          
          if (response.data.leveled) {
            toast.success(`Niveau ${response.data.leveled} atteint !`);
          }
          if (response.data.drops?.length > 0) {
            response.data.drops.forEach(item => {
              toast.success(`Loot: ${item.name}`);
              setCombatLog(prev => [{ id: Date.now(), text: `LOOT: ${item.name}`, type: "loot" }, ...prev].slice(0, 30));
            });
          }
          
          setLocalKills(0);
          setLocalDamage(0);
          await refreshPlayer();
        } catch (err) {
          console.error("Sync error:", err);
        }
      }
    }, 5000);

    return () => clearInterval(syncIntervalRef.current);
  }, [combatActive, localKills, localDamage, localStreak, refreshPlayer]);

  // Sync final quand on arrête le combat
  const stopCombat = async () => {
    setCombatActive(false);
    if (localKills > 0 || localDamage > 0) {
      try {
        await axios.post(`${API}/player/combat-sync`, { kills: localKills, damage: localDamage, streak: localStreak });
        setLocalKills(0);
        setLocalDamage(0);
        await refreshPlayer();
      } catch (err) {
        console.error("Final sync error:", err);
      }
    }
  };

  const handleChangeZone = async (zoneId) => {
    await stopCombat();
    try {
      await axios.post(`${API}/player/change-zone?zone_id=${zoneId}`);
      setCurrentEnemy(null);
      setLocalStreak(0);
      setCombatLog([]);
      await refreshPlayer();
      toast.success(`Zone: ${zones[zoneId].name}`);
    } catch (err) {
      toast.error(err.response?.data?.detail || "Erreur changement zone");
    }
  };

  const handleEquip = async (item) => {
    try {
      await axios.post(`${API}/player/equip`, { item_id: item.id });
      await refreshPlayer();
      toast.success(`${item.name} équipé`);
    } catch (err) {
      toast.error(err.response?.data?.detail || "Erreur équipement");
    }
  };

  const handleSalvage = async (item) => {
    try {
      const response = await axios.post(`${API}/player/salvage?item_id=${item.id}`);
      await refreshPlayer();
      toast.success(`Recyclé: +${formatNumber(response.data.cr_gain)} CR`);
    } catch (err) {
      toast.error(err.response?.data?.detail || "Erreur recyclage");
    }
  };

  const handleSalvageBulk = async (rarity) => {
    try {
      const response = await axios.post(`${API}/player/salvage-bulk?rarity=${rarity}`);
      await refreshPlayer();
      toast.success(`${response.data.salvaged} items recyclés: +${formatNumber(response.data.cr_gain)} CR`);
    } catch (err) {
      toast.error(err.response?.data?.detail || "Erreur recyclage");
    }
  };

  const handleUnequip = async (slot) => {
    try {
      await axios.post(`${API}/player/unequip?slot=${slot}`);
      await refreshPlayer();
      toast.success("Item déséquipé");
    } catch (err) {
      toast.error(err.response?.data?.detail || "Erreur déséquipement");
    }
  };

  const handleLogout = async () => {
    await stopCombat();
    await logout();
    navigate("/auth");
  };

  if (!player) return null;

  const currentZone = zones[player.current_zone] || zones[0];
  const stats = player.stats || {};

  return (
    <div className="min-h-screen bg-[var(--background)]">
      {/* Header */}
      <header className="border-b border-[var(--border)] bg-[var(--surface)]">
        <div className="flex items-center justify-between px-4 py-3">
          <div className="flex items-center gap-4">
            <h1 className="text-lg font-bold text-glow-primary">NEXUS BREACH</h1>
            <div className="font-mono text-xs">
              <span className="text-[var(--text-secondary)]">OPÉRATEUR:</span>{" "}
              <span className="text-[var(--secondary)]">{player.username}</span>
              {player.prestige > 0 && <span className="text-[var(--accent-warning)] ml-2">★{player.prestige}</span>}
            </div>
          </div>
          <div className="flex items-center gap-4">
            <div className="flex items-center gap-1 font-mono text-xs">
              <Coins size={14} className="text-[var(--accent-warning)]" />
              <span className="text-[var(--accent-warning)]">{formatNumber(player.credits)}</span>
            </div>
            <div className="flex items-center gap-1 font-mono text-xs">
              <Diamond size={14} className="text-[var(--secondary)]" />
              <span className="text-[var(--secondary)]">{player.gems || 0}</span>
            </div>
            <button onClick={handleLogout} className="text-[var(--text-secondary)] hover:text-[var(--accent-danger)]" data-testid="logout-btn">
              <SignOut size={18} />
            </button>
          </div>
        </div>
        
        <nav className="flex px-4 border-t border-[var(--border)] overflow-x-auto">
          {[
            { id: "combat", label: "COMBAT", icon: <Sword size={14} /> },
            { id: "inventory", label: "INVENTAIRE", icon: <Package size={14} /> },
            { id: "guild", label: "GUILDE", icon: <Users size={14} /> },
            { id: "events", label: "ÉVÉNEMENTS", icon: <Clock size={14} /> },
            { id: "leaderboard", label: "CLASSEMENT", icon: <Trophy size={14} /> }
          ].map(tab => (
            <button key={tab.id} onClick={() => setActiveTab(tab.id)}
              className={`nav-tab flex items-center gap-1.5 whitespace-nowrap ${activeTab === tab.id ? "active" : ""}`}
              data-testid={`nav-${tab.id}`}>
              {tab.icon} {tab.label}
            </button>
          ))}
        </nav>
      </header>

      <main className="p-4">
        {activeTab === "combat" && (
          <div className="grid grid-cols-1 lg:grid-cols-4 gap-4">
            {/* Stats */}
            <div className="card-terminal p-4">
              <h3 className="text-sm font-bold mb-3 flex items-center gap-2">
                <GameController size={16} className="text-[var(--secondary)]" />
                STATISTIQUES
              </h3>
              
              <div className="mb-3">
                <div className="flex justify-between mb-1">
                  <span className="font-mono text-xs text-[var(--text-secondary)]">NIVEAU {player.level}</span>
                  <span className="font-mono text-xs text-[var(--secondary)]">{formatNumber(player.xp)}/{formatNumber(player.xp_to_next)}</span>
                </div>
                <div className="xp-bar-track">
                  <div className="xp-bar-fill" style={{ width: `${(player.xp / player.xp_to_next) * 100}%` }} />
                </div>
              </div>

              <div className="space-y-0.5 text-xs">
                {[
                  ["ATK", stats.atk, "var(--accent-danger)"],
                  ["DEF", stats.def, "var(--secondary)"],
                  ["HP", stats.hp, "var(--primary)"],
                  ["SPD", stats.spd, "var(--accent-warning)"],
                  ["CRIT", stats.crit, "var(--accent-danger)"],
                  ["CRIT DMG", stats.crit_dmg, "var(--accent-danger)"],
                ].map(([label, value, color]) => (
                  <div key={label} className="stat-row">
                    <span className="stat-label">{label}</span>
                    <span className="stat-value" style={{ color }}>{typeof value === "number" ? (value < 10 ? value.toFixed(1) : Math.round(value)) : 0}</span>
                  </div>
                ))}
              </div>

              <div className="mt-3 pt-3 border-t border-[var(--border)] space-y-0.5 text-xs">
                <div className="stat-row"><span className="stat-label">KILLS</span><span className="stat-value">{formatNumber(player.kills + localKills)}</span></div>
                <div className="stat-row"><span className="stat-label">STREAK</span><span className="stat-value text-[var(--accent-warning)]">{localStreak}</span></div>
                <div className="stat-row"><span className="stat-label">BOSS KILLS</span><span className="stat-value">{player.boss_kills || 0}</span></div>
              </div>
            </div>

            {/* Combat */}
            <div className="lg:col-span-2 card-terminal p-4">
              <div className="flex items-center justify-between mb-3">
                <h3 className="text-sm font-bold flex items-center gap-2">
                  <span className="text-lg">{currentZone.icon}</span> {currentZone.name}
                </h3>
                <button onClick={() => combatActive ? stopCombat() : setCombatActive(true)}
                  className={`btn-terminal text-xs ${combatActive ? "btn-terminal-danger" : ""}`}
                  data-testid="combat-toggle-btn">
                  {combatActive ? <><Stop size={14} /> ARRÊTER</> : <><Play size={14} /> DÉMARRER</>}
                </button>
              </div>

              {/* Ennemi */}
              <div className="combat-area bg-[var(--surface-highlight)] p-6 mb-4 min-h-[150px] flex items-center justify-center relative scanlines">
                {currentEnemy ? (
                  <div className="text-center z-20">
                    <Skull size={48} className="text-[var(--accent-danger)] mx-auto mb-2" weight="duotone" />
                    <h4 className="text-lg font-bold text-glow-danger mb-2">{currentEnemy.name}</h4>
                    <div className="w-40 mx-auto">
                      <div className="boss-health-track h-4">
                        <div className="boss-health-fill" style={{ width: `${Math.max(0, (currentEnemy.hp / currentEnemy.max_hp) * 100)}%` }} />
                      </div>
                      <div className="font-mono text-xs mt-1 text-[var(--accent-danger)]">
                        {formatNumber(Math.max(0, currentEnemy.hp))} / {formatNumber(currentEnemy.max_hp)}
                      </div>
                    </div>
                  </div>
                ) : (
                  <div className="text-[var(--text-secondary)] font-mono text-sm z-20">
                    {combatActive ? "[ RECHERCHE CIBLE... ]" : "[ COMBAT DÉSACTIVÉ ]"}
                  </div>
                )}
              </div>

              {/* Log */}
              <div className="combat-log bg-[var(--surface-highlight)] p-3 h-32 overflow-y-auto">
                {combatLog.length === 0 ? (
                  <div className="text-[var(--text-secondary)] text-xs">[ EN ATTENTE DE DONNÉES ]</div>
                ) : (
                  combatLog.map(entry => (
                    <div key={entry.id} className={`combat-log-entry log-${entry.type} text-xs mb-0.5`}>{">"} {entry.text}</div>
                  ))
                )}
              </div>

              {/* Zones */}
              <div className="mt-4">
                <h4 className="font-mono text-xs text-[var(--text-secondary)] mb-2 tracking-[0.2em]">ZONES</h4>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-2">
                  {zones.map(zone => (
                    <button key={zone.id} onClick={() => handleChangeZone(zone.id)}
                      className={`zone-card card-terminal p-2 text-left ${player.current_zone === zone.id ? "active" : ""}`}
                      data-testid={`zone-${zone.id}`}>
                      <div className="font-bold text-xs flex items-center gap-1">
                        <span>{zone.icon}</span> {zone.name}
                      </div>
                      <div className="font-mono text-[10px] text-[var(--text-secondary)]">XP: {zone.xp} | CR: {zone.cr}</div>
                    </button>
                  ))}
                </div>
              </div>
            </div>

            {/* Équipement */}
            <div className="card-terminal p-4">
              <h3 className="text-sm font-bold mb-3 flex items-center gap-2">
                <Shield size={16} className="text-[var(--primary)]" />
                ÉQUIPEMENT
              </h3>
              
              <div className="space-y-2">
                {Object.entries(player.equipment || {}).map(([slot, item]) => (
                  <div key={slot} className="flex items-center gap-2">
                    <div className="font-mono text-[10px] text-[var(--text-secondary)] w-16 uppercase">{slot}</div>
                    {item ? (
                      <div className="flex items-center gap-1 flex-1">
                        <ItemCard item={item} equipped small />
                        <button onClick={() => handleUnequip(slot)} className="text-[var(--accent-danger)] hover:text-white" data-testid={`unequip-${slot}`}>
                          <X size={12} />
                        </button>
                      </div>
                    ) : (
                      <div className="inventory-slot empty w-10 h-10"><span className="text-[var(--text-secondary)] text-xs">—</span></div>
                    )}
                  </div>
                ))}
              </div>

              {/* Ressources */}
              <div className="mt-4 pt-4 border-t border-[var(--border)]">
                <h4 className="font-mono text-xs text-[var(--text-secondary)] mb-2">RESSOURCES</h4>
                <div className="space-y-1 text-xs">
                  <div className="stat-row"><span className="stat-label">Data Shards</span><span className="stat-value">{formatNumber(player.resources?.data_shards || 0)}</span></div>
                  <div className="stat-row"><span className="stat-label">Crypto Bits</span><span className="stat-value">{formatNumber(player.resources?.crypto_bits || 0)}</span></div>
                  <div className="stat-row"><span className="stat-label">Net Packets</span><span className="stat-value">{formatNumber(player.resources?.net_packets || 0)}</span></div>
                </div>
              </div>
            </div>
          </div>
        )}

        {activeTab === "inventory" && (
          <div className="card-terminal p-4">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-sm font-bold flex items-center gap-2">
                <Package size={16} className="text-[var(--secondary)]" />
                INVENTAIRE ({player.inventory?.length || 0}/200)
              </h3>
              <div className="flex gap-2">
                <button onClick={() => handleSalvageBulk("JUNK")} className="btn-terminal text-xs py-1 px-2">
                  <Recycle size={12} /> Rebuts
                </button>
                <button onClick={() => handleSalvageBulk("COMMON")} className="btn-terminal text-xs py-1 px-2">
                  <Recycle size={12} /> Communs
                </button>
              </div>
            </div>
            
            {player.inventory?.length > 0 ? (
              <div className="grid grid-cols-6 sm:grid-cols-8 md:grid-cols-10 lg:grid-cols-12 gap-2">
                {player.inventory.map(item => (
                  <ItemCard key={item.id} item={item} onEquip={handleEquip} onSalvage={handleSalvage} small />
                ))}
              </div>
            ) : (
              <div className="text-center py-12 text-[var(--text-secondary)]">
                <Package size={48} className="mx-auto mb-4 opacity-50" />
                <p>[ INVENTAIRE VIDE ]</p>
              </div>
            )}
          </div>
        )}

        {activeTab === "guild" && <GuildPanel />}
        {activeTab === "events" && <EventsPanel />}
        {activeTab === "leaderboard" && <LeaderboardPanel />}
      </main>
    </div>
  );
};

// ==================== GUILD PANEL ====================

const GuildPanel = () => {
  const { player, refreshPlayer } = useGame();
  const [guild, setGuild] = useState(null);
  const [guilds, setGuilds] = useState([]);
  const [creating, setCreating] = useState(false);
  const [guildName, setGuildName] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => { fetchGuildData(); }, [player?.guild_id]);

  const fetchGuildData = async () => {
    setLoading(true);
    try {
      if (player?.guild_id) {
        const response = await axios.get(`${API}/guild/my`);
        setGuild(response.data.guild);
      } else {
        const response = await axios.get(`${API}/guilds`);
        setGuilds(response.data.guilds);
      }
    } catch (err) { console.error(err); }
    finally { setLoading(false); }
  };

  const handleCreate = async () => {
    try {
      await axios.post(`${API}/guild/create`, { name: guildName });
      await refreshPlayer();
      await fetchGuildData();
      setCreating(false);
      toast.success("Guilde créée !");
    } catch (err) { toast.error(err.response?.data?.detail || "Erreur"); }
  };

  const handleJoin = async (guildId) => {
    try {
      await axios.post(`${API}/guild/join`, { guild_id: guildId });
      await refreshPlayer();
      await fetchGuildData();
      toast.success("Guilde rejointe !");
    } catch (err) { toast.error(err.response?.data?.detail || "Erreur"); }
  };

  const handleLeave = async () => {
    try {
      await axios.post(`${API}/guild/leave`);
      await refreshPlayer();
      setGuild(null);
      await fetchGuildData();
      toast.success("Guilde quittée");
    } catch (err) { toast.error(err.response?.data?.detail || "Erreur"); }
  };

  if (loading) return <div className="flex justify-center py-12"><div className="loading-spinner" /></div>;

  if (guild) {
    return (
      <div className="card-terminal p-4">
        <div className="flex items-center justify-between mb-4">
          <div>
            <h3 className="text-xl font-bold text-glow-secondary">[{guild.tag}] {guild.name}</h3>
            <p className="text-[var(--text-secondary)] text-sm">{guild.description}</p>
          </div>
          <button onClick={handleLeave} className="btn-terminal-danger text-xs" data-testid="leave-guild-btn">QUITTER</button>
        </div>

        <div className="grid grid-cols-4 gap-3 mb-4">
          {[
            ["NIVEAU", guild.level, "var(--primary)"],
            ["MEMBRES", `${guild.members?.length || 0}/${guild.max_members}`, "var(--secondary)"],
            ["DÉGÂTS", formatNumber(guild.total_damage || 0), "var(--accent-danger)"],
            ["KILLS", formatNumber(guild.total_kills || 0), "var(--accent-warning)"]
          ].map(([label, value, color]) => (
            <div key={label} className="bg-[var(--surface-highlight)] p-3 text-center">
              <div className="font-mono text-xs text-[var(--text-secondary)]">{label}</div>
              <div className="text-lg font-bold" style={{ color }}>{value}</div>
            </div>
          ))}
        </div>

        <h4 className="font-mono text-xs text-[var(--text-secondary)] mb-2">MEMBRES</h4>
        <div className="space-y-1">
          {guild.members_info?.map(member => (
            <div key={member.user_id} className={`guild-member p-2 bg-[var(--surface-highlight)] flex justify-between ${member.role === "leader" ? "leader" : ""}`}>
              <span className="font-bold text-sm">{member.username}</span>
              <span className="font-mono text-xs text-[var(--text-secondary)]">Niv {member.level} • {member.role.toUpperCase()}</span>
            </div>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="card-terminal p-4">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-sm font-bold flex items-center gap-2"><Users size={16} className="text-[var(--secondary)]" /> GUILDES</h3>
        <button onClick={() => setCreating(true)} className="btn-terminal text-xs" data-testid="create-guild-btn">CRÉER UNE GUILDE</button>
      </div>

      {creating && (
        <div className="mb-4 p-3 bg-[var(--surface-highlight)] border border-[var(--primary)]">
          <input type="text" value={guildName} onChange={(e) => setGuildName(e.target.value)} className="input-terminal w-full mb-2" placeholder="Nom de la guilde (3-30 car.)" data-testid="guild-name-input" />
          <div className="flex gap-2">
            <button onClick={handleCreate} className="btn-terminal text-xs" data-testid="confirm-create-guild-btn">CRÉER</button>
            <button onClick={() => setCreating(false)} className="btn-terminal-danger text-xs">ANNULER</button>
          </div>
        </div>
      )}

      {guilds.length > 0 ? (
        <div className="space-y-2">
          {guilds.map(g => (
            <div key={g.id} className="card-terminal p-3 flex items-center justify-between">
              <div>
                <div className="font-bold text-sm">[{g.tag}] {g.name}</div>
                <div className="font-mono text-xs text-[var(--text-secondary)]">{g.member_count}/{g.max_members || 25} membres • Niveau {g.level}</div>
              </div>
              <button onClick={() => handleJoin(g.id)} className="btn-terminal-secondary text-xs" data-testid={`join-guild-${g.id}`}>REJOINDRE</button>
            </div>
          ))}
        </div>
      ) : (
        <div className="text-center py-8 text-[var(--text-secondary)]"><Users size={48} className="mx-auto mb-4 opacity-50" /><p>[ AUCUNE GUILDE ]</p></div>
      )}
    </div>
  );
};

// ==================== EVENTS PANEL ====================

const EventsPanel = () => {
  const { player, refreshPlayer } = useGame();
  const [event, setEvent] = useState(null);
  const [nextEvent, setNextEvent] = useState(null);
  const [timeRemaining, setTimeRemaining] = useState(0);
  const [attacking, setAttacking] = useState(false);

  useEffect(() => {
    fetchEvent();
    const interval = setInterval(fetchEvent, 10000);
    return () => clearInterval(interval);
  }, []);

  useEffect(() => {
    if (timeRemaining <= 0) return;
    const interval = setInterval(() => setTimeRemaining(prev => Math.max(0, prev - 1)), 1000);
    return () => clearInterval(interval);
  }, [timeRemaining]);

  const fetchEvent = async () => {
    try {
      const response = await axios.get(`${API}/events/current`);
      setEvent(response.data.event);
      setNextEvent(response.data.next_event);
      setTimeRemaining(response.data.time_remaining || response.data.time_until_next || 0);
    } catch (err) { console.error(err); }
  };

  const handleAttack = async () => {
    if (!event || attacking) return;
    setAttacking(true);
    try {
      const damage = (player?.stats?.atk || 10) * 100;
      const response = await axios.post(`${API}/events/attack`, { event_id: event.event_id, damage });
      
      if (response.data.defeated) {
        toast.success("BOSS VAINCU !");
      } else {
        toast.success(`${formatNumber(response.data.damage)} dégâts infligés !`);
      }
      await fetchEvent();
    } catch (err) { toast.error(err.response?.data?.detail || "Erreur attaque"); }
    finally { setAttacking(false); }
  };

  const handleClaim = async () => {
    try {
      const response = await axios.post(`${API}/events/claim?event_id=${event.event_id}`);
      toast.success(`Récompense: +${formatNumber(response.data.cr_reward)} CR + ${response.data.item.name}`);
      await refreshPlayer();
      await fetchEvent();
    } catch (err) { toast.error(err.response?.data?.detail || "Erreur réclamation"); }
  };

  const formatTime = (seconds) => {
    const m = Math.floor(seconds / 60);
    const s = seconds % 60;
    return `${m.toString().padStart(2, "0")}:${s.toString().padStart(2, "0")}`;
  };

  return (
    <div className="card-terminal p-4">
      <h3 className="text-sm font-bold mb-4 flex items-center gap-2"><Clock size={16} className="text-[var(--accent-warning)]" /> ÉVÉNEMENTS MONDIAUX</h3>

      {event ? (
        <div className="bg-[var(--surface-highlight)] p-4 border border-[var(--accent-danger)]">
          <div className="flex items-center justify-between mb-3">
            <div>
              <h4 className="text-xl font-bold text-glow-danger">{event.name}</h4>
              <p className="text-[var(--text-secondary)] text-sm">{event.desc}</p>
            </div>
            <div className="text-right">
              <div className="font-mono text-xs text-[var(--text-secondary)]">TEMPS RESTANT</div>
              <div className="text-xl font-bold text-[var(--accent-warning)]">{formatTime(timeRemaining)}</div>
            </div>
          </div>

          <div className="mb-4">
            <div className="flex justify-between mb-1">
              <span className="font-mono text-xs text-[var(--text-secondary)]">BOSS HP</span>
              <span className="font-mono text-xs text-[var(--accent-danger)]">{formatNumber(event.hp)} / {formatNumber(event.max_hp)}</span>
            </div>
            <div className="boss-health-track h-6">
              <div className="boss-health-fill" style={{ width: `${(event.hp / event.max_hp) * 100}%` }} />
            </div>
          </div>

          {event.hp > 0 ? (
            <button onClick={handleAttack} disabled={attacking} className="btn-terminal-danger w-full" data-testid="attack-boss-btn">
              {attacking ? "[ ATTAQUE... ]" : "[ ATTAQUER LE BOSS ]"}
            </button>
          ) : (
            <button onClick={handleClaim} className="btn-terminal w-full" data-testid="claim-reward-btn">
              [ RÉCLAMER RÉCOMPENSE ]
            </button>
          )}

          {event.contributions?.length > 0 && (
            <div className="mt-4">
              <h5 className="font-mono text-xs text-[var(--text-secondary)] mb-2">TOP CONTRIBUTEURS</h5>
              <div className="space-y-1">
                {event.contributions.sort((a, b) => b.damage - a.damage).slice(0, 5).map((contrib, i) => (
                  <div key={contrib.user_id} className="flex justify-between p-2 bg-[var(--surface)] text-xs">
                    <span><span className={`leaderboard-rank rank-${i + 1}`}>#{i + 1}</span> {contrib.username}</span>
                    <span className="font-mono text-[var(--accent-danger)]">{formatNumber(contrib.damage)} DMG</span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      ) : (
        <div className="text-center py-8">
          <Clock size={48} className="mx-auto mb-4 text-[var(--text-secondary)] opacity-50" />
          <p className="text-[var(--text-secondary)] mb-2">[ AUCUN ÉVÉNEMENT ACTIF ]</p>
          {nextEvent && (
            <p className="font-mono text-sm text-[var(--secondary)]">Prochain: {nextEvent.name} dans {formatTime(timeRemaining)}</p>
          )}
        </div>
      )}
    </div>
  );
};

// ==================== LEADERBOARD PANEL ====================

const LeaderboardPanel = () => {
  const [tab, setTab] = useState("players");
  const [players, setPlayers] = useState([]);
  const [guilds, setGuilds] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetch = async () => {
      setLoading(true);
      try {
        const [p, g] = await Promise.all([
          axios.get(`${API}/leaderboard/players`),
          axios.get(`${API}/leaderboard/guilds`)
        ]);
        setPlayers(p.data.players);
        setGuilds(g.data.guilds);
      } catch (err) { console.error(err); }
      finally { setLoading(false); }
    };
    fetch();
  }, []);

  if (loading) return <div className="flex justify-center py-12"><div className="loading-spinner" /></div>;

  return (
    <div className="card-terminal p-4">
      <div className="flex items-center gap-4 mb-4">
        <Trophy size={20} className="text-[var(--accent-warning)]" />
        <h3 className="text-sm font-bold">CLASSEMENT</h3>
      </div>

      <div className="flex gap-2 mb-4">
        <button onClick={() => setTab("players")} className={`nav-tab ${tab === "players" ? "active" : ""}`} data-testid="leaderboard-players-tab">JOUEURS</button>
        <button onClick={() => setTab("guilds")} className={`nav-tab ${tab === "guilds" ? "active" : ""}`} data-testid="leaderboard-guilds-tab">GUILDES</button>
      </div>

      {tab === "players" && (
        <div className="space-y-1">
          {players.map((p, i) => (
            <div key={i} className="leaderboard-row flex items-center justify-between p-2 bg-[var(--surface-highlight)] text-sm">
              <div className="flex items-center gap-3">
                <span className={`leaderboard-rank w-6 text-center rank-${i + 1}`}>#{i + 1}</span>
                <div>
                  <div className="font-bold">{p.username} {p.prestige > 0 && <span className="text-[var(--accent-warning)]">★{p.prestige}</span>}</div>
                  <div className="font-mono text-xs text-[var(--text-secondary)]">{p.class}</div>
                </div>
              </div>
              <div className="text-right">
                <div className="font-bold text-[var(--primary)]">Niv {p.level}</div>
                <div className="font-mono text-xs text-[var(--text-secondary)]">{formatNumber(p.kills)} kills</div>
              </div>
            </div>
          ))}
          {players.length === 0 && <div className="text-center py-8 text-[var(--text-secondary)]">[ AUCUNE DONNÉE ]</div>}
        </div>
      )}

      {tab === "guilds" && (
        <div className="space-y-1">
          {guilds.map((g, i) => (
            <div key={i} className="leaderboard-row flex items-center justify-between p-2 bg-[var(--surface-highlight)] text-sm">
              <div className="flex items-center gap-3">
                <span className={`leaderboard-rank w-6 text-center rank-${i + 1}`}>#{i + 1}</span>
                <div>
                  <div className="font-bold">[{g.tag}] {g.name}</div>
                  <div className="font-mono text-xs text-[var(--text-secondary)]">{g.member_count} membres</div>
                </div>
              </div>
              <div className="text-right">
                <div className="font-bold text-[var(--accent-danger)]">{formatNumber(g.total_damage)} DMG</div>
                <div className="font-mono text-xs text-[var(--text-secondary)]">Niveau {g.level}</div>
              </div>
            </div>
          ))}
          {guilds.length === 0 && <div className="text-center py-8 text-[var(--text-secondary)]">[ AUCUNE DONNÉE ]</div>}
        </div>
      )}
    </div>
  );
};

// ==================== PROTECTED ROUTE ====================

const ProtectedRoute = ({ children }) => {
  const { user, loading } = useAuth();
  const { player, loading: gameLoading } = useGame();

  if (loading || gameLoading) {
    return (
      <div className="min-h-screen bg-[var(--background)] flex items-center justify-center">
        <div className="text-center">
          <div className="loading-spinner mx-auto mb-4" />
          <p className="font-mono text-[var(--text-secondary)]">[ CHARGEMENT... ]</p>
        </div>
      </div>
    );
  }

  if (!user) return <Navigate to="/auth" replace />;
  if (!player) return <CharacterCreation />;
  return children;
};

// ==================== MAIN APP ====================

function App() {
  return (
    <div className="App">
      <BrowserRouter>
        <AuthProvider>
          <GameProvider>
            <Toaster position="top-right" toastOptions={{
              style: { background: "var(--surface)", border: "1px solid var(--border)", color: "var(--text-primary)", fontFamily: "Azeret Mono, monospace" }
            }} />
            <Routes>
              <Route path="/auth" element={<AuthPage />} />
              <Route path="/game" element={<ProtectedRoute><GameDashboard /></ProtectedRoute>} />
              <Route path="/" element={<Navigate to="/game" replace />} />
            </Routes>
          </GameProvider>
        </AuthProvider>
      </BrowserRouter>
    </div>
  );
}

export default App;
