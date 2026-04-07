import { useState, useEffect, createContext, useContext, useCallback, useRef } from "react";
import "@/App.css";
import { BrowserRouter, Routes, Route, Navigate, useNavigate } from "react-router-dom";
import axios from "axios";
import { Toaster, toast } from "sonner";
import { 
  Sword, Shield, Heart, Zap, Target, Skull, Package, Users, Trophy, Clock, SignOut, Play, Stop,
  Crosshair, Ghost, Cpu, Lightning, Eye, Hammer, X, Coins, Diamond, Recycle, GameController,
  CaretDown, CaretRight, Lock, LockOpen, Check, Warning, ArrowUp, Gear,
  Wrench, Star, Scroll, Factory, TrendUp, CurrencyCircleDollar, Medal, ListChecks, CircleNotch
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
      const res = await axios.get(`${API}/auth/me`);
      setUser(res.data);
    } catch { setUser(null); }
    finally { setLoading(false); }
  }, []);

  useEffect(() => { checkAuth(); }, [checkAuth]);

  const login = async (email, password) => {
    const res = await axios.post(`${API}/auth/login`, { email, password });
    setUser(res.data);
  };

  const register = async (email, password, username) => {
    const res = await axios.post(`${API}/auth/register`, { email, password, username });
    setUser(res.data);
  };

  const logout = async () => {
    await axios.post(`${API}/auth/logout`);
    setUser(null);
  };

  return <AuthContext.Provider value={{ user, loading, login, register, logout }}>{children}</AuthContext.Provider>;
};

const GameContext = createContext(null);
const useGame = () => useContext(GameContext);

const GameProvider = ({ children }) => {
  const [joueur, setJoueur] = useState(null);
  const [classes, setClasses] = useState({});
  const [zones, setZones] = useState([]);
  const [slots, setSlots] = useState({});
  const [loading, setLoading] = useState(true);

  const fetchData = useCallback(async () => {
    try {
      const [c, z, s] = await Promise.all([
        axios.get(`${API}/jeu/classes`),
        axios.get(`${API}/jeu/zones`),
        axios.get(`${API}/jeu/slots`)
      ]);
      setClasses(c.data.classes);
      setZones(z.data.zones);
      setSlots(s.data.slots);
    } catch (e) { console.error(e); }
  }, []);

  const fetchJoueur = useCallback(async () => {
    try {
      const res = await axios.get(`${API}/joueur`);
      if (res.data.existe) setJoueur(res.data.joueur);
      else setJoueur(null);
    } catch (e) { console.error(e); }
    finally { setLoading(false); }
  }, []);

  useEffect(() => { fetchData(); fetchJoueur(); }, [fetchData, fetchJoueur]);

  const creerPerso = async (classe) => {
    const res = await axios.post(`${API}/joueur/creer`, { classe });
    setJoueur(res.data.joueur);
  };

  const refresh = async () => {
    const res = await axios.get(`${API}/joueur`);
    if (res.data.existe) setJoueur(res.data.joueur);
  };

  return <GameContext.Provider value={{ joueur, setJoueur, classes, zones, slots, loading, creerPerso, refresh }}>{children}</GameContext.Provider>;
};

// ==================== AUTH PAGE ====================

const AuthPage = () => {
  const [isLogin, setIsLogin] = useState(true);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [username, setUsername] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const { login, register } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      if (isLogin) await login(email, password);
      else await register(email, password, username);
      navigate("/game");
    } catch (err) {
      setError(err.response?.data?.detail || err.message);
    } finally { setLoading(false); }
  };

  return (
    <div className="auth-background min-h-screen flex items-center justify-center p-4">
      <div className="relative z-10 w-full max-w-md">
        <div className="card-terminal p-8">
          <div className="text-center mb-8">
            <h1 className="text-3xl font-bold text-glow-primary mb-2">NEXUS BREACH</h1>
            <p className="font-mono text-xs text-[var(--text-secondary)] tracking-[0.2em]">[ IDLE HACKING RPG ]</p>
          </div>
          <form onSubmit={handleSubmit} className="space-y-5">
            {!isLogin && (
              <div>
                <label className="font-mono text-xs text-[var(--text-secondary)] mb-1 block">PSEUDO</label>
                <input type="text" value={username} onChange={(e) => setUsername(e.target.value)}
                  className="input-terminal w-full" placeholder="Votre pseudo" required={!isLogin} data-testid="register-username" />
              </div>
            )}
            <div>
              <label className="font-mono text-xs text-[var(--text-secondary)] mb-1 block">EMAIL</label>
              <input type="email" value={email} onChange={(e) => setEmail(e.target.value)}
                className="input-terminal w-full" placeholder="votre@email.com" required data-testid="auth-email" />
            </div>
            <div>
              <label className="font-mono text-xs text-[var(--text-secondary)] mb-1 block">MOT DE PASSE</label>
              <input type="password" value={password} onChange={(e) => setPassword(e.target.value)}
                className="input-terminal w-full" placeholder="••••••••" required data-testid="auth-password" />
            </div>
            {error && <div className="text-[var(--accent-danger)] text-sm font-mono">[ ERREUR ] {error}</div>}
            <button type="submit" disabled={loading} className="btn-terminal w-full" data-testid="auth-submit">
              {loading ? "[ CONNEXION... ]" : isLogin ? "[ CONNEXION ]" : "[ CRÉER UN COMPTE ]"}
            </button>
          </form>
          <div className="mt-6 text-center">
            <button onClick={() => setIsLogin(!isLogin)} className="text-[var(--secondary)] hover:text-[var(--primary)] font-mono text-xs" data-testid="auth-toggle">
              {isLogin ? "NOUVEAU ? CRÉER UN COMPTE" : "DÉJÀ UN COMPTE ? CONNEXION"}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

// ==================== CHARACTER CREATION ====================

const ChoixClasse = () => {
  const [creating, setCreating] = useState(false);
  const { classes, creerPerso } = useGame();
  const navigate = useNavigate();
  const icons = {
    BRISEUR: <Sword size={28} weight="duotone" />,
    GARDIEN: <Shield size={28} weight="duotone" />,
    FANTOME: <Ghost size={28} weight="duotone" />,
    CHIFFREUR: <Cpu size={28} weight="duotone" />,
    COUREUR: <Lightning size={28} weight="duotone" />,
    ARCHITECTE: <Hammer size={28} weight="duotone" />
  };

  const handleSelect = async (key) => {
    if (creating) return;
    setCreating(true);
    try {
      await creerPerso(key);
      toast.success("Opérateur initialisé !");
      navigate("/game");
    } catch (err) {
      toast.error(err.response?.data?.detail || "Erreur");
      setCreating(false);
    }
  };

  return (
    <div className="min-h-screen bg-[var(--background)] p-6">
      <div className="max-w-5xl mx-auto">
        <div className="text-center mb-10">
          <h1 className="text-3xl font-bold text-glow-secondary mb-3">SÉLECTION DE CLASSE</h1>
          <p className="font-mono text-sm text-[var(--text-secondary)]">Cliquez sur une classe pour commencer</p>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {Object.entries(classes).map(([key, cls]) => (
            <div key={key} onClick={() => handleSelect(key)}
              className={`class-card card-terminal p-5 cursor-pointer ${creating ? "opacity-50" : ""}`}
              data-testid={`class-${key.toLowerCase()}`}>
              <div className="flex items-center gap-3 mb-3">
                <div className="text-[var(--secondary)]">{icons[key]}</div>
                <div>
                  <h3 className="text-lg font-bold">{cls.name}</h3>
                  <span className="text-xl">{cls.icon}</span>
                </div>
              </div>
              <p className="text-[var(--text-secondary)] text-xs mb-3">{cls.desc}</p>
              <div className="grid grid-cols-2 gap-x-4 gap-y-1 text-xs">
                {Object.entries(cls.stats).slice(0, 6).map(([s, v]) => (
                  <div key={s} className="flex justify-between">
                    <span className="text-[var(--text-secondary)] uppercase">{s}</span>
                    <span className="text-[var(--primary)] font-bold">{v}</span>
                  </div>
                ))}
              </div>
              <div className="mt-3 pt-3 border-t border-[var(--border)] text-center">
                <span className="font-mono text-xs text-[var(--primary)]">[ SÉLECTIONNER ]</span>
              </div>
            </div>
          ))}
        </div>
        {creating && <div className="text-center mt-8"><div className="loading-spinner mx-auto" /></div>}
      </div>
    </div>
  );
};

// ==================== HELPERS ====================

const couleurRarete = (r) => ({
  REBUT: "#556070", COMMUN: "#9aaabb", PEU_COMMUN: "#4caf6e", RARE: "#3d8bff",
  EPIQUE: "#b44fff", LEGENDAIRE: "#ff9500", MYTHIQUE: "#ff2d55"
}[r] || "#9aaabb");

const nomRarete = (r) => ({
  REBUT: "Rebut", COMMUN: "Commun", PEU_COMMUN: "Peu Commun", RARE: "Rare",
  EPIQUE: "Épique", LEGENDAIRE: "Légendaire", MYTHIQUE: "Mythique"
}[r] || r);

const fmt = (n) => {
  if (n >= 1e9) return (n / 1e9).toFixed(2) + "B";
  if (n >= 1e6) return (n / 1e6).toFixed(2) + "M";
  if (n >= 1e3) return (n / 1e3).toFixed(1) + "K";
  return n?.toLocaleString() || "0";
};

// ==================== ITEM TOOLTIP ====================

const ItemTooltip = ({ item, onEquip, onDecompile, onAmeliorer, canEquip = true, joueur }) => {
  if (!item) return null;
  const amelio = item.ameliorations || 0;
  const amelioMax = item.amelio_max || 5;
  const canAmel = amelio < amelioMax;
  const rareteMult = { REBUT: 0.5, COMMUN: 1, PEU_COMMUN: 2, RARE: 4, EPIQUE: 8, LEGENDAIRE: 20, MYTHIQUE: 50 };
  const mult = rareteMult[item.rarete] || 1;
  const coutCredits = Math.floor(10000 * mult * (1 + amelio * 0.5));
  const chanceBase = { 0: 90, 1: 80, 2: 65, 3: 50, 4: 35, 5: 25, 6: 15 };
  let chance = chanceBase[amelio] || 10;

  return (
    <div className="bg-[var(--surface)] border border-[var(--border)] p-4 w-80" style={{ borderTopColor: couleurRarete(item.rarete), borderTopWidth: 3 }}>
      <div className="flex items-start justify-between mb-3">
        <div className="font-bold text-lg" style={{ color: couleurRarete(item.rarete) }}>{item.nom}</div>
        <span className="px-2 py-0.5 text-xs font-bold rounded" style={{ backgroundColor: couleurRarete(item.rarete), color: "#000" }}>
          {nomRarete(item.rarete).toUpperCase()}
        </span>
      </div>
      <div className="text-xs text-[var(--text-secondary)] space-y-1 mb-3">
        <div>{item.slot_icon} {item.slot_nom}</div>
        <div>iLvl: {item.ilvl} | Ratio: {item.ratio} | Niv Requis: {item.niveau_requis}</div>
        <div>Améliorations: {amelio}/{amelioMax}</div>
      </div>
      <div className="border-t border-[var(--border)] pt-3 mb-3">
        <div className="text-[var(--primary)] text-sm font-bold">
          +{item.stat_implicite?.valeur?.toFixed(1)}{item.stat_implicite?.fmt === "%" ? "%" : ""} {item.stat_implicite?.name}
        </div>
      </div>
      {item.affixes?.length > 0 && (
        <div className="space-y-1 mb-4">
          {item.affixes.map((af, i) => (
            <div key={i} className="text-sm">
              <span className="text-[var(--secondary)]">{af.name} (T{af.tier})</span>
              <span className="text-white ml-1">+{af.valeur?.toFixed(2)}{af.fmt === "%" ? "%" : ""}</span>
            </div>
          ))}
        </div>
      )}
      {canAmel && onAmeliorer && (
        <div className="border-t border-[var(--border)] pt-3 mb-3">
          <div className="text-xs text-[var(--accent-warning)] font-bold mb-2 flex items-center gap-1">
            <Wrench size={12} /> AMÉLIORER +{amelio + 1} ({chance}%)
          </div>
          <div className="text-xs mb-2 flex gap-3">
            <span className="text-[var(--text-secondary)]">Coût: <span className="text-[var(--accent-warning)]">{fmt(coutCredits)} CR</span></span>
          </div>
          <button onClick={() => onAmeliorer?.(item)} className="btn-terminal w-full text-xs py-2 border-[var(--accent-warning)] text-[var(--accent-warning)]" data-testid={`ameliorer-btn-${item.id}`}>
            AMÉLIORER ({chance}%)
          </button>
        </div>
      )}
      <div className="space-y-2">
        {canEquip && <button onClick={() => onEquip?.(item)} className="btn-terminal w-full text-xs py-2" data-testid={`equip-btn-${item.id}`}>ÉQUIPER</button>}
        <button onClick={() => onDecompile?.(item)} className="btn-terminal-danger w-full text-xs py-2" data-testid={`decompile-btn-${item.id}`}>DÉCOMPILER</button>
      </div>
    </div>
  );
};

// ==================== INTRUSION PANEL (Animated Hacking) ====================

const IntrusionPanel = () => {
  const { joueur, zones, refresh } = useGame();
  const [combatActive, setCombatActive] = useState(false);
  const [combatLog, setCombatLog] = useState([]);
  const [combatStats, setCombatStats] = useState({ kills: 0, xp: 0, cr: 0, streak: 0 });
  const [hackLines, setHackLines] = useState([]);
  const combatRef = useRef(null);
  const logRef = useRef(null);

  const zoneIdx = joueur?.zone_actuelle || 0;
  const zoneData = zones[zoneIdx] || {};
  const playerStats = joueur?.stats || {};

  const addHackLine = useCallback(() => {
    const lines = [
      "Scanning port 443...", "Injecting payload...", "Bypassing firewall...",
      "Extracting data packets...", "Decrypting hash...", "Overriding access control...",
      "Compiling exploit...", "Spawning shell...", "Escalating privileges...",
      "Cracking encryption layer...", "Tunneling through proxy...", "Sniffing network traffic...",
      "Deploying rootkit...", "Brute forcing auth...", "Hijacking session...",
      `> nmap -sS ${Math.floor(Math.random()*255)}.${Math.floor(Math.random()*255)}.${Math.floor(Math.random()*255)}.0/24`,
      `> ssh root@${Math.floor(Math.random()*255)}.${Math.floor(Math.random()*255)}.${Math.floor(Math.random()*255)}.${Math.floor(Math.random()*255)}`,
      `> curl -X POST /api/exploit --data "${Array.from({length:8},()=>'0123456789abcdef'[Math.floor(Math.random()*16)]).join('')}"`,
      `> SELECT * FROM users WHERE admin=1; -- ${Math.floor(Math.random()*999)}`,
      `> chmod 777 /etc/shadow && cat /etc/passwd | head -${Math.floor(Math.random()*20)+1}`,
    ];
    setHackLines(prev => [...prev.slice(-15), { text: lines[Math.floor(Math.random() * lines.length)], id: Date.now(), type: Math.random() > 0.3 ? "ok" : "warn" }]);
  }, []);

  const doTick = useCallback(async () => {
    if (!combatActive || !joueur) return;

    const atk = playerStats.atk || 10;
    const kills = Math.max(1, Math.floor(atk / (zoneData.defense || 10)));
    const damage = kills * atk;

    try {
      const res = await axios.post(`${API}/joueur/sync-combat`, {
        kills, damage, boss: false, streak: combatStats.streak + kills
      });

      setCombatStats(prev => ({
        kills: prev.kills + kills,
        xp: prev.xp + (res.data.xp_gain || 0),
        cr: prev.cr + (res.data.cr_gain || 0),
        streak: prev.streak + kills
      }));

      const logEntry = {
        id: Date.now(),
        type: "success",
        text: `INTRUSION RÉUSSIE`,
        details: `(${kills}x) +${fmt(res.data.xp_gain)}xp +${fmt(res.data.cr_gain)}cr [+${res.data.chips_gain} chips]`,
        ressources: `+${fmt(res.data.res_snippets)} snip +${fmt(res.data.res_cycles)} cyc +${fmt(res.data.res_hashes)} hash +${fmt(res.data.res_packets)} pkt`,
        drops: res.data.drops?.length || 0,
        level_up: res.data.niveau_up
      };
      setCombatLog(prev => [logEntry, ...prev].slice(0, 50));

      if (res.data.niveau_up) toast.success(`NIVEAU ${res.data.niveau_up} !`);
      if (res.data.drops?.length > 0) toast(`+${res.data.drops.length} items trouvés !`);

      await refresh();
    } catch (e) { console.error(e); }
  }, [combatActive, joueur, playerStats.atk, zoneData.defense, combatStats.streak, refresh]);

  useEffect(() => {
    if (combatActive) {
      combatRef.current = setInterval(doTick, 3000);
      const hackInt = setInterval(addHackLine, 400);
      return () => { clearInterval(combatRef.current); clearInterval(hackInt); };
    } else {
      if (combatRef.current) clearInterval(combatRef.current);
    }
  }, [combatActive, doTick, addHackLine]);

  const changerZone = async (zId) => {
    try {
      await axios.post(`${API}/joueur/changer-zone?zone_id=${zId}`);
      setCombatStats({ kills: 0, xp: 0, cr: 0, streak: 0 });
      setCombatLog([]);
      setHackLines([]);
      await refresh();
    } catch (e) { toast.error(e.response?.data?.detail || "Erreur"); }
  };

  return (
    <div className="space-y-4">
      {/* Zone Selection */}
      <div className="card-terminal p-4">
        <div className="text-xs text-[var(--text-secondary)] mb-3">[ - ] RÉSEAU D'INTRUSION</div>
        <div className="grid grid-cols-4 gap-2">
          {zones.map((z, i) => (
            <button key={i} onClick={() => changerZone(i)}
              className={`p-3 text-left text-xs border transition-all ${i === joueur?.zone_actuelle
                ? "border-[var(--primary)] bg-[var(--surface-highlight)]"
                : "border-[var(--border)] hover:border-[var(--secondary)]"}`}
              data-testid={`zone-${i}`}>
              <div className="font-bold text-sm mb-1">{z.name}</div>
              <div className="text-[var(--text-secondary)]">Niv {z.niveau_min}+</div>
              <div className="text-[var(--text-secondary)] mt-1">RARETÉ: {z.bonus_rarete}x | CR: {z.bonus_cr}x</div>
            </button>
          ))}
        </div>
      </div>

      {/* Combat Control + Animated Terminal */}
      <div className="grid grid-cols-2 gap-4">
        <div className="card-terminal p-4">
          <div className="flex justify-between items-center mb-3">
            <div className="text-xs text-[var(--text-secondary)]">[ - ] HACKING : {zoneData.name}</div>
            <button onClick={() => { setCombatActive(!combatActive); if (combatActive) setCombatStats(s => ({...s, streak: 0})); }}
              className={`px-4 py-2 text-xs font-bold ${combatActive ? "btn-terminal-danger" : "btn-terminal"}`}
              data-testid="combat-toggle">
              {combatActive ? <><Stop size={14} className="inline mr-1" /> ARRÊTER</> : <><Play size={14} className="inline mr-1" /> HACKER</>}
            </button>
          </div>

          {/* Animated Hacking Terminal */}
          <div className="bg-black/60 border border-[var(--border)] p-3 font-mono text-xs h-64 overflow-hidden relative" data-testid="hack-terminal">
            {!combatActive && hackLines.length === 0 && (
              <div className="text-[var(--text-secondary)] text-center mt-20">
                <Crosshair size={32} className="mx-auto mb-2 opacity-50" />
                <div>En attente d'intrusion...</div>
                <div className="mt-1 text-[var(--primary)]">[ CLIQUEZ HACKER ]</div>
              </div>
            )}
            <div className="space-y-0.5">
              {hackLines.map((line) => (
                <div key={line.id} className="hack-line-animate flex items-start gap-1" style={{ animationDuration: "0.3s" }}>
                  <span className={line.type === "ok" ? "text-[var(--primary)]" : "text-[var(--accent-warning)]"}>
                    {line.type === "ok" ? "+" : "!"}
                  </span>
                  <span className="text-[var(--text-secondary)] opacity-50">[LOG]</span>
                  <span className={line.type === "ok" ? "text-green-400" : "text-yellow-400"}>{line.text}</span>
                </div>
              ))}
              {combatActive && <span className="inline-block w-2 h-4 bg-[var(--primary)] animate-pulse ml-1" />}
            </div>
          </div>

          {/* Session Stats */}
          <div className="grid grid-cols-4 gap-2 mt-3">
            {[["KILLS", combatStats.kills, "var(--accent-danger)"], ["XP", combatStats.xp, "var(--primary)"],
              ["CRÉDITS", combatStats.cr, "var(--accent-warning)"], ["SÉRIE", combatStats.streak, "var(--secondary)"]].map(([l, v, c]) => (
              <div key={l} className="bg-[var(--surface-highlight)] p-2 text-center">
                <div className="text-[10px] text-[var(--text-secondary)]">{l}</div>
                <div className="font-bold text-sm" style={{ color: c }}>{fmt(v)}</div>
              </div>
            ))}
          </div>
        </div>

        {/* Combat Log */}
        <div className="card-terminal p-4">
          <div className="text-xs text-[var(--text-secondary)] mb-3">[ - ] JOURNAL D'INTRUSION</div>
          <div className="h-80 overflow-y-auto space-y-2 font-mono text-xs" ref={logRef}>
            {combatLog.length === 0 ? (
              <div className="text-[var(--text-secondary)] text-center mt-20">Aucune activité</div>
            ) : combatLog.map(log => (
              <div key={log.id} className={`p-2 border-l-2 ${log.type === "success" ? "border-l-[var(--primary)] bg-[var(--surface-highlight)]" : "border-l-[var(--accent-danger)]"}`}>
                <div className="flex justify-between items-center">
                  <span className="text-[var(--primary)] font-bold">{log.text}</span>
                  {log.level_up && <span className="text-[var(--accent-warning)] font-bold">NIV {log.level_up}!</span>}
                </div>
                <div className="text-green-400 mt-0.5">{log.details}</div>
                <div className="text-[var(--secondary)] mt-0.5">{log.ressources}</div>
                {log.drops > 0 && <div className="text-[var(--accent-warning)] mt-0.5">+{log.drops} items</div>}
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};

// ==================== INVENTAIRE PANEL ====================

const InventairePanel = () => {
  const { joueur, refresh } = useGame();
  const [selectedItem, setSelectedItem] = useState(null);
  const [filter, setFilter] = useState("all");

  const equiper = async (item) => {
    try {
      await axios.post(`${API}/joueur/equiper`, { item_id: item.id });
      await refresh();
      setSelectedItem(null);
      toast.success("Équipé !");
    } catch (e) { toast.error(e.response?.data?.detail || "Erreur"); }
  };

  const decompiler = async (item) => {
    try {
      const res = await axios.post(`${API}/joueur/decompiler?item_id=${item.id}`);
      await refresh();
      setSelectedItem(null);
      toast.success(`+${fmt(res.data.credits)} CR | +${res.data.chips} Chips`);
    } catch (e) { toast.error(e.response?.data?.detail || "Erreur"); }
  };

  const ameliorer = async (item) => {
    try {
      const res = await axios.post(`${API}/joueur/ameliorer`, { item_id: item.id, slots_verrouilles: [] });
      await refresh();
      if (res.data.reussite) {
        toast.success(`Amélioration réussie ! (+${res.data.item.ameliorations})`);
        setSelectedItem(res.data.item);
      } else {
        toast.error("Amélioration échouée !");
      }
    } catch (e) { toast.error(e.response?.data?.detail || "Erreur"); }
  };

  const decompMasse = async (rarete) => {
    try {
      const res = await axios.post(`${API}/joueur/decompiler-masse?rarete_max=${rarete}`);
      await refresh();
      toast.success(`${res.data.items_decompiles} items | +${fmt(res.data.credits)} CR | +${res.data.chips} Chips`);
    } catch (e) { toast.error(e.response?.data?.detail || "Erreur"); }
  };

  const inv = joueur?.inventaire || [];
  const equip = joueur?.equipement || {};
  const rareteOrder = ["MYTHIQUE", "LEGENDAIRE", "EPIQUE", "RARE", "PEU_COMMUN", "COMMUN", "REBUT"];
  const filtered = filter === "all" ? inv : inv.filter(i => i.rarete === filter);
  const sorted = [...filtered].sort((a, b) => rareteOrder.indexOf(a.rarete) - rareteOrder.indexOf(b.rarete));

  return (
    <div className="grid grid-cols-3 gap-4">
      {/* Equipment */}
      <div className="card-terminal p-4">
        <div className="text-xs text-[var(--text-secondary)] mb-3">[ - ] ÉQUIPEMENT</div>
        <div className="space-y-2">
          {Object.entries(equip).map(([slot, item]) => (
            <div key={slot} onClick={() => item && setSelectedItem(item)}
              className={`p-2 border text-xs cursor-pointer transition-all ${item ? "border-l-2 hover:bg-[var(--surface-highlight)]" : "border-[var(--border)] opacity-50"}`}
              style={item ? { borderLeftColor: couleurRarete(item.rarete) } : {}}>
              <div className="flex justify-between">
                <span className="text-[var(--text-secondary)] uppercase">{slot}</span>
                {item && <span style={{ color: couleurRarete(item.rarete) }} className="truncate ml-2 font-bold">{item.nom}</span>}
                {!item && <span className="text-[var(--text-secondary)]">- vide -</span>}
              </div>
            </div>
          ))}
        </div>
        <div className="mt-4 space-y-1">
          <div className="text-xs text-[var(--text-secondary)] mb-2">AUTO-DÉCOMP</div>
          {["REBUT", "COMMUN", "PEU_COMMUN"].map(r => (
            <button key={r} onClick={() => decompMasse(r)} className="btn-terminal-danger text-[10px] px-2 py-1 mr-1" data-testid={`mass-decomp-${r}`}>
              {nomRarete(r)}
            </button>
          ))}
        </div>
      </div>

      {/* Inventory */}
      <div className="card-terminal p-4">
        <div className="flex justify-between items-center mb-3">
          <div className="text-xs text-[var(--text-secondary)]">[ - ] INVENTAIRE ({inv.length}/100)</div>
          <select value={filter} onChange={e => setFilter(e.target.value)} className="bg-[var(--surface)] border border-[var(--border)] text-xs text-white px-2 py-1">
            <option value="all">Tout</option>
            {rareteOrder.map(r => <option key={r} value={r}>{nomRarete(r)}</option>)}
          </select>
        </div>
        <div className="grid grid-cols-1 gap-1 max-h-[500px] overflow-y-auto">
          {sorted.map(item => (
            <div key={item.id} onClick={() => setSelectedItem(item)}
              className={`p-2 border-l-2 text-xs cursor-pointer hover:bg-[var(--surface-highlight)] transition-colors ${selectedItem?.id === item.id ? "bg-[var(--surface-highlight)]" : ""}`}
              style={{ borderLeftColor: couleurRarete(item.rarete) }}
              data-testid={`inv-item-${item.id}`}>
              <div className="flex justify-between">
                <span style={{ color: couleurRarete(item.rarete) }} className="font-bold truncate">{item.nom}</span>
                <span className="text-[var(--text-secondary)] ml-2 whitespace-nowrap">Niv{item.niveau_requis}</span>
              </div>
              <div className="text-[var(--text-secondary)] mt-0.5">{item.slot_nom} | iLvl {item.ilvl}</div>
            </div>
          ))}
          {sorted.length === 0 && <div className="text-[var(--text-secondary)] text-center py-8">Inventaire vide</div>}
        </div>
      </div>

      {/* Item Details */}
      <div>
        {selectedItem ? (
          <ItemTooltip item={selectedItem} onEquip={equiper} onDecompile={decompiler} onAmeliorer={ameliorer} joueur={joueur}
            canEquip={selectedItem.niveau_requis <= joueur.niveau && joueur.inventaire?.some(i => i.id === selectedItem.id)} />
        ) : (
          <div className="card-terminal p-4 text-center text-[var(--text-secondary)] text-xs py-12">
            Sélectionnez un item
          </div>
        )}
      </div>
    </div>
  );
};

// ==================== FARMING PANEL ====================

const FarmingPanel = () => {
  const { joueur, refresh } = useGame();
  const [activites, setActivites] = useState({});
  const [loading, setLoading] = useState(true);

  const fetchStatus = useCallback(async () => {
    try {
      const res = await axios.get(`${API}/joueur/activite/status`);
      setActivites(res.data.activites);
    } catch (e) { console.error(e); }
    finally { setLoading(false); }
  }, []);

  useEffect(() => {
    fetchStatus();
    const int = setInterval(fetchStatus, 10000);
    return () => clearInterval(int);
  }, [fetchStatus]);

  const toggle = async (actId) => {
    try {
      const res = await axios.post(`${API}/joueur/activite/toggle`, { activite: actId, duree_secondes: 0 });
      if (!res.data.active && res.data.ressources_gagnees > 0) {
        toast.success(`+${fmt(res.data.ressources_gagnees)} ressources | +${fmt(res.data.xp_gagnees)} XP`);
      }
      await fetchStatus();
      await refresh();
    } catch (e) { toast.error(e.response?.data?.detail || "Erreur"); }
  };

  const iconsAct = { code: "{ }", compute: "CPU", mine: "#", sniff: "~" };
  const colorsAct = { code: "var(--primary)", compute: "var(--secondary)", mine: "var(--accent-warning)", sniff: "var(--accent-danger)" };

  if (loading) return <div className="flex justify-center py-12"><div className="loading-spinner" /></div>;

  return (
    <div className="space-y-4">
      <div className="card-terminal p-4">
        <div className="text-xs text-[var(--text-secondary)] mb-3">[ - ] RESSOURCES ACTUELLES</div>
        <div className="grid grid-cols-4 gap-3">
          {[["Snippets", joueur?.ressources?.snippets || 0, "var(--primary)"],
            ["Cycles", joueur?.ressources?.cycles || 0, "var(--secondary)"],
            ["Hashes", joueur?.ressources?.hashes || 0, "var(--accent-warning)"],
            ["Packets", joueur?.ressources?.packets || 0, "var(--accent-danger)"],
          ].map(([nom, val, color]) => (
            <div key={nom} className="bg-[var(--surface-highlight)] p-3 text-center">
              <div className="text-xs text-[var(--text-secondary)]">{nom.toUpperCase()}</div>
              <div className="font-bold text-lg" style={{ color }}>{fmt(val)}</div>
            </div>
          ))}
        </div>
      </div>

      <div className="grid grid-cols-2 gap-4">
        {Object.entries(activites).map(([actId, act]) => (
          <div key={actId} className={`card-terminal p-4 ${act.active ? "glow-primary" : ""}`} data-testid={`farming-${actId}`}>
            <div className="flex items-center justify-between mb-3">
              <div className="flex items-center gap-2">
                <span className="text-2xl font-mono font-bold" style={{ color: colorsAct[actId] }}>{iconsAct[actId]}</span>
                <div>
                  <div className="font-bold text-sm">{act.nom}</div>
                  <div className="text-xs text-[var(--text-secondary)]">{act.desc}</div>
                </div>
              </div>
              <div className={`w-3 h-3 rounded-full ${act.active ? "bg-[var(--primary)] animate-pulse" : "bg-[var(--text-secondary)]"}`} />
            </div>
            <div className="space-y-2 mb-3">
              <div className="flex justify-between text-xs">
                <span className="text-[var(--text-secondary)]">Niv {act.niveau}</span>
                <span className="text-[var(--text-secondary)]">{act.taux_par_min}/min</span>
              </div>
              <div className="xp-bar-track h-2">
                <div className="xp-bar-fill" style={{ width: `${(act.xp / act.xp_prochain) * 100}%` }} />
              </div>
              <div className="text-[10px] text-[var(--text-secondary)]">XP: {fmt(act.xp)} / {fmt(act.xp_prochain)}</div>
              {act.active && act.en_attente > 0 && (
                <div className="text-xs text-[var(--primary)]">En attente: ~{fmt(act.en_attente)}</div>
              )}
            </div>
            <button onClick={() => toggle(actId)}
              className={`w-full text-xs py-2 ${act.active ? "btn-terminal-danger" : "btn-terminal"}`}
              data-testid={`farming-toggle-${actId}`}>
              {act.active ? <><Stop size={12} className="inline mr-1" /> ARRÊTER & COLLECTER</> : <><Play size={12} className="inline mr-1" /> DÉMARRER</>}
            </button>
          </div>
        ))}
      </div>
    </div>
  );
};

// ==================== CONTRATS PANEL (Refonte) ====================

const ContratsPanel = () => {
  const { joueur, refresh } = useGame();
  const [contrats, setContrats] = useState([]);
  const [contratActif, setContratActif] = useState(null);
  const [loading, setLoading] = useState(true);
  const [nextReset, setNextReset] = useState("");

  useEffect(() => {
    const fetch = async () => {
      try {
        const res = await axios.get(`${API}/joueur/contrats`);
        setContrats(res.data.contrats);
        setContratActif(res.data.contrat_actif);
      } catch (e) { console.error(e); }
      finally { setLoading(false); }
    };
    fetch();
  }, [joueur]);

  // Timer next reset
  useEffect(() => {
    const update = () => {
      const now = new Date();
      const reset = new Date(now);
      reset.setUTCHours(24, 0, 0, 0);
      const diff = reset - now;
      const h = Math.floor(diff / 3600000);
      const m = Math.floor((diff % 3600000) / 60000);
      setNextReset(`${h}h ${m}m`);
    };
    update();
    const i = setInterval(update, 60000);
    return () => clearInterval(i);
  }, []);

  const activer = async (contratId) => {
    try {
      await axios.post(`${API}/joueur/contrats/activer?contrat_id=${contratId}`);
      setContratActif(contratId);
      toast.success("Contrat activé !");
    } catch (e) { toast.error(e.response?.data?.detail || "Erreur"); }
  };

  const reclamer = async (contratId) => {
    try {
      const res = await axios.post(`${API}/joueur/contrats/reclamer?contrat_id=${contratId}`);
      toast.success(`+${fmt(res.data.recompenses.credits)} CR | +${res.data.recompenses.chips} Chips | +${res.data.recompenses.hackcoin} HC`);
      if (res.data.bonus_clear > 0) toast.success(`BONUS CLEAR: +${res.data.bonus_clear} HC !`);
      const updated = await axios.get(`${API}/joueur/contrats`);
      setContrats(updated.data.contrats);
      setContratActif(updated.data.contrat_actif);
      await refresh();
    } catch (e) { toast.error(e.response?.data?.detail || "Erreur"); }
  };

  const diffColors = { RAPIDE: "#4caf6e", STANDARD: "#3d8bff", "ÉTENDU": "#ff9500", MARATHON: "#ff2d55" };

  if (loading) return <div className="flex justify-center py-12"><div className="loading-spinner" /></div>;

  const completed = contrats.filter(c => c.reclame).length;
  const allDone = contrats.every(c => c.reclame);

  return (
    <div className="space-y-4">
      <div className="card-terminal p-4">
        <div className="flex justify-between items-center mb-4">
          <div>
            <div className="text-xs text-[var(--text-secondary)]">[ - ] TABLEAU DE CONTRATS</div>
            <div className="text-lg font-bold mt-1">CONTRATS JOURNALIERS</div>
          </div>
          <div className="text-right">
            <div className="text-xs text-[var(--text-secondary)]">
              PROCHAIN RESET : <span className="text-[var(--accent-warning)]">{nextReset}</span>
              {!allDone && <span className="ml-2">| BONUS CLEAR : <span className="text-[var(--primary)]">+6 HC</span></span>}
            </div>
            <div className="text-xs text-[var(--text-secondary)] mt-1">RESET : 00:00 UTC | {completed}/{contrats.length} complétés</div>
          </div>
        </div>

        {allDone && (
          <div className="mb-4 p-3 bg-[var(--surface-highlight)] border border-[var(--primary)] text-center">
            <div className="text-[var(--primary)] font-bold">TOUS LES CONTRATS COMPLÉTÉS ! +6 HC BONUS</div>
          </div>
        )}

        <div className="grid grid-cols-3 gap-3">
          {contrats.map(c => {
            const pct = Math.min(100, (c.progres / c.objectif) * 100);
            const isActive = contratActif === c.id;
            const canActivate = !c.reclame && !c.complete;

            return (
              <div key={c.id}
                className={`p-4 border transition-all ${isActive ? "border-[var(--primary)] bg-[var(--surface-highlight)]" : c.reclame ? "border-[var(--border)] opacity-50" : "border-[var(--border)]"}`}
                data-testid={`contrat-${c.id}`}>
                <div className="flex justify-between items-start mb-2">
                  <div className="font-bold text-sm" style={{ color: c.reclame ? "var(--text-secondary)" : diffColors[c.difficulte] }}>
                    {c.nom}
                  </div>
                  <span className="text-[10px] px-1.5 py-0.5 font-mono border"
                    style={{ color: diffColors[c.difficulte], borderColor: diffColors[c.difficulte] }}>
                    {c.difficulte}
                  </span>
                </div>
                <div className="text-xs text-[var(--text-secondary)] mb-3">{c.desc}</div>

                <div className="mb-3">
                  <div className="flex justify-between text-xs mb-1">
                    <span className="text-[var(--text-secondary)]">{fmt(c.progres)} / {fmt(c.objectif)}</span>
                    <span className={c.complete ? "text-[var(--primary)]" : "text-[var(--text-secondary)]"}>{Math.floor(pct)}%</span>
                  </div>
                  <div className="xp-bar-track h-2">
                    <div className="h-full transition-all" style={{ width: `${pct}%`, background: c.reclame ? "var(--text-secondary)" : c.complete ? "var(--primary)" : diffColors[c.difficulte] || "var(--secondary)" }} />
                  </div>
                </div>

                <div className="flex gap-3 text-xs mb-3">
                  <span className="text-[var(--accent-warning)]">{fmt(c.recompenses.credits)} CR</span>
                  <span className="text-[var(--secondary)]">{c.recompenses.chips} CHIPS</span>
                  <span className="text-[var(--primary)]">{c.recompenses.hackcoin} HC</span>
                </div>

                {c.reclame ? (
                  <button disabled className="w-full text-xs py-2 border border-[var(--border)] text-[var(--text-secondary)] opacity-50">RÉCLAMÉ</button>
                ) : c.complete ? (
                  <button onClick={() => reclamer(c.id)} className="btn-terminal w-full text-xs py-2" data-testid={`reclamer-${c.id}`}>RÉCLAMER</button>
                ) : isActive ? (
                  <button disabled className="w-full text-xs py-2 border border-[var(--primary)] text-[var(--primary)] bg-[var(--primary)]/10">ACTIF</button>
                ) : (
                  <button onClick={() => activer(c.id)} className="btn-terminal w-full text-xs py-2" data-testid={`activer-${c.id}`}>ACTIVER</button>
                )}
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};

// ==================== SUCCÈS PANEL (Tiers) ====================

const SuccesPanel = () => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [openCat, setOpenCat] = useState(null);

  useEffect(() => {
    const fetch = async () => {
      try {
        const res = await axios.get(`${API}/joueur/succes`);
        setData(res.data);
        const firstKey = Object.keys(res.data.succes)[0];
        if (firstKey) setOpenCat(firstKey);
      } catch (e) { console.error(e); }
      finally { setLoading(false); }
    };
    fetch();
  }, []);

  if (loading || !data) return <div className="flex justify-center py-12"><div className="loading-spinner" /></div>;

  const tierColors = ["#4caf6e", "#3d8bff", "#b44fff", "#ff9500", "#ff2d55", "#ff6bcb", "#ffd700"];

  return (
    <div className="space-y-4">
      {/* Header Stats */}
      <div className="card-terminal p-4">
        <div className="flex justify-between items-center">
          <div className="text-xs text-[var(--text-secondary)]">[ - ] SUCCÈS & RÉALISATIONS</div>
          <div className="flex gap-6 text-sm">
            <div>
              <span className="text-[var(--text-secondary)]">SUCCÈS: </span>
              <span className="text-[var(--primary)] font-bold">{data.total_complete}/{data.total_succes}</span>
            </div>
            <div>
              <span className="text-[var(--text-secondary)]">TIERS: </span>
              <span className="text-[var(--accent-warning)] font-bold">{data.tiers_complete}/{data.total_tiers}</span>
            </div>
            <div>
              <span className="text-[var(--text-secondary)]">MULTI CHIPS: </span>
              <span className="text-[var(--secondary)] font-bold">{data.chip_mult}x</span>
            </div>
          </div>
        </div>
      </div>

      {/* Categories */}
      <div className="grid grid-cols-6 gap-2">
        {Object.entries(data.succes).map(([catId, cat]) => {
          const catComplete = cat.succes.filter(s => s.complete).length;
          return (
            <button key={catId} onClick={() => setOpenCat(catId)}
              className={`p-3 text-center text-xs border transition-all ${openCat === catId ? "border-[var(--primary)] bg-[var(--surface-highlight)]" : "border-[var(--border)]"}`}
              data-testid={`succes-cat-${catId}`}>
              <div className="font-bold">{cat.nom.toUpperCase()}</div>
              <div className={`mt-1 ${catComplete === cat.succes.length ? "text-[var(--primary)]" : "text-[var(--text-secondary)]"}`}>
                {catComplete}/{cat.succes.length}
              </div>
            </button>
          );
        })}
      </div>

      {/* Achievement Cards Grid */}
      {openCat && data.succes[openCat] && (
        <div className="grid grid-cols-3 gap-3">
          {data.succes[openCat].succes.map(s => {
            const pct = s.tier_actuel < s.tier_max ? Math.min(100, (s.progres / s.objectif) * 100) : 100;
            return (
              <div key={s.id} className={`card-terminal p-4 ${s.complete ? "border-l-4 border-l-[var(--primary)]" : ""}`} data-testid={`succes-${s.id}`}>
                <div className="flex justify-between items-start mb-2">
                  <div>
                    <div className="font-bold text-sm">{s.nom}</div>
                    <div className="text-xs text-[var(--text-secondary)]">{s.desc}</div>
                  </div>
                  <span className="text-xs font-mono text-[var(--text-secondary)]">
                    {fmt(s.progres_total)}
                  </span>
                </div>

                <div className="mb-2">
                  <div className="flex justify-between text-xs mb-1">
                    <span className="text-[var(--text-secondary)]">
                      {s.tier_actuel < s.tier_max ? `${fmt(s.progres)} / ${fmt(s.objectif)}` : "MAX"}
                    </span>
                    <span className={s.complete ? "text-[var(--primary)]" : "text-[var(--text-secondary)]"}>
                      {Math.floor(pct)}%
                    </span>
                  </div>
                  <div className="xp-bar-track h-2">
                    <div className="h-full transition-all" style={{ width: `${pct}%`, background: s.complete ? "var(--primary)" : "var(--secondary)" }} />
                  </div>
                </div>

                {/* Tier Dots */}
                <div className="flex gap-1.5 mt-3">
                  {s.tiers.map((tier, i) => (
                    <div key={i} className="flex flex-col items-center">
                      <div className="w-3 h-3 rounded-full border"
                        style={{
                          backgroundColor: i < s.tier_actuel ? tierColors[i % tierColors.length] : "transparent",
                          borderColor: tierColors[i % tierColors.length]
                        }}
                        title={`Tier ${i + 1}: ${fmt(tier)} | +${s.recompense_chips[i]} chips`} />
                    </div>
                  ))}
                </div>

                {/* Next tier reward */}
                {s.tier_actuel < s.tier_max && (
                  <div className="text-[10px] text-[var(--text-secondary)] mt-2">
                    Prochain: +{s.recompense_chips[s.tier_actuel]} chips
                  </div>
                )}
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};

// ==================== HARDWARE SHOP ====================

const BoutiquePanel = () => {
  const { joueur, refresh } = useGame();
  const [hardware, setHardware] = useState(null);
  const [loading, setLoading] = useState(true);
  const [category, setCategory] = useState("ressources");

  const fetchHW = useCallback(async () => {
    try {
      const res = await axios.get(`${API}/joueur/hardware`);
      setHardware(res.data.hardware);
    } catch (e) { console.error(e); }
    finally { setLoading(false); }
  }, []);

  useEffect(() => { fetchHW(); }, [fetchHW]);

  const upgrade = async (moduleId, qty) => {
    try {
      const res = await axios.post(`${API}/joueur/hardware/upgrade?module_id=${moduleId}&quantite=${qty}`);
      toast.success(`${moduleId} amélioré au Niv ${res.data.nouveau_niveau} !`);
      await fetchHW();
      await refresh();
    } catch (e) { toast.error(e.response?.data?.detail || "Erreur"); }
  };

  if (loading || !hardware) return <div className="flex justify-center py-12"><div className="loading-spinner" /></div>;

  const cat = hardware[category];

  return (
    <div className="space-y-4">
      <div className="card-terminal p-4">
        <div className="text-xs text-[var(--text-secondary)] mb-4">[ - ] BOUTIQUE HARDWARE</div>
        <div className="grid grid-cols-3 gap-2 mb-4">
          {Object.entries(hardware).map(([catId, catData]) => (
            <button key={catId} onClick={() => setCategory(catId)}
              className={`p-2 text-xs font-bold text-center border transition-all ${category === catId ? "border-[var(--primary)] bg-[var(--surface-highlight)] text-[var(--primary)]" : "border-[var(--border)]"}`}
              data-testid={`hw-cat-${catId}`}>
              {catData.nom}
            </button>
          ))}
        </div>
      </div>

      <div className="grid grid-cols-3 gap-4">
        {cat && Object.entries(cat.modules).map(([modId, mod]) => (
          <div key={modId} className="card-terminal p-4" data-testid={`hw-mod-${modId}`}>
            <div className="flex justify-between items-start mb-2">
              <div className="text-[var(--primary)] font-bold text-sm uppercase">{mod.nom}</div>
              <div className="text-xs text-[var(--text-secondary)]">NIV {mod.niveau}</div>
            </div>
            <div className="text-xs text-[var(--secondary)] mb-3">{mod.effet}</div>

            <div className="bg-[var(--surface-highlight)] p-2 mb-3 text-xs space-y-1">
              <div className="text-[var(--text-secondary)] font-bold mb-1">COÛT:</div>
              {mod.cout.chips > 0 && <div className="flex justify-between"><span>Chips</span><span className={joueur?.chips >= mod.cout.chips ? "text-[var(--secondary)]" : "text-[var(--accent-danger)]"}>{fmt(mod.cout.chips)}</span></div>}
              {mod.cout.credits > 0 && <div className="flex justify-between"><span>Crédits</span><span className={joueur?.credits >= mod.cout.credits ? "text-[var(--accent-warning)]" : "text-[var(--accent-danger)]"}>{fmt(mod.cout.credits)}</span></div>}
              {mod.cout.snippets > 0 && <div className="flex justify-between"><span>Snippets</span><span>{fmt(mod.cout.snippets)}</span></div>}
              {mod.cout.cycles > 0 && <div className="flex justify-between"><span>Cycles</span><span>{fmt(mod.cout.cycles)}</span></div>}
              {mod.cout.hashes > 0 && <div className="flex justify-between"><span>Hashes</span><span>{fmt(mod.cout.hashes)}</span></div>}
              {mod.cout.packets > 0 && <div className="flex justify-between"><span>Packets</span><span>{fmt(mod.cout.packets)}</span></div>}
            </div>

            <button onClick={() => upgrade(modId, 1)} className="btn-terminal w-full text-xs py-2 mb-2" data-testid={`hw-upgrade-${modId}`}>
              &gt; UPGRADE
            </button>
            <div className="flex gap-1">
              {[5, 10, 25].map(q => (
                <button key={q} onClick={() => upgrade(modId, q)} className="flex-1 text-[10px] py-1 border border-[var(--border)] text-[var(--text-secondary)] hover:border-[var(--primary)] hover:text-[var(--primary)] transition-colors" data-testid={`hw-upgrade-${modId}-x${q}`}>
                  x{q}
                </button>
              ))}
            </div>
          </div>
        ))}
      </div>

      <div className="text-xs text-[var(--accent-danger)] cursor-pointer hover:underline" onClick={() => toast("Reset hardware disponible bientôt")}>
        RESET HARDWARE
      </div>
    </div>
  );
};

// ==================== SYNDICAT PANEL ====================

const SyndicatPanel = () => {
  const { joueur, refresh } = useGame();
  const [guilde, setGuilde] = useState(null);
  const [guildes, setGuildes] = useState([]);
  const [nom, setNom] = useState("");
  const [desc, setDesc] = useState("");
  const [loading, setLoading] = useState(true);
  const [taxCredits, setTaxCredits] = useState(5);
  const [taxXp, setTaxXp] = useState(2);
  const [taxRes, setTaxRes] = useState(1);

  useEffect(() => {
    const fetch = async () => {
      try {
        const [g, list] = await Promise.all([
          axios.get(`${API}/guilde/moi`).catch(() => ({ data: { guilde: null } })),
          axios.get(`${API}/guildes`).catch(() => ({ data: { guildes: [] } }))
        ]);
        setGuilde(g.data.guilde || null);
        setGuildes(list.data.guildes || []);
        if (g.data.guilde?.taxes) {
          setTaxCredits(g.data.guilde.taxes.credits || 5);
          setTaxXp(g.data.guilde.taxes.xp || 2);
          setTaxRes(g.data.guilde.taxes.ressources || 1);
        }
      } catch (e) { console.error(e); }
      finally { setLoading(false); }
    };
    fetch();
  }, [joueur]);

  const creer = async () => {
    try {
      await axios.post(`${API}/guilde/creer`, { nom, description: desc });
      await refresh();
      const g = await axios.get(`${API}/guilde/moi`);
      setGuilde(g.data.guilde);
      toast.success("Syndicat créé !");
    } catch (e) { toast.error(e.response?.data?.detail || "Erreur"); }
  };

  const rejoindre = async (gId) => {
    try {
      await axios.post(`${API}/guilde/rejoindre?guilde_id=${gId}`);
      await refresh();
      const g = await axios.get(`${API}/guilde/moi`);
      setGuilde(g.data.guilde);
      toast.success("Syndicat rejoint !");
    } catch (e) { toast.error(e.response?.data?.detail || "Erreur"); }
  };

  const quitter = async () => {
    try {
      await axios.post(`${API}/guilde/quitter`);
      await refresh();
      setGuilde(null);
      toast.success("Syndicat quitté");
    } catch (e) { toast.error(e.response?.data?.detail || "Erreur"); }
  };

  const acheterBoost = async (type) => {
    try {
      const res = await axios.post(`${API}/guilde/acheter-boost?boost_type=${type}`);
      toast.success(`Boost ${type.toUpperCase()} amélioré à +${res.data.nouveau_boost}%`);
      const updated = await axios.get(`${API}/guilde/moi`);
      setGuilde(updated.data.guilde);
      await refresh();
    } catch (e) { toast.error(e.response?.data?.detail || "Erreur"); }
  };

  const sauverTaxes = async () => {
    try {
      await axios.post(`${API}/guilde/configurer-taxes?credits=${taxCredits}&xp=${taxXp}&ressources=${taxRes}`);
      toast.success("Taxes mises à jour !");
      const g = await axios.get(`${API}/guilde/moi`);
      setGuilde(g.data.guilde);
    } catch (e) { toast.error(e.response?.data?.detail || "Erreur"); }
  };

  if (loading) return <div className="flex justify-center py-12"><div className="loading-spinner" /></div>;

  if (guilde) {
    const isChef = guilde.chef_id === joueur?.user_id;
    return (
      <div className="space-y-4">
        <div className="card-terminal p-4">
          <div className="flex justify-between items-center mb-4">
            <div>
              <h3 className="text-xl font-bold text-glow-secondary">[{guilde.tag}] {guilde.nom}</h3>
              <p className="text-[var(--text-secondary)] text-sm">{guilde.description}</p>
            </div>
            <button onClick={quitter} className="btn-terminal-danger text-xs">QUITTER</button>
          </div>
          <div className="grid grid-cols-5 gap-3 mb-4">
            {[["NIVEAU", guilde.niveau], ["MEMBRES", `${guilde.membres?.length}/${guilde.max_membres}`],
              ["DÉGÂTS", fmt(guilde.damage_total)], ["KILLS", fmt(guilde.kills_total)],
              ["TRÉSOR", fmt(guilde.tresorerie || 0)]].map(([l, v]) => (
              <div key={l} className="bg-[var(--surface-highlight)] p-3 text-center">
                <div className="text-xs text-[var(--text-secondary)]">{l}</div>
                <div className="font-bold text-lg text-[var(--primary)]">{v}</div>
              </div>
            ))}
          </div>

          {/* Taxes Config */}
          <div className="mb-4 p-3 bg-[var(--surface-highlight)]">
            <div className="text-xs text-[var(--text-secondary)] mb-2 font-bold">TAXES SYNDICAT</div>
            <div className="grid grid-cols-3 gap-3">
              {[["Crédits", taxCredits, setTaxCredits], ["XP", taxXp, setTaxXp], ["Ressources", taxRes, setTaxRes]].map(([label, val, setter]) => (
                <div key={label}>
                  <div className="text-xs text-[var(--text-secondary)] mb-1">{label} (%)</div>
                  <input type="range" min={0} max={20} value={val} onChange={e => setter(Number(e.target.value))}
                    className="w-full" disabled={!isChef} />
                  <div className="text-xs text-center text-[var(--accent-warning)]">{val}%</div>
                </div>
              ))}
            </div>
            {isChef && (
              <button onClick={sauverTaxes} className="btn-terminal text-xs mt-2 px-4 py-1" data-testid="save-taxes">SAUVEGARDER TAXES</button>
            )}
          </div>

          {/* Boosts */}
          <div className="mb-4">
            <div className="text-xs text-[var(--text-secondary)] mb-2 font-bold">BOOSTS (via Trésorerie)</div>
            <div className="grid grid-cols-3 gap-2">
              {[["ATK", guilde.boosts?.atk || 0, "var(--accent-danger)", "atk"],
                ["DEF", guilde.boosts?.def || 0, "var(--secondary)", "def"],
                ["HP", guilde.boosts?.hp || 0, "var(--primary)", "hp"],
                ["XP", guilde.boosts?.xp || 0, "var(--accent-warning)", "xp"],
                ["CRÉDITS", guilde.boosts?.cr || 0, "var(--accent-warning)", "cr"],
                ["RESS", guilde.boosts?.ressources || 0, "var(--primary)", "ressources"],
              ].map(([label, val, color, type]) => (
                <div key={type} className="bg-[var(--surface-highlight)] p-2 flex justify-between items-center">
                  <div>
                    <div className="text-xs text-[var(--text-secondary)]">{label}</div>
                    <div className="font-bold text-sm" style={{ color }}>+{val}%</div>
                  </div>
                  {val < 20 && (
                    <button onClick={() => acheterBoost(type)} className="btn-terminal text-[10px] px-2 py-1" data-testid={`buy-boost-${type}`}>+2%</button>
                  )}
                </div>
              ))}
            </div>
          </div>

          <div className="text-xs text-[var(--text-secondary)] mb-2 font-bold">MEMBRES</div>
          <div className="space-y-1">
            {guilde.membres?.map(m => (
              <div key={m.user_id} className="flex justify-between p-2 bg-[var(--surface-highlight)] text-xs">
                <span>{m.pseudo}</span>
                <span className={m.role === "chef" ? "text-[var(--accent-warning)]" : "text-[var(--text-secondary)]"}>{m.role.toUpperCase()}</span>
              </div>
            ))}
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      <div className="card-terminal p-4">
        <div className="text-xs text-[var(--text-secondary)] mb-3">[ - ] CRÉER UN SYNDICAT</div>
        <div className="flex gap-2 mb-2">
          <input value={nom} onChange={e => setNom(e.target.value)} className="input-terminal flex-1" placeholder="Nom du syndicat" data-testid="guild-name" />
          <input value={desc} onChange={e => setDesc(e.target.value)} className="input-terminal flex-1" placeholder="Description" data-testid="guild-desc" />
          <button onClick={creer} className="btn-terminal text-xs px-4" data-testid="guild-create">CRÉER</button>
        </div>
      </div>
      <div className="card-terminal p-4">
        <div className="text-xs text-[var(--text-secondary)] mb-3">[ - ] SYNDICATS DISPONIBLES</div>
        <div className="space-y-2">
          {guildes.map(g => (
            <div key={g.id} className="flex justify-between items-center p-3 bg-[var(--surface-highlight)]">
              <div>
                <span className="font-bold text-[var(--secondary)]">[{g.tag}] {g.nom}</span>
                <span className="text-xs text-[var(--text-secondary)] ml-2">{g.membres?.length}/{g.max_membres} membres</span>
              </div>
              <button onClick={() => rejoindre(g.id)} className="btn-terminal text-xs" data-testid={`join-guild-${g.id}`}>REJOINDRE</button>
            </div>
          ))}
          {guildes.length === 0 && <div className="text-[var(--text-secondary)] text-center py-4">Aucun syndicat disponible</div>}
        </div>
      </div>
    </div>
  );
};

// ==================== EVENTS PANEL ====================

const EventsPanel = () => {
  const { refresh } = useGame();
  const [event, setEvent] = useState(null);
  const [eventData, setEventData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetch = async () => {
      try {
        const res = await axios.get(`${API}/events/actuel`);
        setEventData(res.data);
        setEvent(res.data.event);
      } catch { }
      finally { setLoading(false); }
    };
    fetch();
    const i = setInterval(fetch, 30000);
    return () => clearInterval(i);
  }, []);

  const attaquer = async () => {
    if (!event) return;
    try {
      const res = await axios.post(`${API}/events/attaquer`, { event_id: event.event_id, damage: 50000 });
      toast.success(`${fmt(res.data.damage)} dégâts ! +${fmt(res.data.xp_gain)} XP +${fmt(res.data.cr_gain)} CR`);
      const updated = await axios.get(`${API}/events/actuel`);
      setEvent(updated.data.event);
      await refresh();
    } catch (e) { toast.error(e.response?.data?.detail || "Erreur"); }
  };

  if (loading) return <div className="flex justify-center py-12"><div className="loading-spinner" /></div>;

  if (!event) {
    const mins = eventData?.temps_avant ? Math.floor(eventData.temps_avant / 60) : 0;
    return (
      <div className="card-terminal p-8 text-center">
        <Clock size={48} className="mx-auto mb-4 text-[var(--text-secondary)]" />
        <div className="text-xl font-bold mb-2">AUCUN ÉVÉNEMENT ACTIF</div>
        <div className="text-[var(--text-secondary)]">
          {eventData?.prochain ? `Prochain: ${eventData.prochain.name} dans ~${Math.floor(mins / 60)}h ${mins % 60}m` : "Prochain événement bientôt..."}
        </div>
      </div>
    );
  }

  const pctHp = Math.max(0, (event.hp / event.hp_max) * 100);

  return (
    <div className="card-terminal p-4">
      <div className="text-xs text-[var(--text-secondary)] mb-3">[ - ] BOSS MONDIAL</div>
      <h3 className="text-xl font-bold text-[var(--accent-danger)] mb-2">{event.name}</h3>
      <p className="text-[var(--text-secondary)] text-sm mb-4">{event.desc}</p>
      <div className="mb-4">
        <div className="flex justify-between text-xs mb-1">
          <span>HP</span>
          <span>{fmt(event.hp)} / {fmt(event.hp_max)}</span>
        </div>
        <div className="xp-bar-track h-4">
          <div className="h-full bg-[var(--accent-danger)] transition-all" style={{ width: `${pctHp}%` }} />
        </div>
      </div>
      <div className="grid grid-cols-2 gap-3 mb-4">
        <div className="bg-[var(--surface-highlight)] p-3 text-center">
          <div className="text-xs text-[var(--text-secondary)]">PARTICIPANTS</div>
          <div className="font-bold text-lg text-[var(--primary)]">{event.participants}</div>
        </div>
        <div className="bg-[var(--surface-highlight)] p-3 text-center">
          <div className="text-xs text-[var(--text-secondary)]">DÉGÂTS TOTAUX</div>
          <div className="font-bold text-lg text-[var(--accent-danger)]">{fmt(event.damage_total)}</div>
        </div>
      </div>
      <button onClick={attaquer} className="btn-terminal w-full text-sm py-3" data-testid="event-attack">
        ATTAQUER LE BOSS
      </button>
    </div>
  );
};

// ==================== CLASSEMENT PANEL ====================

const ClassementPanel = () => {
  const [joueurs, setJoueurs] = useState([]);
  const [guildRank, setGuildRank] = useState([]);
  const [tab, setTab] = useState("joueurs");

  useEffect(() => {
    const fetch = async () => {
      const [j, g] = await Promise.all([
        axios.get(`${API}/classement/joueurs`),
        axios.get(`${API}/classement/guildes`)
      ]);
      setJoueurs(j.data.joueurs);
      setGuildRank(g.data.guildes);
    };
    fetch();
  }, []);

  return (
    <div className="card-terminal p-4">
      <div className="flex gap-2 mb-4">
        {["joueurs", "guildes"].map(t => (
          <button key={t} onClick={() => setTab(t)}
            className={`px-4 py-2 text-xs font-bold ${tab === t ? "btn-terminal" : "border border-[var(--border)] text-[var(--text-secondary)]"}`}>
            {t.toUpperCase()}
          </button>
        ))}
      </div>
      {tab === "joueurs" ? (
        <div className="space-y-1">
          {joueurs.map((j, i) => (
            <div key={i} className="flex justify-between p-2 bg-[var(--surface-highlight)] text-xs">
              <span><span className={`font-bold mr-2 ${i < 3 ? "text-[var(--accent-warning)]" : ""}`}>#{i + 1}</span> {j.pseudo}</span>
              <div className="flex gap-3">
                <span className="text-[var(--primary)]">Niv {j.niveau}</span>
                <span className="text-[var(--accent-warning)]">{fmt(j.kills)} kills</span>
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="space-y-1">
          {guildRank.map((g, i) => (
            <div key={i} className="flex justify-between p-2 bg-[var(--surface-highlight)] text-xs">
              <span><span className={`font-bold mr-2 ${i < 3 ? "text-[var(--accent-warning)]" : ""}`}>#{i + 1}</span> [{g.tag}] {g.nom}</span>
              <span className="text-[var(--accent-danger)]">{fmt(g.damage_total)} dmg</span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

// ==================== DASHBOARD ====================

const Dashboard = () => {
  const { joueur, refresh } = useGame();
  const { logout } = useAuth();
  const navigate = useNavigate();
  const [activeMenu, setActiveMenu] = useState("intrusion");

  const stats = joueur?.stats || {};
  const xpPct = joueur ? (joueur.xp / joueur.xp_prochain) * 100 : 0;

  const doLogout = async () => {
    await logout();
    navigate("/auth");
  };

  return (
    <div className="min-h-screen bg-[var(--background)] flex">
      {/* Sidebar */}
      <div className="w-44 bg-[var(--surface)] border-r border-[var(--border)] flex flex-col" data-testid="sidebar">
        {/* User Info */}
        <div className="p-3 border-b border-[var(--border)]">
          <div className="text-[10px] text-[var(--text-secondary)]">[ - ] INFO OPÉRATEUR</div>
          <div className="font-bold text-sm text-glow-primary mt-1">{joueur?.pseudo}</div>
          <div className="text-[10px] text-[var(--text-secondary)]">{joueur?.classe} + HACKING [x{joueur?.prestige || 1}]</div>

          <div className="mt-2">
            <div className="flex justify-between text-[10px]">
              <span className="text-[var(--text-secondary)]">XP</span>
              <span className="text-[var(--text-secondary)]">{fmt(joueur?.xp || 0)} / {fmt(joueur?.xp_prochain || 1000)}</span>
            </div>
            <div className="xp-bar-track h-2 mt-0.5">
              <div className="xp-bar-fill" style={{ width: `${xpPct}%` }} />
            </div>
          </div>
        </div>

        {/* Menu */}
        <div className="p-2 flex-1">
          <div className="text-[10px] text-[var(--text-secondary)] mb-1">[ - ] MENU</div>
          {[
            { id: "intrusion", label: "HACKING", icon: <Crosshair size={14} /> },
            { id: "inventaire", label: "INVENTAIRE", icon: <Package size={14} /> },
            { id: "farming", label: "RESSOURCES", icon: <Factory size={14} /> },
            { id: "boutique", label: "HARDWARE", icon: <Gear size={14} /> },
            { id: "contrats", label: "CONTRATS", icon: <Scroll size={14} /> },
            { id: "succes", label: "SUCCÈS", icon: <Medal size={14} /> },
            { id: "syndicat", label: "SYNDICAT", icon: <Users size={14} /> },
            { id: "events", label: "ÉVÉNEMENTS", icon: <Clock size={14} /> },
            { id: "classement", label: "CLASSEMENT", icon: <Trophy size={14} /> },
          ].map(m => (
            <button key={m.id} onClick={() => setActiveMenu(m.id)}
              className={`w-full text-left px-2 py-1.5 text-xs flex items-center gap-2 transition-colors ${activeMenu === m.id ? "bg-[var(--surface-highlight)] text-[var(--primary)] border-l-2 border-l-[var(--primary)]" : "text-[var(--text-secondary)] hover:text-white"}`}
              data-testid={`menu-${m.id}`}>
              {m.icon} {m.label}
            </button>
          ))}
        </div>

        {/* Contrat actif widget */}
        <ContratWidget />

        {/* Logout */}
        <div className="p-2 border-t border-[var(--border)]">
          <button onClick={doLogout} className="w-full text-left px-2 py-1 text-xs text-[var(--accent-danger)] flex items-center gap-2" data-testid="logout">
            <SignOut size={14} /> DÉCONNECTER
          </button>
        </div>
      </div>

      {/* Main Content */}
      <div className="flex-1 flex flex-col">
        {/* Top Stats Bar */}
        <div className="bg-[var(--surface)] border-b border-[var(--border)] p-3">
          <div className="text-[10px] text-[var(--text-secondary)] mb-2">[ - ] STATS OPÉRATEUR</div>
          <div className="grid grid-cols-4 gap-4 text-xs">
            <div>
              <div className="text-[var(--text-secondary)] font-bold mb-1">RICHESSE</div>
              <div className="space-y-0.5">
                <div className="flex justify-between"><span>CRÉDITS:</span><span className="text-[var(--accent-warning)]">{fmt(joueur?.credits || 0)}</span></div>
                <div className="flex justify-between"><span>CHIPS:</span><span className="text-[var(--secondary)]">{fmt(joueur?.chips || 0)}</span></div>
                <div className="flex justify-between"><span>HACKCOIN:</span><span className="text-[var(--primary)]">{joueur?.hackcoin || 0}</span></div>
                <div className="flex justify-between"><span>INVENTAIRE:</span><span>{joueur?.inventaire?.length || 0}/100</span></div>
              </div>
            </div>
            <div>
              <div className="text-[var(--primary)] font-bold mb-1">RESSOURCES</div>
              <div className="space-y-0.5">
                <div className="flex justify-between"><span>SNIPPETS:</span><span className="text-[var(--primary)]">{fmt(joueur?.ressources?.snippets || 0)}</span></div>
                <div className="flex justify-between"><span>CYCLES:</span><span className="text-[var(--secondary)]">{fmt(joueur?.ressources?.cycles || 0)}</span></div>
                <div className="flex justify-between"><span>HASHES:</span><span className="text-[var(--accent-warning)]">{fmt(joueur?.ressources?.hashes || 0)}</span></div>
                <div className="flex justify-between"><span>PACKETS:</span><span className="text-[var(--accent-danger)]">{fmt(joueur?.ressources?.packets || 0)}</span></div>
              </div>
            </div>
            <div>
              <div className="text-[var(--accent-danger)] font-bold mb-1">HACKING</div>
              <div className="space-y-0.5">
                <div className="flex justify-between"><span>NIVEAU:</span><span className="text-[var(--accent-warning)] font-bold">{joueur?.niveau || 1}</span></div>
                <div className="flex justify-between"><span>EQUIP iLvl:</span><span>{Math.floor(Object.values(joueur?.equipement || {}).reduce((s, i) => s + (i?.ilvl || 0), 0) / 8)}</span></div>
                <div className="flex justify-between"><span>ATK:</span><span className="text-[var(--accent-danger)]">{fmt(Math.floor(stats.atk || 0))}</span></div>
                <div className="flex justify-between"><span>DEF:</span><span className="text-[var(--secondary)]">{fmt(Math.floor(stats.def || 0))}</span></div>
              </div>
            </div>
            <div>
              <div className="text-[var(--secondary)] font-bold mb-1">ACTIVITÉS</div>
              <div className="space-y-0.5">
                {Object.entries(joueur?.activites || {}).map(([k, v]) => (
                  <div key={k} className="flex justify-between">
                    <span>{k.toUpperCase()}:</span>
                    <span className={v.active ? "text-[var(--primary)]" : "text-[var(--text-secondary)]"}>{v.niveau}{v.active ? " *" : ""}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>

        {/* Panel Content */}
        <div className="flex-1 p-4 overflow-y-auto">
          {activeMenu === "intrusion" && <IntrusionPanel />}
          {activeMenu === "inventaire" && <InventairePanel />}
          {activeMenu === "farming" && <FarmingPanel />}
          {activeMenu === "boutique" && <BoutiquePanel />}
          {activeMenu === "contrats" && <ContratsPanel />}
          {activeMenu === "succes" && <SuccesPanel />}
          {activeMenu === "syndicat" && <SyndicatPanel />}
          {activeMenu === "events" && <EventsPanel />}
          {activeMenu === "classement" && <ClassementPanel />}
        </div>
      </div>
    </div>
  );
};

// ==================== CONTRAT WIDGET (Sidebar) ====================

const ContratWidget = () => {
  const { joueur } = useGame();
  const [contratData, setContratData] = useState(null);

  useEffect(() => {
    const fetch = async () => {
      try {
        const res = await axios.get(`${API}/joueur/contrats`);
        const actif = res.data.contrats.find(c => c.id === res.data.contrat_actif);
        setContratData(actif || null);
      } catch { }
    };
    fetch();
    const i = setInterval(fetch, 15000);
    return () => clearInterval(i);
  }, [joueur]);

  if (!contratData) return (
    <div className="p-2 border-t border-[var(--border)]">
      <div className="text-[10px] text-[var(--text-secondary)]">CONTRATS</div>
      <div className="text-[10px] text-[var(--text-secondary)] mt-1">Aucun contrat actif</div>
    </div>
  );

  const pct = Math.min(100, (contratData.progres / contratData.objectif) * 100);

  return (
    <div className="p-2 border-t border-[var(--border)]" data-testid="contrat-widget">
      <div className="text-[10px] text-[var(--text-secondary)] font-bold">CONTRATS</div>
      <div className="text-[10px] text-[var(--text-secondary)] mt-1 truncate">{contratData.desc}</div>
      <div className="xp-bar-track h-2 mt-1">
        <div className="h-full bg-[var(--primary)]" style={{ width: `${pct}%` }} />
      </div>
      <div className="text-[10px] text-[var(--text-secondary)] mt-0.5">{contratData.progres} / {contratData.objectif}</div>
    </div>
  );
};

// ==================== ROUTING ====================

const ProtectedRoute = ({ children }) => {
  const { user, loading } = useAuth();
  const { joueur, loading: gameLoading, refresh } = useGame();
  const [retried, setRetried] = useState(false);

  useEffect(() => {
    if (user && !joueur && !gameLoading && !retried) {
      setRetried(true);
      refresh();
    }
  }, [user, joueur, gameLoading, retried, refresh]);

  if (loading || gameLoading) {
    return <div className="min-h-screen bg-[var(--background)] flex items-center justify-center"><div className="loading-spinner" /></div>;
  }
  if (!user) return <Navigate to="/auth" replace />;
  if (!joueur && retried) return <ChoixClasse />;
  if (!joueur) return <div className="min-h-screen bg-[var(--background)] flex items-center justify-center"><div className="loading-spinner" /></div>;
  return children;
};

function App() {
  return (
    <BrowserRouter>
      <Toaster position="top-right" theme="dark" />
      <AuthProvider>
        <GameProvider>
          <Routes>
            <Route path="/auth" element={<AuthPage />} />
            <Route path="/game" element={<ProtectedRoute><Dashboard /></ProtectedRoute>} />
            <Route path="*" element={<Navigate to="/game" replace />} />
          </Routes>
        </GameProvider>
      </AuthProvider>
    </BrowserRouter>
  );
}

export default App;
