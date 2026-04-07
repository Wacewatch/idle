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

        {creating && (
          <div className="text-center mt-8"><div className="loading-spinner mx-auto" /></div>
        )}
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

// ==================== ITEM CARD (Style Idle Hacking) ====================

const ItemCard = ({ item, onEquip, onDecompile, equipped = false, selected = false, onClick }) => {
  if (!item) return null;

  return (
    <div onClick={onClick} 
      className={`item-card cursor-pointer p-2 border-l-4 transition-all hover:bg-[var(--surface-highlight)] 
        ${selected ? "bg-[var(--surface-highlight)] ring-1 ring-[var(--secondary)]" : ""}`}
      style={{ borderLeftColor: couleurRarete(item.rarete) }}
      data-testid={`item-${item.id}`}>
      <div className="flex items-center justify-between">
        <div className="flex-1 min-w-0">
          <div className="font-bold text-sm truncate" style={{ color: couleurRarete(item.rarete) }}>
            {item.nom}
          </div>
          <div className="flex items-center gap-2 text-xs text-[var(--text-secondary)]">
            <span>{item.slot_icon} {item.slot_nom}</span>
            <span>•</span>
            <span>iLvl {item.ilvl}</span>
          </div>
        </div>
        <div className="text-right text-xs">
          <div className="font-mono" style={{ color: couleurRarete(item.rarete) }}>{nomRarete(item.rarete)}</div>
          <div className="text-[var(--text-secondary)]">S: {item.stabilite}/30</div>
        </div>
      </div>
    </div>
  );
};

// ==================== ITEM TOOLTIP (Style Idle Hacking) ====================

const ItemTooltip = ({ item, onEquip, onDecompile, onAmeliorer, canEquip = true, joueur }) => {
  if (!item) return null;

  const amelio = item.ameliorations || 0;
  const amelioMax = item.amelio_max || 5;
  const canAmeliorer = amelio < amelioMax;
  
  const rareteMult = { REBUT: 0.5, COMMUN: 1, PEU_COMMUN: 2, RARE: 4, EPIQUE: 8, LEGENDAIRE: 20, MYTHIQUE: 50 };
  const mult = rareteMult[item.rarete] || 1;
  const coutCredits = Math.floor(10000 * mult * (1 + amelio * 0.5));
  const coutSnippets = Math.floor(50 * mult * (1 + amelio * 0.3));
  const coutCycles = Math.floor(30 * mult * (1 + amelio * 0.3));
  const chanceBase = { 0: 90, 1: 80, 2: 65, 3: 50, 4: 35, 5: 25, 6: 15 };
  let chance = chanceBase[amelio] || 10;
  if (item.rarete === "LEGENDAIRE" || item.rarete === "MYTHIQUE") chance += 10;

  return (
    <div className="item-tooltip-panel bg-[var(--surface)] border border-[var(--border)] p-4 w-80" style={{ borderTopColor: couleurRarete(item.rarete), borderTopWidth: 3 }}>
      <div className="flex items-start justify-between mb-3">
        <div>
          <div className="font-bold text-lg" style={{ color: couleurRarete(item.rarete) }}>{item.nom}</div>
        </div>
        <span className="px-2 py-0.5 text-xs font-bold rounded" style={{ backgroundColor: couleurRarete(item.rarete), color: "#000" }}>
          {nomRarete(item.rarete).toUpperCase()}
        </span>
      </div>

      <div className="text-xs text-[var(--text-secondary)] space-y-1 mb-3">
        <div>{item.slot_icon} {item.slot_nom}</div>
        <div>Niveau Item: {item.ilvl} (Ratio: {item.ratio})</div>
        <div>Niveau Requis: {item.niveau_requis}</div>
        <div>Stabilité: {item.stabilite} / 30</div>
        <div>Améliorations: {amelio} / {amelioMax}</div>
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

      {/* Amélioration section */}
      {canAmeliorer && onAmeliorer && (
        <div className="border-t border-[var(--border)] pt-3 mb-3">
          <div className="text-xs text-[var(--accent-warning)] font-bold mb-2 flex items-center gap-1">
            <Wrench size={12} /> AMÉLIORATION +{amelio + 1}
          </div>
          <div className="text-xs space-y-1 mb-2">
            <div className="flex justify-between">
              <span className="text-[var(--text-secondary)]">Chance:</span>
              <span className={chance >= 60 ? "text-[var(--primary)]" : chance >= 30 ? "text-[var(--accent-warning)]" : "text-[var(--accent-danger)]"}>{chance}%</span>
            </div>
            <div className="flex justify-between">
              <span className="text-[var(--text-secondary)]">Crédits:</span>
              <span className={joueur?.credits >= coutCredits ? "text-[var(--accent-warning)]" : "text-[var(--accent-danger)]"}>{fmt(coutCredits)}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-[var(--text-secondary)]">Snippets:</span>
              <span className={(joueur?.ressources?.snippets || 0) >= coutSnippets ? "text-[var(--primary)]" : "text-[var(--accent-danger)]"}>{fmt(coutSnippets)}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-[var(--text-secondary)]">Cycles:</span>
              <span className={(joueur?.ressources?.cycles || 0) >= coutCycles ? "text-[var(--secondary)]" : "text-[var(--accent-danger)]"}>{fmt(coutCycles)}</span>
            </div>
          </div>
          <button onClick={() => onAmeliorer?.(item)} className="btn-terminal w-full text-xs py-2 border-[var(--accent-warning)] text-[var(--accent-warning)] hover:bg-[var(--accent-warning)]" data-testid={`ameliorer-btn-${item.id}`}>
            <Wrench size={12} className="inline mr-1" /> AMÉLIORER ({chance}%)
          </button>
        </div>
      )}
      {!canAmeliorer && amelio > 0 && (
        <div className="border-t border-[var(--border)] pt-3 mb-3 text-xs text-[var(--accent-warning)]">
          AMÉLIORATIONS MAX ({amelio}/{amelioMax})
        </div>
      )}

      <div className="space-y-2">
        {canEquip && (
          <button onClick={() => onEquip?.(item)} className="btn-terminal w-full text-xs py-2" data-testid={`equip-btn-${item.id}`}>
            ÉQUIPER
          </button>
        )}
        <button onClick={() => onDecompile?.(item)} className="btn-terminal-danger w-full text-xs py-2" data-testid={`decompile-btn-${item.id}`}>
          DÉCOMPILER
        </button>
      </div>
    </div>
  );
};

// ==================== MAIN DASHBOARD ====================

const Dashboard = () => {
  const { user, logout } = useAuth();
  const { joueur, zones, slots, refresh } = useGame();
  const [activeMenu, setActiveMenu] = useState("intrusion");
  const [combatActif, setCombatActif] = useState(false);
  const [combatLog, setCombatLog] = useState([]);
  const [ennemi, setEnnemi] = useState(null);
  const [localKills, setLocalKills] = useState(0);
  const [localDmg, setLocalDmg] = useState(0);
  const [localStreak, setLocalStreak] = useState(0);
  const [selectedItem, setSelectedItem] = useState(null);
  const syncRef = useRef(null);
  const navigate = useNavigate();

  // Combat loop
  useEffect(() => {
    if (!combatActif || !joueur) return;

    const stats = joueur.stats || {};
    const zone = zones[joueur.zone_actuelle] || zones[0];
    const spd = Math.max(0.3, stats.spd || 1);

    const tick = () => {
      setEnnemi(prev => {
        let e = prev;
        if (!e || e.hp <= 0) {
          const scale = 1 + (joueur.niveau - 1) * 0.12 + joueur.zone_actuelle * 0.4;
          const hp = Math.max(50, Math.floor(zone.hp_base * scale));
          const isBoss = (localKills + joueur.kills) % 25 === 24;
          e = { nom: isBoss ? `⚠ BOSS — Agent ${zone.name}` : `Drone ${zone.name}`, hp: isBoss ? hp * 15 : hp, hp_max: isBoss ? hp * 15 : hp, boss: isBoss };
        }

        const atk = stats.atk || 10;
        const crit = Math.min(80, stats.crit || 5);
        const critDmg = stats.crit_dmg || 150;
        const isCrit = Math.random() * 100 < crit;
        let dmg = Math.floor(atk * (0.9 + Math.random() * 0.2) * (isCrit ? critDmg / 100 : 1));

        e.hp -= dmg;
        setLocalDmg(d => d + dmg);

        setCombatLog(prev => [{
          id: Date.now() + Math.random(),
          text: isCrit ? `CRITIQUE! ${fmt(dmg)} dégâts` : `${fmt(dmg)} dégâts`,
          type: isCrit ? "crit" : "dmg"
        }, ...prev].slice(0, 25));

        if (e.hp <= 0) {
          setLocalKills(k => k + 1);
          setLocalStreak(s => s + 1);
          const xp = Math.floor(zone.xp * (1 + (stats.bonus_xp || 0) / 100) * (e.boss ? 15 : 1));
          const cr = Math.floor(zone.cr * (1 + (stats.bonus_cr || 0) / 100) * (e.boss ? 15 : 1));
          setCombatLog(prev => [
            { id: Date.now() + 1, text: `> INTRUSION RÉUSSIE`, type: "success" },
            { id: Date.now() + 2, text: `${e.nom}`, type: "enemy" },
            { id: Date.now() + 3, text: `+${fmt(xp)} XP | +${fmt(cr)} CR`, type: "reward" },
            ...prev
          ].slice(0, 25));
          return null;
        }
        return { ...e };
      });
    };

    const interval = setInterval(tick, 1000 / spd);
    return () => clearInterval(interval);
  }, [combatActif, joueur, zones, localKills]);

  // Sync
  useEffect(() => {
    if (!combatActif) return;
    syncRef.current = setInterval(async () => {
      if (localKills > 0 || localDmg > 0) {
        try {
          const res = await axios.post(`${API}/joueur/sync-combat`, { kills: localKills, damage: localDmg, streak: localStreak });
          if (res.data.niveau_up) toast.success(`Niveau ${res.data.niveau_up} atteint !`);
          if (res.data.drops?.length > 0) {
            res.data.drops.forEach(d => {
              toast.success(`Loot: ${d.nom}`);
              setCombatLog(prev => [{ id: Date.now(), text: `LOOT: ${d.nom}`, type: "loot" }, ...prev].slice(0, 25));
            });
          }
          setLocalKills(0);
          setLocalDmg(0);
          await refresh();
        } catch (e) { console.error(e); }
      }
    }, 5000);
    return () => clearInterval(syncRef.current);
  }, [combatActif, localKills, localDmg, localStreak, refresh]);

  const stopCombat = async () => {
    setCombatActif(false);
    if (localKills > 0 || localDmg > 0) {
      try {
        await axios.post(`${API}/joueur/sync-combat`, { kills: localKills, damage: localDmg, streak: localStreak });
        setLocalKills(0);
        setLocalDmg(0);
        await refresh();
      } catch (e) { console.error(e); }
    }
  };

  const changerZone = async (id) => {
    await stopCombat();
    try {
      await axios.post(`${API}/joueur/changer-zone?zone_id=${id}`);
      setEnnemi(null);
      setLocalStreak(0);
      setCombatLog([]);
      await refresh();
    } catch (e) { toast.error(e.response?.data?.detail || "Erreur"); }
  };

  const equiper = async (item) => {
    try {
      await axios.post(`${API}/joueur/equiper`, { item_id: item.id });
      await refresh();
      setSelectedItem(null);
      toast.success(`${item.nom} équipé`);
    } catch (e) { toast.error(e.response?.data?.detail || "Erreur"); }
  };

  const desequiper = async (slot) => {
    try {
      await axios.post(`${API}/joueur/desequiper?slot=${slot}`);
      await refresh();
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

  const decompilerMasse = async (rarete) => {
    try {
      const res = await axios.post(`${API}/joueur/decompiler-masse?rarete=${rarete}`);
      await refresh();
      toast.success(`${res.data.decompiles} items: +${fmt(res.data.credits)} CR`);
    } catch (e) { toast.error(e.response?.data?.detail || "Erreur"); }
  };

  const handleLogout = async () => {
    await stopCombat();
    await logout();
    navigate("/auth");
  };

  if (!joueur) return null;

  const stats = joueur.stats || {};
  const zone = zones[joueur.zone_actuelle] || zones[0];
  const invParSlot = {};
  joueur.inventaire?.forEach(i => {
    if (!invParSlot[i.slot]) invParSlot[i.slot] = [];
    invParSlot[i.slot].push(i);
  });

  return (
    <div className="min-h-screen bg-[var(--background)] flex">
      {/* SIDEBAR */}
      <aside className="w-48 bg-[var(--surface)] border-r border-[var(--border)] flex flex-col">
        {/* User Info */}
        <div className="p-4 border-b border-[var(--border)]">
          <div className="text-xs text-[var(--text-secondary)] mb-1">[ - ] INFO OPÉRATEUR</div>
          <div className="font-bold text-sm">{joueur.pseudo}</div>
          <div className="mt-2 space-y-1 text-xs">
            <div className="flex justify-between">
              <span className="text-[var(--text-secondary)]">CLASSE:</span>
              <span className="text-[var(--secondary)]">{joueur.classe}</span>
            </div>
            <div className="xp-bar-track h-2 mt-1">
              <div className="xp-bar-fill" style={{ width: `${(joueur.xp / joueur.xp_prochain) * 100}%` }} />
            </div>
            <div className="text-[var(--text-secondary)]">XP: {fmt(joueur.xp)} / {fmt(joueur.xp_prochain)}</div>
          </div>
        </div>

        {/* Menu */}
        <div className="p-3">
          <div className="text-xs text-[var(--text-secondary)] mb-2">[ - ] MENU</div>
          {[
            { id: "intrusion", label: "INTRUSION", icon: <Crosshair size={14} /> },
            { id: "inventaire", label: "INVENTAIRE", icon: <Package size={14} /> },
            { id: "farming", label: "FARMING", icon: <Factory size={14} /> },
            { id: "contrats", label: "CONTRATS", icon: <Scroll size={14} /> },
            { id: "succes", label: "SUCCÈS", icon: <Medal size={14} /> },
            { id: "syndicat", label: "SYNDICAT", icon: <Users size={14} /> },
            { id: "events", label: "ÉVÉNEMENTS", icon: <Clock size={14} /> },
            { id: "classement", label: "CLASSEMENT", icon: <Trophy size={14} /> },
          ].map(m => (
            <button key={m.id} onClick={() => setActiveMenu(m.id)}
              className={`w-full text-left px-3 py-2 text-xs font-mono flex items-center gap-2 transition-colors
                ${activeMenu === m.id ? "bg-[var(--primary)] text-black" : "text-[var(--text-secondary)] hover:text-white hover:bg-[var(--surface-highlight)]"}`}
              data-testid={`menu-${m.id}`}>
              {m.icon} {m.label}
            </button>
          ))}
        </div>

        {/* Richesse */}
        <div className="mt-auto p-4 border-t border-[var(--border)]">
          <div className="text-xs text-[var(--text-secondary)] mb-2">RICHESSE</div>
          <div className="space-y-1 text-xs">
            <div className="flex justify-between"><span className="text-[var(--text-secondary)]">CRÉDITS:</span><span className="text-[var(--accent-warning)]">{fmt(joueur.credits)}</span></div>
            <div className="flex justify-between"><span className="text-[var(--text-secondary)]">CHIPS:</span><span className="text-[var(--secondary)]">{fmt(joueur.chips)}</span></div>
            <div className="flex justify-between"><span className="text-[var(--text-secondary)]">HACKCOIN:</span><span className="text-[var(--primary)]">{joueur.hackcoin}</span></div>
          </div>
        </div>

        <button onClick={handleLogout} className="p-3 text-[var(--text-secondary)] hover:text-[var(--accent-danger)] text-xs flex items-center gap-2 border-t border-[var(--border)]">
          <SignOut size={14} /> DÉCONNEXION
        </button>
      </aside>

      {/* MAIN CONTENT */}
      <main className="flex-1 flex flex-col overflow-hidden">
        {/* Stats Header */}
        <header className="bg-[var(--surface)] border-b border-[var(--border)] p-3">
          <div className="text-xs text-[var(--text-secondary)] mb-2">[ - ] STATS OPÉRATEUR</div>
          <div className="grid grid-cols-4 gap-6">
            <div>
              <div className="text-xs text-[var(--text-secondary)] mb-1">RICHESSE</div>
              <div className="grid grid-cols-2 gap-x-4 text-xs">
                <div className="flex justify-between"><span>CRÉDITS:</span><span className="text-[var(--accent-warning)]">{fmt(joueur.credits)}</span></div>
                <div className="flex justify-between"><span>CHIPS:</span><span className="text-[var(--secondary)]">{fmt(joueur.chips)}</span></div>
              </div>
            </div>
            <div>
              <div className="text-xs text-[var(--text-secondary)] mb-1">RESSOURCES</div>
              <div className="grid grid-cols-2 gap-x-4 text-xs">
                <div className="flex justify-between"><span>SNIPPETS:</span><span className="text-[var(--primary)]">{fmt(joueur.ressources?.snippets || 0)}</span></div>
                <div className="flex justify-between"><span>CYCLES:</span><span className="text-[var(--secondary)]">{fmt(joueur.ressources?.cycles || 0)}</span></div>
              </div>
            </div>
            <div>
              <div className="text-xs text-[var(--text-secondary)] mb-1">HACKING</div>
              <div className="grid grid-cols-2 gap-x-4 text-xs">
                <div className="flex justify-between"><span>NIVEAU:</span><span className="text-[var(--accent-warning)]">{joueur.niveau}</span></div>
                <div className="flex justify-between"><span>EQUIP LVL:</span><span className="text-[var(--secondary)]">{Math.floor((joueur.inventaire?.reduce((a, i) => a + i.ilvl, 0) || 0) / Math.max(1, joueur.inventaire?.length || 1))}</span></div>
              </div>
            </div>
            <div>
              <div className="text-xs text-[var(--text-secondary)] mb-1">ACTIVITÉS</div>
              <div className="grid grid-cols-2 gap-x-4 text-xs">
                <div className="flex justify-between"><span>KILLS:</span><span className="text-[var(--accent-danger)]">{fmt(joueur.kills + localKills)}</span></div>
                <div className="flex justify-between"><span>STREAK:</span><span className="text-[var(--primary)]">{localStreak}</span></div>
              </div>
            </div>
          </div>
        </header>

        {/* Content Area */}
        <div className="flex-1 overflow-auto p-4">
          {activeMenu === "intrusion" && (
            <div className="grid grid-cols-3 gap-4 h-full">
              {/* Zone Selection */}
              <div className="card-terminal p-4">
                <div className="text-xs text-[var(--text-secondary)] mb-3">INTRUSION RÉSEAU</div>
                <div className="space-y-2">
                  {zones.map(z => (
                    <div key={z.id} onClick={() => changerZone(z.id)}
                      className={`zone-card p-3 cursor-pointer border-l-2 ${joueur.zone_actuelle === z.id ? "border-l-[var(--primary)] bg-[var(--surface-highlight)]" : "border-l-transparent"}`}
                      data-testid={`zone-${z.id}`}>
                      <div className="flex justify-between items-start">
                        <div>
                          <div className="font-bold text-sm">{z.name}</div>
                          <div className="text-xs text-[var(--text-secondary)]">{z.desc}</div>
                        </div>
                        <span className="text-xs text-[var(--text-secondary)]">Nv{z.tier * 100}+</span>
                      </div>
                      <div className="mt-2 text-xs">
                        <span className="text-[var(--accent-warning)]">RARETÉ: {z.bonus_rarete}x</span>
                        <span className="ml-3 text-[var(--primary)]">CRÉDITS: {z.bonus_cr}x</span>
                      </div>
                      {joueur.zone_actuelle === z.id && <div className="text-xs text-[var(--primary)] mt-1">> ACTIF</div>}
                    </div>
                  ))}
                </div>
              </div>

              {/* Combat Status */}
              <div className="card-terminal p-4 flex flex-col">
                <div className="flex justify-between items-center mb-3">
                  <div className="text-xs text-[var(--text-secondary)]">STATUT COMBAT</div>
                  <button onClick={() => combatActif ? stopCombat() : setCombatActif(true)}
                    className={`btn-terminal text-xs ${combatActif ? "btn-terminal-danger" : ""}`}
                    data-testid="combat-toggle">
                    {combatActif ? <><Stop size={12} /> STOP</> : <><Play size={12} /> START</>}
                  </button>
                </div>

                {/* Enemy */}
                <div className="flex-1 bg-[var(--surface-highlight)] p-4 mb-3 flex items-center justify-center">
                  {ennemi ? (
                    <div className="text-center w-full">
                      <div className="text-lg font-bold mb-2 text-glow-danger">{ennemi.nom}</div>
                      <div className="boss-health-track h-4 mb-1">
                        <div className="boss-health-fill" style={{ width: `${Math.max(0, (ennemi.hp / ennemi.hp_max) * 100)}%` }} />
                      </div>
                      <div className="text-xs text-[var(--accent-danger)]">{fmt(Math.max(0, ennemi.hp))} / {fmt(ennemi.hp_max)}</div>
                    </div>
                  ) : (
                    <div className="text-[var(--text-secondary)] text-sm">{combatActif ? "Recherche cible..." : "Combat inactif"}</div>
                  )}
                </div>

                {/* Combat Log */}
                <div className="text-xs text-[var(--text-secondary)] mb-1">JOURNAL COMBAT</div>
                <div className="combat-log bg-[var(--surface-highlight)] p-2 flex-1 overflow-y-auto min-h-[150px]">
                  {combatLog.map(l => (
                    <div key={l.id} className={`text-xs mb-0.5 ${l.type === "crit" ? "text-[var(--accent-warning)]" : l.type === "success" ? "text-[var(--primary)]" : l.type === "loot" ? "text-[var(--accent-warning)]" : l.type === "reward" ? "text-[var(--secondary)]" : "text-[var(--text-secondary)]"}`}>
                      {l.text}
                    </div>
                  ))}
                </div>
              </div>

              {/* Combat Stats */}
              <div className="card-terminal p-4">
                <div className="text-xs text-[var(--text-secondary)] mb-3">STATS COMBAT</div>
                <div className="space-y-1 text-xs">
                  {[
                    ["Attaque", stats.atk, "var(--accent-danger)"],
                    ["Défense", stats.def, "var(--secondary)"],
                    ["PV Max", stats.hp, "var(--primary)"],
                    ["Vitesse ATK", stats.spd, "var(--accent-warning)"],
                    ["Chance Crit", stats.crit, "var(--accent-danger)"],
                    ["Dégâts Crit", stats.crit_dmg, "var(--accent-warning)"],
                    ["Pénétration", stats.pen, "var(--secondary)"],
                    ["Évasion", stats.evasion, "var(--primary)"],
                    ["Vol de Vie", stats.vol_vie, "var(--accent-danger)"],
                    ["Régénération", stats.regen, "var(--primary)"],
                    ["Barrière", stats.barriere, "var(--secondary)"],
                    ["Épines", stats.epines, "var(--accent-warning)"],
                  ].map(([label, val, color]) => (
                    <div key={label} className="flex justify-between">
                      <span className="text-[var(--text-secondary)]">{label}</span>
                      <span style={{ color }}>{typeof val === "number" ? (val < 10 ? val.toFixed(2) : Math.round(val)) : 0}{label.includes("%") ? "%" : ""}</span>
                    </div>
                  ))}
                </div>

                <div className="mt-4 pt-4 border-t border-[var(--border)]">
                  <div className="text-xs text-[var(--text-secondary)] mb-2">BONUS RESSOURCES</div>
                  <div className="space-y-1 text-xs">
                    <div className="flex justify-between"><span>Bonus XP:</span><span className="text-[var(--primary)]">+{stats.bonus_xp || 0}%</span></div>
                    <div className="flex justify-between"><span>Bonus Crédits:</span><span className="text-[var(--accent-warning)]">+{stats.bonus_cr || 0}%</span></div>
                    <div className="flex justify-between"><span>Taux Drop:</span><span className="text-[var(--secondary)]">+{stats.taux_drop || 0}%</span></div>
                  </div>
                </div>
              </div>
            </div>
          )}

          {activeMenu === "inventaire" && (
            <div className="grid grid-cols-3 gap-4 h-full">
              {/* Equipped */}
              <div className="card-terminal p-4">
                <div className="text-xs text-[var(--text-secondary)] mb-3">LOGICIELS ÉQUIPÉS</div>
                <div className="grid grid-cols-2 gap-2">
                  {Object.entries(slots).map(([key, slot]) => {
                    const item = joueur.equipement?.[key];
                    return (
                      <div key={key} onClick={() => item && setSelectedItem(item)}
                        className={`p-3 border cursor-pointer transition-all hover:border-[var(--secondary)] 
                          ${item ? "" : "opacity-50"}`}
                        style={{ borderColor: item ? couleurRarete(item.rarete) : "var(--border)" }}>
                        <div className="text-xs text-[var(--text-secondary)] uppercase mb-1">{slot.name}</div>
                        {item ? (
                          <>
                            <div className="text-sm font-bold truncate" style={{ color: couleurRarete(item.rarete) }}>{item.nom.split(" ")[0]}</div>
                            <div className="text-xs text-[var(--text-secondary)]">iLvl {item.ilvl}</div>
                            <button onClick={(e) => { e.stopPropagation(); desequiper(key); }} className="text-xs text-[var(--accent-danger)] mt-1">
                              <Lock size={10} /> Retirer
                            </button>
                          </>
                        ) : (
                          <div className="text-xs text-[var(--text-secondary)]">— Vide —</div>
                        )}
                      </div>
                    );
                  })}
                </div>
              </div>

              {/* Inventory */}
              <div className="card-terminal p-4">
                <div className="flex justify-between items-center mb-3">
                  <div className="text-xs text-[var(--text-secondary)]">INVENTAIRE ({joueur.inventaire?.length || 0}/100)</div>
                  <div className="flex gap-1">
                    <button onClick={() => decompilerMasse("REBUT")} className="btn-terminal text-[10px] px-2 py-1">AUTO-DÉCOMP REBUT</button>
                    <button onClick={() => decompilerMasse("COMMUN")} className="btn-terminal text-[10px] px-2 py-1">COMMUN</button>
                  </div>
                </div>

                <div className="space-y-2 max-h-[500px] overflow-y-auto">
                  {Object.entries(invParSlot).map(([slotKey, items]) => (
                    <div key={slotKey}>
                      <div className="text-xs text-[var(--text-secondary)] py-1 flex items-center gap-1 cursor-pointer">
                        <CaretDown size={10} /> {slots[slotKey]?.name || slotKey} ({items.length})
                      </div>
                      <div className="space-y-1">
                        {items.map(item => (
                          <ItemCard key={item.id} item={item} selected={selectedItem?.id === item.id}
                            onClick={() => setSelectedItem(item)} />
                        ))}
                      </div>
                    </div>
                  ))}
                  {joueur.inventaire?.length === 0 && (
                    <div className="text-center py-8 text-[var(--text-secondary)]">Inventaire vide</div>
                  )}
                </div>
              </div>

              {/* Item Detail */}
              <div>
                {selectedItem ? (
                  <ItemTooltip item={selectedItem} onEquip={equiper} onDecompile={decompiler} onAmeliorer={ameliorer} joueur={joueur}
                    canEquip={selectedItem.niveau_requis <= joueur.niveau && joueur.inventaire?.some(i => i.id === selectedItem.id)} />
                ) : (
                  <div className="card-terminal p-4 text-center text-[var(--text-secondary)]">
                    <Package size={48} className="mx-auto mb-4 opacity-50" />
                    <p>Sélectionnez un item pour voir les détails</p>
                  </div>
                )}
              </div>
            </div>
          )}

          {activeMenu === "syndicat" && <SyndicatPanel />}
          {activeMenu === "events" && <EventsPanel />}
          {activeMenu === "classement" && <ClassementPanel />}
          {activeMenu === "farming" && <FarmingPanel />}
          {activeMenu === "contrats" && <ContratsPanel />}
          {activeMenu === "succes" && <SuccesPanel />}
        </div>
      </main>
    </div>
  );
};

// ==================== SYNDICAT PANEL ====================

const SyndicatPanel = () => {
  const { joueur, refresh } = useGame();
  const [guilde, setGuilde] = useState(null);
  const [guildes, setGuildes] = useState([]);
  const [creating, setCreating] = useState(false);
  const [nom, setNom] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetch = async () => {
      setLoading(true);
      try {
        if (joueur?.guilde_id) {
          const res = await axios.get(`${API}/guilde/moi`);
          setGuilde(res.data.guilde);
        } else {
          const res = await axios.get(`${API}/guildes`);
          setGuildes(res.data.guildes);
        }
      } catch (e) { console.error(e); }
      finally { setLoading(false); }
    };
    fetch();
  }, [joueur?.guilde_id]);

  const creer = async () => {
    try {
      await axios.post(`${API}/guilde/creer`, { nom });
      await refresh();
      setCreating(false);
      toast.success("Syndicat créé !");
    } catch (e) { toast.error(e.response?.data?.detail || "Erreur"); }
  };

  const rejoindre = async (id) => {
    try {
      await axios.post(`${API}/guilde/rejoindre?guilde_id=${id}`);
      await refresh();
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

  if (loading) return <div className="flex justify-center py-12"><div className="loading-spinner" /></div>;

  if (guilde) {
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

          {/* Taxes */}
          <div className="mb-4 p-3 bg-[var(--surface-highlight)]">
            <div className="text-xs text-[var(--text-secondary)] mb-2">TAXES SYNDICAT</div>
            <div className="grid grid-cols-3 gap-2 text-xs">
              <div className="flex justify-between"><span>Crédits:</span><span className="text-[var(--accent-warning)]">{guilde.taxes?.credits || 0}%</span></div>
              <div className="flex justify-between"><span>XP:</span><span className="text-[var(--secondary)]">{guilde.taxes?.xp || 0}%</span></div>
              <div className="flex justify-between"><span>Ressources:</span><span className="text-[var(--primary)]">{guilde.taxes?.ressources || 0}%</span></div>
            </div>
          </div>

          {/* Boosts */}
          <div className="mb-4">
            <div className="text-xs text-[var(--text-secondary)] mb-2">BOOSTS ACTIFS (achetés via trésorerie)</div>
            <div className="grid grid-cols-3 gap-2">
              {[
                ["ATK", guilde.boosts?.atk || 0, "var(--accent-danger)", "atk"],
                ["DEF", guilde.boosts?.def || 0, "var(--secondary)", "def"],
                ["HP", guilde.boosts?.hp || 0, "var(--primary)", "hp"],
                ["XP", guilde.boosts?.xp || 0, "var(--accent-warning)", "xp"],
                ["CRÉDITS", guilde.boosts?.cr || 0, "var(--accent-warning)", "cr"],
                ["RESSOURCES", guilde.boosts?.ressources || 0, "var(--primary)", "ressources"],
              ].map(([label, val, color, type]) => (
                <div key={type} className="bg-[var(--surface-highlight)] p-2 flex justify-between items-center">
                  <div>
                    <div className="text-xs text-[var(--text-secondary)]">{label}</div>
                    <div className="font-bold text-sm" style={{ color }}>+{val}%</div>
                  </div>
                  {val < 20 && (
                    <button onClick={() => acheterBoost(type)} className="btn-terminal text-[10px] px-2 py-1" data-testid={`buy-boost-${type}`}>
                      +2%
                    </button>
                  )}
                </div>
              ))}
            </div>
            <div className="text-xs text-[var(--text-secondary)] mt-2">Coût par boost: 80K-150K du trésor (officiers uniquement, max 20%)</div>
          </div>

          <div className="text-xs text-[var(--text-secondary)] mb-2">MEMBRES</div>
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
    <div className="card-terminal p-4">
      <div className="flex justify-between items-center mb-4">
        <div className="text-xs text-[var(--text-secondary)]">SYNDICATS DISPONIBLES</div>
        <button onClick={() => setCreating(true)} className="btn-terminal text-xs">CRÉER UN SYNDICAT</button>
      </div>
      {creating && (
        <div className="mb-4 p-3 bg-[var(--surface-highlight)] border border-[var(--primary)]">
          <input type="text" value={nom} onChange={(e) => setNom(e.target.value)} className="input-terminal w-full mb-2" placeholder="Nom du syndicat" />
          <div className="flex gap-2">
            <button onClick={creer} className="btn-terminal text-xs">CRÉER</button>
            <button onClick={() => setCreating(false)} className="btn-terminal-danger text-xs">ANNULER</button>
          </div>
        </div>
      )}
      <div className="space-y-2">
        {guildes.map(g => (
          <div key={g.id} className="flex justify-between items-center p-3 bg-[var(--surface-highlight)]">
            <div>
              <div className="font-bold">[{g.tag}] {g.nom}</div>
              <div className="text-xs text-[var(--text-secondary)]">{g.nb_membres} membres • Niv {g.niveau}</div>
            </div>
            <button onClick={() => rejoindre(g.id)} className="btn-terminal-secondary text-xs">REJOINDRE</button>
          </div>
        ))}
        {guildes.length === 0 && <div className="text-center py-8 text-[var(--text-secondary)]">Aucun syndicat</div>}
      </div>
    </div>
  );
};

// ==================== EVENTS PANEL ====================

const EventsPanel = () => {
  const { joueur, refresh } = useGame();
  const [event, setEvent] = useState(null);
  const [prochain, setProchain] = useState(null);
  const [temps, setTemps] = useState(0);
  const [attacking, setAttacking] = useState(false);

  useEffect(() => {
    const fetch = async () => {
      try {
        const res = await axios.get(`${API}/events/actuel`);
        setEvent(res.data.event);
        setProchain(res.data.prochain);
        setTemps(res.data.temps_restant || res.data.temps_avant || 0);
      } catch (e) { console.error(e); }
    };
    fetch();
    const int = setInterval(fetch, 15000);
    return () => clearInterval(int);
  }, []);

  useEffect(() => {
    if (temps <= 0) return;
    const int = setInterval(() => setTemps(t => Math.max(0, t - 1)), 1000);
    return () => clearInterval(int);
  }, [temps]);

  const attaquer = async () => {
    if (!event || attacking) return;
    setAttacking(true);
    try {
      const dmg = (joueur?.stats?.atk || 10) * 150;
      const res = await axios.post(`${API}/events/attaquer`, { event_id: event.event_id, damage: dmg });
      if (res.data.vaincu) toast.success("BOSS VAINCU !");
      else toast.success(`${fmt(res.data.damage)} dégâts !`);
      const ev = await axios.get(`${API}/events/actuel`);
      setEvent(ev.data.event);
    } catch (e) { toast.error(e.response?.data?.detail || "Erreur"); }
    finally { setAttacking(false); }
  };

  const fmtTime = (s) => `${Math.floor(s / 60).toString().padStart(2, "0")}:${(s % 60).toString().padStart(2, "0")}`;

  return (
    <div className="card-terminal p-4">
      <div className="text-xs text-[var(--text-secondary)] mb-3">[ - ] ÉVÉNEMENT COMMUNAUTAIRE</div>
      {event ? (
        <div className="bg-[var(--surface-highlight)] p-4 border border-[var(--accent-danger)]">
          <div className="flex justify-between items-start mb-4">
            <div>
              <h4 className="text-xl font-bold text-glow-danger">{event.nom}</h4>
              <p className="text-sm text-[var(--text-secondary)]">{event.desc}</p>
            </div>
            <div className="text-right">
              <div className="text-xs text-[var(--text-secondary)]">Temps Restant</div>
              <div className="text-xl font-bold text-[var(--accent-warning)]">{fmtTime(temps)}</div>
            </div>
          </div>
          <div className="mb-4">
            <div className="flex justify-between text-xs mb-1">
              <span>Niveau</span>
              <span className="text-[var(--accent-danger)]">{fmt(event.hp)} / {fmt(event.hp_max)}</span>
            </div>
            <div className="boss-health-track h-5">
              <div className="boss-health-fill" style={{ width: `${(event.hp / event.hp_max) * 100}%` }} />
            </div>
            <div className="text-xs text-center text-[var(--text-secondary)] mt-1">{Math.round((1 - event.hp / event.hp_max) * 100)}%</div>
          </div>
          <button onClick={attaquer} disabled={attacking || event.hp <= 0} className="btn-terminal-danger w-full">
            {event.hp <= 0 ? "BOSS VAINCU" : attacking ? "ATTAQUE..." : "ATTAQUER LE BOSS"}
          </button>
          {event.contributions?.length > 0 && (
            <div className="mt-4">
              <div className="text-xs text-[var(--text-secondary)] mb-2">TOP CONTRIBUTEURS</div>
              {event.contributions.sort((a, b) => b.damage - a.damage).slice(0, 5).map((c, i) => (
                <div key={c.user_id} className="flex justify-between text-xs p-1">
                  <span className={i === 0 ? "text-[var(--accent-warning)]" : ""}>#{i + 1} {c.pseudo}</span>
                  <span className="text-[var(--accent-danger)]">{fmt(c.damage)} DMG</span>
                </div>
              ))}
            </div>
          )}
        </div>
      ) : (
        <div className="text-center py-12 text-[var(--text-secondary)]">
          <Clock size={48} className="mx-auto mb-4 opacity-50" />
          <p>Aucun événement actif</p>
          {prochain && <p className="text-sm text-[var(--secondary)] mt-2">Prochain: {prochain.name} dans {fmtTime(temps)}</p>}
        </div>
      )}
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
    <div className="grid grid-cols-2 gap-4">
      <div className="col-span-2 card-terminal p-4">
        <div className="text-xs text-[var(--text-secondary)] mb-3">[ - ] RESSOURCES ACTUELLES</div>
        <div className="grid grid-cols-4 gap-3">
          {[
            ["Snippets", joueur?.ressources?.snippets || 0, "var(--primary)"],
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
              <span className="text-[var(--text-secondary)]">Niveau:</span>
              <span className="text-[var(--accent-warning)]">{act.niveau}</span>
            </div>
            <div className="xp-bar-track h-2">
              <div className="xp-bar-fill" style={{ width: `${(act.xp / act.xp_prochain) * 100}%` }} />
            </div>
            <div className="flex justify-between text-xs">
              <span className="text-[var(--text-secondary)]">XP: {fmt(act.xp)} / {fmt(act.xp_prochain)}</span>
              <span className="text-[var(--text-secondary)]">{act.taux_par_min}/min</span>
            </div>
            <div className="flex justify-between text-xs">
              <span className="text-[var(--text-secondary)]">Ressource:</span>
              <span style={{ color: colorsAct[actId] }}>{act.ressource}</span>
            </div>
            {act.active && act.en_attente > 0 && (
              <div className="flex justify-between text-xs">
                <span className="text-[var(--text-secondary)]">En attente:</span>
                <span className="text-[var(--primary)]">~{fmt(act.en_attente)}</span>
              </div>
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
  );
};

// ==================== CONTRATS PANEL ====================

const ContratsPanel = () => {
  const { joueur, refresh } = useGame();
  const [contrats, setContrats] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetch = async () => {
      try {
        const res = await axios.get(`${API}/joueur/contrats`);
        setContrats(res.data.contrats);
      } catch (e) { console.error(e); }
      finally { setLoading(false); }
    };
    fetch();
  }, [joueur]);

  const reclamer = async (contratId) => {
    try {
      const res = await axios.post(`${API}/joueur/contrats/reclamer?contrat_id=${contratId}`);
      toast.success(`+${fmt(res.data.recompenses.credits)} CR | +${res.data.recompenses.chips} Chips | +${res.data.recompenses.hackcoin} HC`);
      const updated = await axios.get(`${API}/joueur/contrats`);
      setContrats(updated.data.contrats);
      await refresh();
    } catch (e) { toast.error(e.response?.data?.detail || "Erreur"); }
  };

  const diffColors = { RAPIDE: "var(--primary)", STANDARD: "var(--secondary)", "ÉTENDU": "var(--accent-warning)", MARATHON: "var(--accent-danger)" };

  if (loading) return <div className="flex justify-center py-12"><div className="loading-spinner" /></div>;

  const completed = contrats.filter(c => c.complete && c.reclame).length;
  const total = contrats.length;

  return (
    <div className="space-y-4">
      <div className="card-terminal p-4">
        <div className="flex justify-between items-center mb-4">
          <div>
            <div className="text-xs text-[var(--text-secondary)]">[ - ] CONTRATS JOURNALIERS</div>
            <div className="text-xs text-[var(--text-secondary)] mt-1">Complétés: {completed}/{total}</div>
          </div>
          <div className="text-xs text-[var(--text-secondary)] font-mono">
            Réinitialisation: 00:00 UTC
          </div>
        </div>

        {completed === total && total > 0 && (
          <div className="mb-4 p-3 bg-[var(--surface-highlight)] border border-[var(--primary)] text-center">
            <div className="text-[var(--primary)] font-bold text-sm">TOUS LES CONTRATS COMPLÉTÉS !</div>
            <div className="text-xs text-[var(--text-secondary)] mt-1">Revenez demain pour de nouveaux contrats</div>
          </div>
        )}

        <div className="space-y-3">
          {contrats.map(c => {
            const pct = Math.min(100, (c.progres / c.objectif) * 100);
            return (
              <div key={c.id} className={`p-4 bg-[var(--surface-highlight)] border-l-4 ${c.complete ? (c.reclame ? "border-l-[var(--text-secondary)] opacity-60" : "border-l-[var(--primary)]") : "border-l-[var(--secondary)]"}`}
                data-testid={`contrat-${c.id}`}>
                <div className="flex justify-between items-start mb-2">
                  <div>
                    <div className="font-bold text-sm flex items-center gap-2">
                      {c.nom}
                      <span className="text-[10px] px-1.5 py-0.5 font-mono" style={{ color: diffColors[c.difficulte], border: `1px solid ${diffColors[c.difficulte]}` }}>
                        {c.difficulte}
                      </span>
                    </div>
                    <div className="text-xs text-[var(--text-secondary)] mt-1">{c.desc}</div>
                  </div>
                  {c.complete && !c.reclame && (
                    <button onClick={() => reclamer(c.id)} className="btn-terminal text-xs py-1 px-3" data-testid={`reclamer-${c.id}`}>
                      RÉCLAMER
                    </button>
                  )}
                  {c.reclame && <Check size={18} className="text-[var(--text-secondary)]" />}
                </div>

                <div className="mb-2">
                  <div className="flex justify-between text-xs mb-1">
                    <span className="text-[var(--text-secondary)]">Progression</span>
                    <span className={c.complete ? "text-[var(--primary)]" : "text-[var(--secondary)]"}>
                      {fmt(c.progres)} / {fmt(c.objectif)}
                    </span>
                  </div>
                  <div className="xp-bar-track h-2">
                    <div className="h-full transition-all" style={{ width: `${pct}%`, background: c.complete ? "var(--primary)" : "var(--secondary)" }} />
                  </div>
                </div>

                <div className="flex gap-4 text-xs">
                  <span className="text-[var(--accent-warning)]">{fmt(c.recompenses.credits)} CR</span>
                  <span className="text-[var(--secondary)]">{c.recompenses.chips} Chips</span>
                  <span className="text-[var(--primary)]">{c.recompenses.hackcoin} HC</span>
                </div>
              </div>
            );
          })}
          {contrats.length === 0 && (
            <div className="text-center py-8 text-[var(--text-secondary)]">Aucun contrat disponible</div>
          )}
        </div>
      </div>
    </div>
  );
};

// ==================== SUCCÈS PANEL ====================

const SuccesPanel = () => {
  const [succes, setSucces] = useState({});
  const [loading, setLoading] = useState(true);
  const [openCat, setOpenCat] = useState(null);

  useEffect(() => {
    const fetch = async () => {
      try {
        const res = await axios.get(`${API}/joueur/succes`);
        setSucces(res.data.succes);
        const firstKey = Object.keys(res.data.succes)[0];
        if (firstKey) setOpenCat(firstKey);
      } catch (e) { console.error(e); }
      finally { setLoading(false); }
    };
    fetch();
  }, []);

  if (loading) return <div className="flex justify-center py-12"><div className="loading-spinner" /></div>;

  const totalComplete = Object.values(succes).reduce((a, cat) => a + cat.succes.filter(s => s.complete).length, 0);
  const totalSucces = Object.values(succes).reduce((a, cat) => a + cat.succes.length, 0);

  return (
    <div className="space-y-4">
      <div className="card-terminal p-4">
        <div className="flex justify-between items-center mb-4">
          <div className="text-xs text-[var(--text-secondary)]">[ - ] SUCCÈS & RÉALISATIONS</div>
          <div className="text-sm font-bold text-[var(--accent-warning)]">
            <Medal size={14} className="inline mr-1" />
            {totalComplete} / {totalSucces}
          </div>
        </div>

        <div className="space-y-2">
          {Object.entries(succes).map(([catId, cat]) => {
            const catComplete = cat.succes.filter(s => s.complete).length;
            const isOpen = openCat === catId;

            return (
              <div key={catId} className="border border-[var(--border)]" data-testid={`succes-cat-${catId}`}>
                <button onClick={() => setOpenCat(isOpen ? null : catId)}
                  className="w-full p-3 flex justify-between items-center text-left hover:bg-[var(--surface-highlight)] transition-colors">
                  <div className="flex items-center gap-2">
                    {isOpen ? <CaretDown size={12} /> : <CaretRight size={12} />}
                    <span className="font-bold text-sm">{cat.nom}</span>
                  </div>
                  <span className={`text-xs font-mono ${catComplete === cat.succes.length ? "text-[var(--primary)]" : "text-[var(--text-secondary)]"}`}>
                    {catComplete}/{cat.succes.length}
                  </span>
                </button>

                {isOpen && (
                  <div className="p-3 pt-0 space-y-2">
                    {cat.succes.map(s => {
                      const pct = Math.min(100, (s.progres / s.objectif) * 100);
                      return (
                        <div key={s.id} className={`p-3 bg-[var(--surface-highlight)] ${s.complete ? "border-l-4 border-l-[var(--primary)]" : ""}`}
                          data-testid={`succes-${s.id}`}>
                          <div className="flex justify-between items-start mb-1">
                            <div>
                              <div className={`font-bold text-sm ${s.complete ? "text-[var(--primary)]" : ""}`}>
                                {s.complete && <Check size={12} className="inline mr-1" />}
                                {s.nom}
                              </div>
                              <div className="text-xs text-[var(--text-secondary)]">{s.desc}</div>
                            </div>
                            <span className={`text-xs font-mono ${s.complete ? "text-[var(--primary)]" : "text-[var(--text-secondary)]"}`}>
                              {fmt(s.progres)}/{fmt(s.objectif)}
                            </span>
                          </div>
                          <div className="xp-bar-track h-1.5 mt-2">
                            <div className="h-full transition-all" style={{ width: `${pct}%`, background: s.complete ? "var(--primary)" : "var(--secondary)" }} />
                          </div>
                        </div>
                      );
                    })}
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};

// ==================== CLASSEMENT PANEL ====================

const ClassementPanel = () => {
  const [tab, setTab] = useState("joueurs");
  const [joueurs, setJoueurs] = useState([]);
  const [guildes, setGuildes] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetch = async () => {
      setLoading(true);
      try {
        const [j, g] = await Promise.all([axios.get(`${API}/classement/joueurs`), axios.get(`${API}/classement/guildes`)]);
        setJoueurs(j.data.joueurs);
        setGuildes(g.data.guildes);
      } catch (e) { console.error(e); }
      finally { setLoading(false); }
    };
    fetch();
  }, []);

  if (loading) return <div className="flex justify-center py-12"><div className="loading-spinner" /></div>;

  return (
    <div className="card-terminal p-4">
      <div className="text-xs text-[var(--text-secondary)] mb-3">[ - ] CLASSEMENTS</div>
      <div className="flex gap-2 mb-4">
        <button onClick={() => setTab("joueurs")} className={`nav-tab ${tab === "joueurs" ? "active" : ""}`}>OPÉRATEURS</button>
        <button onClick={() => setTab("guildes")} className={`nav-tab ${tab === "guildes" ? "active" : ""}`}>SYNDICATS</button>
      </div>
      <div className="space-y-1">
        {tab === "joueurs" && joueurs.map((j, i) => (
          <div key={i} className="flex justify-between items-center p-2 bg-[var(--surface-highlight)] text-sm">
            <div className="flex items-center gap-3">
              <span className={`font-bold w-6 ${i === 0 ? "text-[var(--accent-warning)]" : i === 1 ? "text-gray-400" : i === 2 ? "text-orange-600" : ""}`}>#{i + 1}</span>
              <div>
                <div className="font-bold">{j.pseudo}</div>
                <div className="text-xs text-[var(--text-secondary)]">{j.classe}</div>
              </div>
            </div>
            <div className="text-right">
              <div className="font-bold text-[var(--primary)]">Niv {j.niveau}</div>
              <div className="text-xs text-[var(--text-secondary)]">{fmt(j.kills)} kills</div>
            </div>
          </div>
        ))}
        {tab === "guildes" && guildes.map((g, i) => (
          <div key={i} className="flex justify-between items-center p-2 bg-[var(--surface-highlight)] text-sm">
            <div className="flex items-center gap-3">
              <span className={`font-bold w-6 ${i === 0 ? "text-[var(--accent-warning)]" : ""}`}>#{i + 1}</span>
              <div>
                <div className="font-bold">[{g.tag}] {g.nom}</div>
                <div className="text-xs text-[var(--text-secondary)]">{g.nb_membres} membres</div>
              </div>
            </div>
            <div className="text-right">
              <div className="font-bold text-[var(--accent-danger)]">{fmt(g.damage_total)} DMG</div>
              <div className="text-xs text-[var(--text-secondary)]">Niv {g.niveau}</div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

// ==================== PROTECTED ROUTE ====================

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
    return (
      <div className="min-h-screen bg-[var(--background)] flex items-center justify-center">
        <div className="loading-spinner" />
      </div>
    );
  }

  if (!user) return <Navigate to="/auth" replace />;
  if (!joueur && retried) return <ChoixClasse />;
  if (!joueur) return (
    <div className="min-h-screen bg-[var(--background)] flex items-center justify-center">
      <div className="loading-spinner" />
    </div>
  );
  return children;
};

// ==================== APP ====================

function App() {
  return (
    <div className="App">
      <BrowserRouter>
        <AuthProvider>
          <GameProvider>
            <Toaster position="top-right" toastOptions={{
              style: { background: "var(--surface)", border: "1px solid var(--border)", color: "var(--text-primary)", fontFamily: "Azeret Mono" }
            }} />
            <Routes>
              <Route path="/auth" element={<AuthPage />} />
              <Route path="/game" element={<ProtectedRoute><Dashboard /></ProtectedRoute>} />
              <Route path="/" element={<Navigate to="/game" replace />} />
            </Routes>
          </GameProvider>
        </AuthProvider>
      </BrowserRouter>
    </div>
  );
}

export default App;
