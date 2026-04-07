import { useState, useEffect, createContext, useContext, useCallback } from "react";
import "@/App.css";
import { BrowserRouter, Routes, Route, Navigate, useNavigate } from "react-router-dom";
import axios from "axios";
import { Toaster, toast } from "sonner";
import { 
  Sword, Shield, Heart, Zap, Target, Skull, 
  Package, Users, Trophy, Clock, SignOut, Play,
  Crosshair, Cpu, Ghost, Cpu as CircuitBoard, Building,
  CaretRight, X, Star, Lightning, Drop, Eye
} from "@phosphor-icons/react";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Configure axios
axios.defaults.withCredentials = true;

// Auth Context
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

  useEffect(() => {
    checkAuth();
  }, [checkAuth]);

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

// Game Context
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
      console.error("Failed to fetch game data:", err);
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
      console.error("Failed to fetch player:", err);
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

// Auth Page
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
      if (Array.isArray(detail)) {
        setError(detail.map(e => e.msg || JSON.stringify(e)).join(" "));
      } else {
        setError(detail || err.message);
      }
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
            <p className="font-mono text-xs text-[var(--text-secondary)] tracking-[0.2em]">[ INITIALIZE CONNECTION ]</p>
          </div>

          <form onSubmit={handleSubmit} className="space-y-6">
            {!isLogin && (
              <div>
                <label className="font-mono text-xs text-[var(--text-secondary)] tracking-[0.2em] block mb-2">USERNAME</label>
                <input
                  type="text"
                  value={username}
                  onChange={(e) => setUsername(e.target.value)}
                  className="input-terminal w-full"
                  placeholder="Enter username"
                  data-testid="register-username-input"
                  required={!isLogin}
                />
              </div>
            )}
            
            <div>
              <label className="font-mono text-xs text-[var(--text-secondary)] tracking-[0.2em] block mb-2">EMAIL</label>
              <input
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="input-terminal w-full"
                placeholder="Enter email"
                data-testid="auth-email-input"
                required
              />
            </div>

            <div>
              <label className="font-mono text-xs text-[var(--text-secondary)] tracking-[0.2em] block mb-2">PASSWORD</label>
              <input
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="input-terminal w-full"
                placeholder="Enter password"
                data-testid="auth-password-input"
                required
              />
            </div>

            {error && (
              <div className="text-[var(--accent-danger)] text-sm font-mono" data-testid="auth-error">
                [ ERROR ] {error}
              </div>
            )}

            <button
              type="submit"
              disabled={submitting}
              className="btn-terminal w-full"
              data-testid="auth-submit-btn"
            >
              {submitting ? "[ CONNECTING... ]" : isLogin ? "[ LOGIN ]" : "[ REGISTER ]"}
            </button>
          </form>

          <div className="mt-6 text-center">
            <button
              onClick={() => setIsLogin(!isLogin)}
              className="text-[var(--secondary)] hover:text-[var(--primary)] font-mono text-xs transition-colors"
              data-testid="auth-toggle-btn"
            >
              {isLogin ? "NEW USER? CREATE ACCOUNT" : "EXISTING USER? LOGIN"}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

// Character Creation
const CharacterCreation = () => {
  const [selectedClass, setSelectedClass] = useState(null);
  const [creating, setCreating] = useState(false);
  const { classes, createCharacter } = useGame();
  const navigate = useNavigate();

  const classIcons = {
    HACKER: <Crosshair size={32} weight="duotone" />,
    NETRUNNER: <Lightning size={32} weight="duotone" />,
    CIPHER: <Shield size={32} weight="duotone" />,
    GHOST: <Ghost size={32} weight="duotone" />,
    ARCHITECT: <Building size={32} weight="duotone" />
  };

  const handleCreate = async () => {
    if (!selectedClass) return;
    setCreating(true);
    try {
      await createCharacter(selectedClass);
      toast.success("Character created!");
      navigate("/game");
    } catch (err) {
      toast.error(err.response?.data?.detail || "Failed to create character");
    } finally {
      setCreating(false);
    }
  };

  return (
    <div className="min-h-screen bg-[var(--background)] p-8">
      <div className="max-w-4xl mx-auto">
        <div className="text-center mb-12">
          <h1 className="text-4xl font-bold text-glow-secondary mb-4">SELECT YOUR CLASS</h1>
          <p className="font-mono text-sm text-[var(--text-secondary)]">Choose wisely, operator. Your class defines your combat style.</p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mb-8">
          {Object.entries(classes).map(([key, cls]) => (
            <div
              key={key}
              onClick={() => setSelectedClass(key)}
              className={`class-card card-terminal p-6 ${selectedClass === key ? "selected" : ""}`}
              data-testid={`class-card-${key.toLowerCase()}`}
            >
              <div className="flex items-center gap-4 mb-4">
                <div className="text-[var(--secondary)]">
                  {classIcons[key]}
                </div>
                <h3 className="text-xl font-bold">{cls.name}</h3>
              </div>
              <p className="text-[var(--text-secondary)] text-sm mb-4">{cls.desc}</p>
              <div className="space-y-2">
                {Object.entries(cls.stats).map(([stat, value]) => (
                  <div key={stat} className="stat-row">
                    <span className="stat-label">{stat}</span>
                    <span className="stat-value">{typeof value === "number" && value < 10 ? value.toFixed(1) : value}</span>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>

        <div className="text-center">
          <button
            onClick={handleCreate}
            disabled={!selectedClass || creating}
            className="btn-terminal text-lg px-12"
            data-testid="create-character-btn"
          >
            {creating ? "[ INITIALIZING... ]" : "[ BEGIN INFILTRATION ]"}
          </button>
        </div>
      </div>
    </div>
  );
};

// Rarity color helper
const getRarityColor = (rarity) => {
  const colors = {
    COMMON: "var(--rarity-common)",
    UNCOMMON: "var(--rarity-uncommon)",
    RARE: "var(--rarity-rare)",
    EPIC: "var(--rarity-epic)",
    LEGENDARY: "var(--rarity-legendary)",
    MYTHIC: "var(--rarity-mythic)"
  };
  return colors[rarity] || colors.COMMON;
};

// Item Component
const ItemCard = ({ item, onEquip, onSell, equipped = false }) => {
  const [showTooltip, setShowTooltip] = useState(false);
  
  if (!item) return null;

  return (
    <div
      className="relative"
      onMouseEnter={() => setShowTooltip(true)}
      onMouseLeave={() => setShowTooltip(false)}
    >
      <div
        className={`inventory-slot filled border-2`}
        style={{ borderColor: getRarityColor(item.rarity) }}
        data-testid={`item-${item.id}`}
      >
        <div className="text-center">
          <Cpu size={24} style={{ color: getRarityColor(item.rarity) }} />
          <div className="font-mono text-[10px] mt-1" style={{ color: getRarityColor(item.rarity) }}>
            {item.ilvl}
          </div>
        </div>
      </div>

      {showTooltip && (
        <div className="item-tooltip absolute left-full ml-2 top-0 w-64 p-4 z-50" style={{ borderColor: getRarityColor(item.rarity) }}>
          <div className="font-bold mb-2" style={{ color: getRarityColor(item.rarity) }}>{item.name}</div>
          <div className="font-mono text-xs text-[var(--text-secondary)] mb-3">{item.rarity} • iLvl {item.ilvl}</div>
          
          <div className="space-y-1 mb-3">
            <div className="stat-row">
              <span className="stat-label">{item.base_stat}</span>
              <span className="stat-value">+{item.base_value}</span>
            </div>
            {item.affixes?.map((affix, i) => (
              <div key={i} className="stat-row">
                <span className="stat-label text-[var(--secondary)]">{affix.name}</span>
                <span className="stat-value">+{affix.value.toFixed(1)} {affix.stat}</span>
              </div>
            ))}
          </div>

          {!equipped && (
            <div className="flex gap-2">
              <button onClick={() => onEquip?.(item)} className="btn-terminal text-xs flex-1" data-testid={`equip-${item.id}`}>
                EQUIP
              </button>
              <button onClick={() => onSell?.(item)} className="btn-terminal-danger text-xs flex-1" data-testid={`sell-${item.id}`}>
                SELL
              </button>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

// Main Game Dashboard
const GameDashboard = () => {
  const { user, logout } = useAuth();
  const { player, setPlayer, zones, refreshPlayer } = useGame();
  const [activeTab, setActiveTab] = useState("combat");
  const [combatLog, setCombatLog] = useState([]);
  const [combatActive, setCombatActive] = useState(false);
  const [currentEnemy, setCurrentEnemy] = useState(null);
  const navigate = useNavigate();

  // Combat loop
  useEffect(() => {
    if (!combatActive || !player) return;

    const interval = setInterval(async () => {
      try {
        const response = await axios.post(`${API}/player/combat`);
        const result = response.data;
        
        // Update combat log
        const logEntry = {
          id: Date.now(),
          text: result.is_crit 
            ? `CRITICAL HIT! ${result.damage_dealt} damage!` 
            : `Hit for ${result.damage_dealt} damage`,
          type: result.is_crit ? "crit" : "damage"
        };
        setCombatLog(prev => [logEntry, ...prev].slice(0, 50));

        if (result.killed) {
          setCombatLog(prev => [
            { id: Date.now() + 1, text: `${result.enemy.name} defeated!`, type: "xp" },
            { id: Date.now() + 2, text: `+${result.xp_gained} XP | +${result.credits_gained} Credits`, type: "xp" },
            ...prev
          ].slice(0, 50));

          if (result.loot) {
            setCombatLog(prev => [
              { id: Date.now() + 3, text: `LOOT: ${result.loot.name}`, type: "loot" },
              ...prev
            ].slice(0, 50));
            toast.success(`Loot: ${result.loot.name}!`);
          }

          if (result.level_up) {
            toast.success(`Level Up! Now level ${result.new_level}!`);
          }

          setCurrentEnemy(null);
        } else {
          setCurrentEnemy(result.enemy);
        }

        await refreshPlayer();
      } catch (err) {
        console.error("Combat error:", err);
      }
    }, 1000 / (player?.stats?.SPD || 1));

    return () => clearInterval(interval);
  }, [combatActive, player, refreshPlayer]);

  const handleChangeZone = async (zoneId) => {
    try {
      await axios.post(`${API}/player/change-zone?zone_id=${zoneId}`);
      setCurrentEnemy(null);
      await refreshPlayer();
      toast.success(`Moved to ${zones[zoneId].name}`);
    } catch (err) {
      toast.error(err.response?.data?.detail || "Failed to change zone");
    }
  };

  const handleEquip = async (item) => {
    try {
      await axios.post(`${API}/player/equip`, { item_id: item.id, slot: item.slot });
      await refreshPlayer();
      toast.success(`Equipped ${item.name}`);
    } catch (err) {
      toast.error(err.response?.data?.detail || "Failed to equip");
    }
  };

  const handleSell = async (item) => {
    try {
      const response = await axios.post(`${API}/player/sell-item?item_id=${item.id}`);
      await refreshPlayer();
      toast.success(`Sold for ${response.data.credits_gained} credits`);
    } catch (err) {
      toast.error(err.response?.data?.detail || "Failed to sell");
    }
  };

  const handleUnequip = async (slot) => {
    try {
      await axios.post(`${API}/player/unequip?slot=${slot}`);
      await refreshPlayer();
      toast.success("Unequipped item");
    } catch (err) {
      toast.error(err.response?.data?.detail || "Failed to unequip");
    }
  };

  const handleLogout = async () => {
    await logout();
    navigate("/auth");
  };

  if (!player) return null;

  const currentZone = zones[player.current_zone] || zones[0];

  return (
    <div className="min-h-screen bg-[var(--background)]">
      {/* Header */}
      <header className="border-b border-[var(--border)] bg-[var(--surface)]">
        <div className="flex items-center justify-between px-6 py-4">
          <div className="flex items-center gap-6">
            <h1 className="text-xl font-bold text-glow-primary">NEXUS BREACH</h1>
            <div className="font-mono text-sm">
              <span className="text-[var(--text-secondary)]">OPERATOR:</span>{" "}
              <span className="text-[var(--secondary)]">{player.username}</span>
            </div>
          </div>
          <div className="flex items-center gap-6">
            <div className="font-mono text-sm">
              <span className="text-[var(--accent-warning)]">{player.credits.toLocaleString()}</span>
              <span className="text-[var(--text-secondary)]"> CR</span>
            </div>
            <button onClick={handleLogout} className="text-[var(--text-secondary)] hover:text-[var(--accent-danger)] transition-colors" data-testid="logout-btn">
              <SignOut size={20} />
            </button>
          </div>
        </div>
        
        {/* Navigation */}
        <nav className="flex px-6 border-t border-[var(--border)]">
          {[
            { id: "combat", label: "COMBAT", icon: <Sword size={16} /> },
            { id: "inventory", label: "INVENTORY", icon: <Package size={16} /> },
            { id: "guild", label: "GUILD", icon: <Users size={16} /> },
            { id: "events", label: "EVENTS", icon: <Clock size={16} /> },
            { id: "leaderboard", label: "RANKING", icon: <Trophy size={16} /> }
          ].map(tab => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`nav-tab flex items-center gap-2 ${activeTab === tab.id ? "active" : ""}`}
              data-testid={`nav-${tab.id}`}
            >
              {tab.icon} {tab.label}
            </button>
          ))}
        </nav>
      </header>

      {/* Main Content */}
      <main className="p-6">
        {activeTab === "combat" && (
          <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
            {/* Player Stats */}
            <div className="card-terminal p-6">
              <h3 className="text-lg font-bold mb-4 flex items-center gap-2">
                <Cpu size={20} className="text-[var(--secondary)]" />
                OPERATOR STATS
              </h3>
              
              <div className="mb-4">
                <div className="flex justify-between mb-2">
                  <span className="font-mono text-xs text-[var(--text-secondary)]">LEVEL {player.level}</span>
                  <span className="font-mono text-xs text-[var(--secondary)]">{player.xp}/{player.xp_to_next} XP</span>
                </div>
                <div className="xp-bar-track">
                  <div className="xp-bar-fill" style={{ width: `${(player.xp / player.xp_to_next) * 100}%` }} />
                </div>
              </div>

              <div className="space-y-1">
                {player.stats && Object.entries(player.stats).filter(([k]) => !["MAX_HP"].includes(k)).map(([stat, value]) => (
                  <div key={stat} className="stat-row">
                    <span className="stat-label">{stat}</span>
                    <span className="stat-value">{typeof value === "number" ? (value < 10 ? value.toFixed(1) : Math.round(value)) : value}</span>
                  </div>
                ))}
              </div>

              <div className="mt-4 pt-4 border-t border-[var(--border)]">
                <div className="stat-row">
                  <span className="stat-label">KILLS</span>
                  <span className="stat-value">{player.kills.toLocaleString()}</span>
                </div>
                <div className="stat-row">
                  <span className="stat-label">TOTAL DMG</span>
                  <span className="stat-value">{player.total_damage.toLocaleString()}</span>
                </div>
              </div>
            </div>

            {/* Combat Area */}
            <div className="lg:col-span-2 card-terminal p-6">
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-lg font-bold flex items-center gap-2">
                  <Sword size={20} className="text-[var(--accent-danger)]" />
                  {currentZone.name}
                </h3>
                <button
                  onClick={() => setCombatActive(!combatActive)}
                  className={`btn-terminal ${combatActive ? "btn-terminal-danger" : ""}`}
                  data-testid="combat-toggle-btn"
                >
                  {combatActive ? "[ STOP ]" : "[ START ]"}
                </button>
              </div>

              <p className="text-[var(--text-secondary)] text-sm mb-6">{currentZone.desc}</p>

              {/* Enemy Display */}
              <div className="combat-area bg-[var(--surface-highlight)] p-8 mb-6 min-h-[200px] flex items-center justify-center relative scanlines">
                {currentEnemy ? (
                  <div className="enemy-container text-center z-20">
                    <div className="enemy-glow" />
                    <Skull size={64} className="text-[var(--accent-danger)] mx-auto mb-4" weight="duotone" />
                    <h4 className="text-xl font-bold text-glow-danger mb-2">{currentEnemy.name}</h4>
                    <div className="w-48 mx-auto">
                      <div className="boss-health-track">
                        <div 
                          className="boss-health-fill health-bar-fill" 
                          style={{ width: `${(currentEnemy.hp / currentEnemy.max_hp) * 100}%` }} 
                        />
                      </div>
                      <div className="font-mono text-xs mt-1 text-[var(--accent-danger)]">
                        {currentEnemy.hp.toLocaleString()} / {currentEnemy.max_hp.toLocaleString()} HP
                      </div>
                    </div>
                  </div>
                ) : (
                  <div className="text-[var(--text-secondary)] font-mono text-sm z-20">
                    {combatActive ? "[ SEARCHING FOR TARGET... ]" : "[ COMBAT OFFLINE ]"}
                  </div>
                )}
              </div>

              {/* Combat Log */}
              <div className="combat-log bg-[var(--surface-highlight)] p-4">
                {combatLog.length === 0 ? (
                  <div className="text-[var(--text-secondary)]">[ AWAITING COMBAT DATA ]</div>
                ) : (
                  combatLog.map(entry => (
                    <div key={entry.id} className={`combat-log-entry log-${entry.type} mb-1`}>
                      {">"} {entry.text}
                    </div>
                  ))
                )}
              </div>

              {/* Zone Selection */}
              <div className="mt-6">
                <h4 className="font-mono text-xs text-[var(--text-secondary)] mb-3 tracking-[0.2em]">SELECT ZONE</h4>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-2">
                  {zones.map(zone => (
                    <button
                      key={zone.id}
                      onClick={() => handleChangeZone(zone.id)}
                      className={`zone-card card-terminal p-3 text-left ${player.current_zone === zone.id ? "active" : ""}`}
                      data-testid={`zone-${zone.id}`}
                    >
                      <div className="font-bold text-sm">{zone.name}</div>
                      <div className="font-mono text-xs text-[var(--text-secondary)]">XP: {zone.xp}</div>
                    </button>
                  ))}
                </div>
              </div>
            </div>

            {/* Equipment */}
            <div className="card-terminal p-6">
              <h3 className="text-lg font-bold mb-4 flex items-center gap-2">
                <Shield size={20} className="text-[var(--primary)]" />
                EQUIPMENT
              </h3>
              
              <div className="space-y-3">
                {Object.entries(player.equipment || {}).map(([slot, item]) => (
                  <div key={slot} className="flex items-center gap-3">
                    <div className="font-mono text-xs text-[var(--text-secondary)] w-20 uppercase">{slot}</div>
                    {item ? (
                      <div className="flex-1 flex items-center gap-2">
                        <ItemCard item={item} equipped />
                        <button 
                          onClick={() => handleUnequip(slot)}
                          className="text-[var(--accent-danger)] hover:text-white transition-colors"
                          data-testid={`unequip-${slot}`}
                        >
                          <X size={16} />
                        </button>
                      </div>
                    ) : (
                      <div className="inventory-slot empty w-12 h-12">
                        <span className="text-[var(--text-secondary)] text-xs">—</span>
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {activeTab === "inventory" && (
          <div className="card-terminal p-6">
            <h3 className="text-lg font-bold mb-4 flex items-center gap-2">
              <Package size={20} className="text-[var(--secondary)]" />
              INVENTORY ({player.inventory?.length || 0} items)
            </h3>
            
            {player.inventory?.length > 0 ? (
              <div className="grid grid-cols-4 md:grid-cols-6 lg:grid-cols-8 gap-3">
                {player.inventory.map(item => (
                  <ItemCard key={item.id} item={item} onEquip={handleEquip} onSell={handleSell} />
                ))}
              </div>
            ) : (
              <div className="text-center py-12 text-[var(--text-secondary)]">
                <Package size={48} className="mx-auto mb-4 opacity-50" />
                <p>[ INVENTORY EMPTY ]</p>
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

// Guild Panel
const GuildPanel = () => {
  const { player, refreshPlayer } = useGame();
  const [guild, setGuild] = useState(null);
  const [guilds, setGuilds] = useState([]);
  const [creating, setCreating] = useState(false);
  const [guildName, setGuildName] = useState("");
  const [guildDesc, setGuildDesc] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchGuildData();
  }, [player?.guild_id]);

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
    } catch (err) {
      console.error("Failed to fetch guild data:", err);
    } finally {
      setLoading(false);
    }
  };

  const handleCreateGuild = async () => {
    try {
      await axios.post(`${API}/guild/create`, { name: guildName, description: guildDesc });
      await refreshPlayer();
      await fetchGuildData();
      setCreating(false);
      toast.success("Guild created!");
    } catch (err) {
      toast.error(err.response?.data?.detail || "Failed to create guild");
    }
  };

  const handleJoinGuild = async (guildId) => {
    try {
      await axios.post(`${API}/guild/join`, { guild_id: guildId });
      await refreshPlayer();
      await fetchGuildData();
      toast.success("Joined guild!");
    } catch (err) {
      toast.error(err.response?.data?.detail || "Failed to join guild");
    }
  };

  const handleLeaveGuild = async () => {
    try {
      await axios.post(`${API}/guild/leave`);
      await refreshPlayer();
      setGuild(null);
      await fetchGuildData();
      toast.success("Left guild");
    } catch (err) {
      toast.error(err.response?.data?.detail || "Failed to leave guild");
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center py-12">
        <div className="loading-spinner" />
      </div>
    );
  }

  if (guild) {
    return (
      <div className="card-terminal p-6">
        <div className="flex items-center justify-between mb-6">
          <div>
            <h3 className="text-2xl font-bold text-glow-secondary">{guild.name}</h3>
            <p className="text-[var(--text-secondary)]">{guild.description}</p>
          </div>
          <button onClick={handleLeaveGuild} className="btn-terminal-danger" data-testid="leave-guild-btn">
            LEAVE
          </button>
        </div>

        <div className="grid grid-cols-3 gap-4 mb-6">
          <div className="bg-[var(--surface-highlight)] p-4">
            <div className="font-mono text-xs text-[var(--text-secondary)]">LEVEL</div>
            <div className="text-2xl font-bold text-[var(--primary)]">{guild.level}</div>
          </div>
          <div className="bg-[var(--surface-highlight)] p-4">
            <div className="font-mono text-xs text-[var(--text-secondary)]">MEMBERS</div>
            <div className="text-2xl font-bold text-[var(--secondary)]">{guild.members?.length || 0}</div>
          </div>
          <div className="bg-[var(--surface-highlight)] p-4">
            <div className="font-mono text-xs text-[var(--text-secondary)]">TOTAL DMG</div>
            <div className="text-2xl font-bold text-[var(--accent-danger)]">{(guild.total_damage || 0).toLocaleString()}</div>
          </div>
        </div>

        <h4 className="font-mono text-xs text-[var(--text-secondary)] mb-3 tracking-[0.2em]">MEMBERS</h4>
        <div className="space-y-2">
          {guild.members?.map(member => (
            <div key={member.user_id} className={`guild-member p-3 bg-[var(--surface-highlight)] ${member.role === "leader" ? "leader" : ""}`}>
              <div className="flex items-center justify-between">
                <span className="font-bold">{member.username}</span>
                <span className="font-mono text-xs text-[var(--text-secondary)] uppercase">{member.role}</span>
              </div>
            </div>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="card-terminal p-6">
      <div className="flex items-center justify-between mb-6">
        <h3 className="text-lg font-bold flex items-center gap-2">
          <Users size={20} className="text-[var(--secondary)]" />
          GUILDS
        </h3>
        <button onClick={() => setCreating(true)} className="btn-terminal" data-testid="create-guild-btn">
          CREATE GUILD
        </button>
      </div>

      {creating && (
        <div className="mb-6 p-4 bg-[var(--surface-highlight)] border border-[var(--primary)]">
          <h4 className="font-bold mb-4">CREATE NEW GUILD</h4>
          <div className="space-y-4">
            <input
              type="text"
              value={guildName}
              onChange={(e) => setGuildName(e.target.value)}
              className="input-terminal w-full"
              placeholder="Guild Name"
              data-testid="guild-name-input"
            />
            <input
              type="text"
              value={guildDesc}
              onChange={(e) => setGuildDesc(e.target.value)}
              className="input-terminal w-full"
              placeholder="Description"
              data-testid="guild-desc-input"
            />
            <div className="flex gap-2">
              <button onClick={handleCreateGuild} className="btn-terminal" data-testid="confirm-create-guild-btn">
                CREATE
              </button>
              <button onClick={() => setCreating(false)} className="btn-terminal-danger">
                CANCEL
              </button>
            </div>
          </div>
        </div>
      )}

      {guilds.length > 0 ? (
        <div className="space-y-3">
          {guilds.map(g => (
            <div key={g.id} className="card-terminal p-4 flex items-center justify-between">
              <div>
                <div className="font-bold">{g.name}</div>
                <div className="font-mono text-xs text-[var(--text-secondary)]">
                  {g.members?.length || 0} members • Level {g.level}
                </div>
              </div>
              <button onClick={() => handleJoinGuild(g.id)} className="btn-terminal-secondary" data-testid={`join-guild-${g.id}`}>
                JOIN
              </button>
            </div>
          ))}
        </div>
      ) : (
        <div className="text-center py-12 text-[var(--text-secondary)]">
          <Users size={48} className="mx-auto mb-4 opacity-50" />
          <p>[ NO GUILDS AVAILABLE ]</p>
        </div>
      )}
    </div>
  );
};

// Events Panel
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
    const interval = setInterval(() => {
      setTimeRemaining(prev => Math.max(0, prev - 1));
    }, 1000);
    return () => clearInterval(interval);
  }, [timeRemaining]);

  const fetchEvent = async () => {
    try {
      const response = await axios.get(`${API}/events/current`);
      setEvent(response.data.event);
      setNextEvent(response.data.next_event);
      setTimeRemaining(response.data.time_remaining || 0);
    } catch (err) {
      console.error("Failed to fetch event:", err);
    }
  };

  const handleAttack = async () => {
    if (!event || attacking) return;
    setAttacking(true);
    try {
      const damage = player?.stats?.ATK || 10;
      const response = await axios.post(`${API}/events/attack`, { 
        event_id: event.event_id, 
        damage: damage * 10 
      });
      
      if (response.data.defeated) {
        toast.success("BOSS DEFEATED!");
      } else {
        toast.success(`Dealt ${response.data.damage.toLocaleString()} damage!`);
      }
      
      await fetchEvent();
      await refreshPlayer();
    } catch (err) {
      toast.error(err.response?.data?.detail || "Attack failed");
    } finally {
      setAttacking(false);
    }
  };

  const formatTime = (seconds) => {
    const m = Math.floor(seconds / 60);
    const s = seconds % 60;
    return `${m.toString().padStart(2, "0")}:${s.toString().padStart(2, "0")}`;
  };

  return (
    <div className="card-terminal p-6">
      <h3 className="text-lg font-bold mb-6 flex items-center gap-2">
        <Clock size={20} className="text-[var(--accent-warning)]" />
        WORLD EVENTS
      </h3>

      {event ? (
        <div className="bg-[var(--surface-highlight)] p-6 border border-[var(--accent-danger)]">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h4 className="text-2xl font-bold text-glow-danger">{event.name}</h4>
              <p className="text-[var(--text-secondary)]">{event.desc}</p>
            </div>
            <div className="text-right">
              <div className="font-mono text-xs text-[var(--text-secondary)]">TIME REMAINING</div>
              <div className="text-2xl font-bold text-[var(--accent-warning)]">{formatTime(timeRemaining)}</div>
            </div>
          </div>

          <div className="mb-6">
            <div className="flex justify-between mb-2">
              <span className="font-mono text-xs text-[var(--text-secondary)]">BOSS HP</span>
              <span className="font-mono text-xs text-[var(--accent-danger)]">
                {event.hp.toLocaleString()} / {event.max_hp.toLocaleString()}
              </span>
            </div>
            <div className="boss-health-track">
              <div className="boss-health-fill" style={{ width: `${(event.hp / event.max_hp) * 100}%` }} />
            </div>
          </div>

          <button 
            onClick={handleAttack} 
            disabled={attacking}
            className="btn-terminal-danger w-full text-lg"
            data-testid="attack-boss-btn"
          >
            {attacking ? "[ ATTACKING... ]" : "[ ATTACK BOSS ]"}
          </button>

          {event.contributors?.length > 0 && (
            <div className="mt-6">
              <h5 className="font-mono text-xs text-[var(--text-secondary)] mb-3 tracking-[0.2em]">TOP CONTRIBUTORS</h5>
              <div className="space-y-2">
                {event.contributors.sort((a, b) => b.damage - a.damage).slice(0, 5).map((contrib, i) => (
                  <div key={contrib.user_id} className="flex items-center justify-between p-2 bg-[var(--surface)]">
                    <div className="flex items-center gap-3">
                      <span className={`leaderboard-rank rank-${i + 1}`}>#{i + 1}</span>
                      <span>{contrib.username}</span>
                    </div>
                    <span className="font-mono text-[var(--accent-danger)]">{contrib.damage.toLocaleString()} DMG</span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      ) : (
        <div className="text-center py-12">
          <Clock size={64} className="mx-auto mb-4 text-[var(--text-secondary)] opacity-50" />
          <p className="text-[var(--text-secondary)] mb-2">[ NO ACTIVE EVENT ]</p>
          {nextEvent && (
            <p className="font-mono text-sm text-[var(--secondary)]">
              Next: {nextEvent.name}
            </p>
          )}
        </div>
      )}
    </div>
  );
};

// Leaderboard Panel
const LeaderboardPanel = () => {
  const [tab, setTab] = useState("players");
  const [players, setPlayers] = useState([]);
  const [guilds, setGuilds] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchLeaderboards();
  }, []);

  const fetchLeaderboards = async () => {
    setLoading(true);
    try {
      const [playersRes, guildsRes] = await Promise.all([
        axios.get(`${API}/leaderboard/players`),
        axios.get(`${API}/leaderboard/guilds`)
      ]);
      setPlayers(playersRes.data.players);
      setGuilds(guildsRes.data.guilds);
    } catch (err) {
      console.error("Failed to fetch leaderboards:", err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center py-12">
        <div className="loading-spinner" />
      </div>
    );
  }

  return (
    <div className="card-terminal p-6">
      <div className="flex items-center gap-4 mb-6">
        <Trophy size={24} className="text-[var(--accent-warning)]" />
        <h3 className="text-lg font-bold">LEADERBOARDS</h3>
      </div>

      <div className="flex gap-4 mb-6">
        <button 
          onClick={() => setTab("players")}
          className={`nav-tab ${tab === "players" ? "active" : ""}`}
          data-testid="leaderboard-players-tab"
        >
          PLAYERS
        </button>
        <button 
          onClick={() => setTab("guilds")}
          className={`nav-tab ${tab === "guilds" ? "active" : ""}`}
          data-testid="leaderboard-guilds-tab"
        >
          GUILDS
        </button>
      </div>

      {tab === "players" && (
        <div className="space-y-2">
          {players.map((p, i) => (
            <div key={i} className="leaderboard-row flex items-center justify-between p-3 bg-[var(--surface-highlight)]">
              <div className="flex items-center gap-4">
                <span className={`leaderboard-rank w-8 text-center rank-${i + 1}`}>#{i + 1}</span>
                <div>
                  <div className="font-bold">{p.username}</div>
                  <div className="font-mono text-xs text-[var(--text-secondary)]">{p.class}</div>
                </div>
              </div>
              <div className="text-right">
                <div className="font-bold text-[var(--primary)]">LVL {p.level}</div>
                <div className="font-mono text-xs text-[var(--text-secondary)]">{p.kills.toLocaleString()} kills</div>
              </div>
            </div>
          ))}
          {players.length === 0 && (
            <div className="text-center py-8 text-[var(--text-secondary)]">[ NO DATA ]</div>
          )}
        </div>
      )}

      {tab === "guilds" && (
        <div className="space-y-2">
          {guilds.map((g, i) => (
            <div key={i} className="leaderboard-row flex items-center justify-between p-3 bg-[var(--surface-highlight)]">
              <div className="flex items-center gap-4">
                <span className={`leaderboard-rank w-8 text-center rank-${i + 1}`}>#{i + 1}</span>
                <div>
                  <div className="font-bold">{g.name}</div>
                  <div className="font-mono text-xs text-[var(--text-secondary)]">{g.member_count} members</div>
                </div>
              </div>
              <div className="text-right">
                <div className="font-bold text-[var(--accent-danger)]">{g.total_damage.toLocaleString()} DMG</div>
                <div className="font-mono text-xs text-[var(--text-secondary)]">Level {g.level}</div>
              </div>
            </div>
          ))}
          {guilds.length === 0 && (
            <div className="text-center py-8 text-[var(--text-secondary)]">[ NO DATA ]</div>
          )}
        </div>
      )}
    </div>
  );
};

// Protected Route
const ProtectedRoute = ({ children }) => {
  const { user, loading } = useAuth();
  const { player, loading: gameLoading } = useGame();

  if (loading || gameLoading) {
    return (
      <div className="min-h-screen bg-[var(--background)] flex items-center justify-center">
        <div className="text-center">
          <div className="loading-spinner mx-auto mb-4" />
          <p className="font-mono text-[var(--text-secondary)]">[ LOADING... ]</p>
        </div>
      </div>
    );
  }

  if (!user) {
    return <Navigate to="/auth" replace />;
  }

  if (!player) {
    return <CharacterCreation />;
  }

  return children;
};

// Main App
function App() {
  return (
    <div className="App">
      <BrowserRouter>
        <AuthProvider>
          <GameProvider>
            <Toaster 
              position="top-right" 
              toastOptions={{
                style: {
                  background: "var(--surface)",
                  border: "1px solid var(--border)",
                  color: "var(--text-primary)",
                  fontFamily: "Azeret Mono, monospace"
                }
              }}
            />
            <Routes>
              <Route path="/auth" element={<AuthPage />} />
              <Route path="/game" element={
                <ProtectedRoute>
                  <GameDashboard />
                </ProtectedRoute>
              } />
              <Route path="/" element={<Navigate to="/game" replace />} />
            </Routes>
          </GameProvider>
        </AuthProvider>
      </BrowserRouter>
    </div>
  );
}

export default App;
