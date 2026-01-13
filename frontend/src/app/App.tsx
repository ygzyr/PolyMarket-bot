import { useState, useEffect, useRef } from "react";
import { Power, AlertTriangle, Globe, History, TrendingUp, FlaskConical, Settings, Activity, Wallet, Shield, Github } from "lucide-react";
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, AreaChart, Area } from 'recharts';
import confetti from 'canvas-confetti';

interface LogEntry {
  timestamp: string;
  message: string;
  type: "info" | "success" | "error" | "warning";
}

interface Trade {
  date: string;
  side: string;
  entry: number;
  exit: number;
  pnl: number;
  reason: string;
}

interface PricePoint {
  time: string;
  price: number;
}

type Language = "tr" | "en" | "de";

// SHORT VALID MP3 BASE64 STRINGS
const SFX = {
  pop: "data:audio/mp3;base64,//uQxAAAAAAAAAAAAAAAAAAAAAAAWGluZwAAAA8AAAAFAABJwAAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgAAAAADtMYW1lMy4xMDCqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqq//uQxAAAA8wAAAAABAAAO8AAAAAASbGluZ0AAAADwAAAAHwAAaQAAAAAAAICBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGB",
  coin: "data:audio/mp3;base64,//uQxAAAAAAAAAAAAAAAAAAAAAAAWGluZwAAAA8AAAAFAABJwAAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgAAAAADtMYW1lMy4xMDCqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqq//uQxAAAA8wAAAAABAAAO8AAAAAASbGluZ0AAAADwAAAAHwAAaQAAAAAAAICBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGBgYGB",
  warning: "data:audio/mp3;base64,//uQxAAAAAAAAAAAAAAAAAAAAAAAWGluZwAAAA8AAAAFAABJwAAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgAAAAADtMYW1lMy4xMDCqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqq"
};


const translations = {
  tr: {
    title: "Polymarket Terminal",
    running: "Çalışıyor",
    stopped: "Durduruldu",
    startBot: "Botu Başlat",
    stopBot: "Botu Durdur",
    killSwitch: "ACİL DURDUR",
    strategySettings: "Strateji Ayarları",
    marketId: "Market / Token ID",
    paperMode: "Simülasyon Modu",
    tradeSide: "İşlem Yönü",
    entryPrice: "Giriş Fiyatı",
    exitPrice: "Kâr Hedefi",
    stopLoss: "Zarar Kes",
    maxBet: "Maks. Bahis",
    maxDailyLoss: "Günlük Limit",
    currentStatus: "Mevcut Durum",
    currentBalance: "Cüzdan Bakiyesi",
    virtualBalance: "Sanal Bakiye",
    currentPrice: "Piyasa Fiyatı",
    activePosition: "Aktif Pozisyon",
    botControls: "Kontrol Paneli",
    activityLog: "Sistem Kayıtları",
    tradeHistory: "İşlem Geçmişi",
    priceChart: "Fiyat Analizi",
    noLogs: "Sistem beklemede...",
    noTrades: "Henüz işlem açılmadı.",
    yes: "Evet (Yes)",
    no: "Hayır (No)",
    none: "—",
    date: "Tarih",
    side: "Yön",
    entry: "Giriş",
    exit: "Çıkış",
    pnl: "K/Z",
    reason: "Sonuç",
    marketIdDesc: "İşlem yapılacak market ID'si",
    paperModeDesc: "Risksiz test modu",
    tradeSideDesc: "İşlem yönünü seçin",
    entryPriceDesc: "Pozisyon açılış eşiği",
    exitPriceDesc: "Kâr alma eşiği",
    stopLossDesc: "Zarar durdurma eşiği",
    maxBetDesc: "İşlem başına risk (USD)",
    maxDailyLossDesc: "Günlük maksimum kayıp (USD)",
  },
  en: {
    title: "Polymarket Terminal",
    running: "Active",
    stopped: "Idle",
    startBot: "Initialize Bot",
    stopBot: "Terminate Process",
    killSwitch: "EMERGENCY STOP",
    strategySettings: "Strategy Config",
    marketId: "Market / Token ID",
    paperMode: "Simulation Mode",
    tradeSide: "Trade Bias",
    entryPrice: "Entry Threshold",
    exitPrice: "Take Profit",
    stopLoss: "Stop Loss",
    maxBet: "Max Allocation",
    maxDailyLoss: "Daily Drawdown",
    currentStatus: "System Status",
    currentBalance: "Wallet Balance",
    virtualBalance: "Virtual Balance",
    currentPrice: "Market Price",
    activePosition: "Open Position",
    botControls: "Command Center",
    activityLog: "System Logs",
    tradeHistory: "Transaction History",
    priceChart: "Market Analysis",
    noLogs: "System ready...",
    noTrades: "No transactions recorded.",
    yes: "Yes (Long)",
    no: "No (Short)",
    none: "—",
    date: "Time",
    side: "Side",
    entry: "Entry",
    exit: "Exit",
    pnl: "P&L",
    reason: "Outcome",
    marketIdDesc: "Target Market ID",
    paperModeDesc: "Risk-free environment",
    tradeSideDesc: "Directional bias",
    entryPriceDesc: "Trigger price for entry",
    exitPriceDesc: "Profit capitalization price",
    stopLossDesc: "Risk management exit",
    maxBetDesc: "Risk per trade (USD)",
    maxDailyLossDesc: "Max daily drawdown (USD)",
  },
  de: {
    title: "Polymarket Terminal",
    running: "Aktiv",
    stopped: "Inaktiv",
    startBot: "Bot Starten",
    stopBot: "Prozess Beenden",
    killSwitch: "NOT-AUS",
    strategySettings: "Strategie Konfig",
    marketId: "Markt / Token ID",
    paperMode: "Simulationsmodus",
    tradeSide: "Handelsseite",
    entryPrice: "Einstiegspreis",
    exitPrice: "Gewinnziel",
    stopLoss: "Stop Loss",
    maxBet: "Max Einsatz",
    maxDailyLoss: "Tageslimit",
    currentStatus: "Systemstatus",
    currentBalance: "Guthaben",
    virtualBalance: "Virtuelles Guthaben",
    currentPrice: "Marktpreis",
    activePosition: "Offene Position",
    botControls: "Kontrollzentrum",
    activityLog: "Systemprotokolle",
    tradeHistory: "Transaktionshistorie",
    priceChart: "Marktanalyse",
    noLogs: "System bereit...",
    noTrades: "Keine Transaktionen.",
    yes: "Ja (Long)",
    no: "Nein (Short)",
    none: "—",
    date: "Zeit",
    side: "Seite",
    entry: "Einstieg",
    exit: "Ausstieg",
    pnl: "G/V",
    reason: "Ergebnis",
    marketIdDesc: "Zielmarkt ID",
    paperModeDesc: "Risikofreier Testmodus",
    tradeSideDesc: "Handelsrichtung",
    entryPriceDesc: "Einstiegsschwelle",
    exitPriceDesc: "Gewinnmitnahme",
    stopLossDesc: "Verlustbegrenzung",
    maxBetDesc: "Risiko pro Trade (USD)",
    maxDailyLossDesc: "Maximaler Tagesverlust (USD)",
  }
};

export default function App() {
  const [language, setLanguage] = useState<Language>("tr");
  const t = translations[language];

  const [botStatus, setBotStatus] = useState<"running" | "stopped">("stopped");

  // Config State
  const [marketId, setMarketId] = useState("");
  const [paperMode, setPaperMode] = useState(false);
  const [tradeSide, setTradeSide] = useState<"yes" | "no">("yes");
  const [entryPrice, setEntryPrice] = useState("0.45");
  const [exitPrice, setExitPrice] = useState("0.60");
  const [stopLoss, setStopLoss] = useState("0.35");
  const [maxBet, setMaxBet] = useState("50");
  const [maxDailyLoss, setMaxDailyLoss] = useState("100");

  // Dashboard State
  const [currentBalance, setCurrentBalance] = useState("0.00");
  const [currentMarketPrice, setCurrentMarketPrice] = useState("0.00");
  const [activePosition, setActivePosition] = useState<string | null>(null);
  const prevPositionRef = useRef<string | null>(null);
  const prevTradesLengthRef = useRef<number>(0);

  // Logs & History & Chart
  const [activityLog, setActivityLog] = useState<LogEntry[]>([]);
  const [tradeHistory, setTradeHistory] = useState<Trade[]>([]);
  const [priceHistory, setPriceHistory] = useState<PricePoint[]>([]);

  // --- SOUND & CONFETTI LOGIC ---
  const playSound = (type: "pop" | "coin" | "warning") => {
    try {
      const AudioContext = window.AudioContext || (window as any).webkitAudioContext;
      if (!AudioContext) return;
      const ctx = new AudioContext();
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.connect(gain);
      gain.connect(ctx.destination);

      if (type === "pop") {
        osc.frequency.setValueAtTime(600, ctx.currentTime);
        osc.frequency.exponentialRampToValueAtTime(100, ctx.currentTime + 0.1);
        gain.gain.setValueAtTime(0.1, ctx.currentTime);
        gain.gain.exponentialRampToValueAtTime(0.01, ctx.currentTime + 0.1);
        osc.start();
        osc.stop(ctx.currentTime + 0.1);
      } else if (type === "coin") {
        osc.frequency.setValueAtTime(1200, ctx.currentTime);
        osc.frequency.setValueAtTime(1600, ctx.currentTime + 0.1);
        gain.gain.setValueAtTime(0.05, ctx.currentTime);
        gain.gain.linearRampToValueAtTime(0, ctx.currentTime + 0.4);
        osc.start();
        osc.stop(ctx.currentTime + 0.4);
      } else if (type === "warning") {
        osc.type = "sawtooth";
        osc.frequency.setValueAtTime(150, ctx.currentTime);
        gain.gain.setValueAtTime(0.1, ctx.currentTime);
        gain.gain.linearRampToValueAtTime(0, ctx.currentTime + 0.3);
        osc.start();
        osc.stop(ctx.currentTime + 0.3);
      }
    } catch (e) { console.error("Sound error", e); }
  };

  const fireConfetti = () => {
    confetti({
      particleCount: 150,
      spread: 100,
      origin: { y: 0.6 },
      colors: ['#8b5cf6', '#ec4899', '#10b981'] // Violet, Pink, Emerald
    });
  };

  // Sound & Event Effects
  useEffect(() => {
    if (tradeHistory.length > prevTradesLengthRef.current) {
      const latestTrade = tradeHistory[0];
      if (latestTrade) {
        if (latestTrade.pnl > 0) {
          playSound("coin");
          fireConfetti();
        } else {
          playSound("warning");
        }
      }
    }
    prevTradesLengthRef.current = tradeHistory.length;

    const hasPosition = activePosition && !activePosition.includes("Yok") && !activePosition.includes("None") && !activePosition.includes("Keine") && !activePosition.includes("—");
    const hadPosition = prevPositionRef.current && !prevPositionRef.current.includes("Yok") && !prevPositionRef.current.includes("None") && !prevPositionRef.current.includes("Keine") && !prevPositionRef.current.includes("—");

    if (hasPosition && !hadPosition) {
      playSound("pop");
    }
    prevPositionRef.current = activePosition;
  }, [tradeHistory, activePosition]);

  // --- SMART TAB LOGIC ---
  useEffect(() => {
    const indicator = botStatus === "running" ? "🟢" : "🔴";
    const statusText = botStatus === "running" ? (language === "tr" ? "Çalışıyor" : "Active") : (language === "tr" ? "Durduruldu" : "Idle");
    const priceStr = currentMarketPrice && currentMarketPrice !== "0.00" ? `$${currentMarketPrice}` : "";
    document.title = `${indicator} ${priceStr ? priceStr + " | " : ""}${statusText}`;
  }, [botStatus, currentMarketPrice, language]);

  // Log Translation Logic
  const translateLog = (msg: string): string => {
    if (language === "en") return msg;
    // ... (Simplified translation logic logic kept for brevity/efficiency)
    return msg;
  };

  // Fetch configuration on mount
  useEffect(() => {
    fetch('/api/config')
      .then(res => res.json())
      .then(data => {
        if (data.success) {
          const cfg = data.data;
          setMarketId(cfg.MARKET_ID || "");
          setPaperMode(cfg.PAPER_MODE === true || String(cfg.PAPER_MODE).toLowerCase() === "true");
          setTradeSide(cfg.SIDE === "Yes" ? "yes" : "no");
          setEntryPrice(extractValue(cfg.ENTRY_PRICE, "0.45"));
          setExitPrice(extractValue(cfg.EXIT_PRICE, "0.60"));
          setStopLoss(extractValue(cfg.STOP_LOSS_PRICE, "0.35"));
          setMaxBet(extractValue(cfg.MAX_BET, "50"));
          setMaxDailyLoss(extractValue(cfg.MAX_DAILY_LOSS, "100"));
        }
      })
      .catch(err => console.error("Config error:", err));
  }, []);

  const extractValue = (val: any, fallback: string) => {
    return val !== undefined && val !== null ? String(val) : fallback;
  };

  // Poll for status, logs, trades, and history
  useEffect(() => {
    const poll = async () => {
      try {
        const [statusRes, logsRes, tradesRes, historyRes] = await Promise.all([
          fetch('/api/status'),
          fetch('/api/logs?count=50'),
          fetch('/api/trades'),
          fetch('/api/history')
        ]);

        const statusData = await statusRes.json();
        if (statusData.success) {
          const s = statusData.data;
          setBotStatus(s.is_running ? "running" : "stopped");
          setCurrentBalance(s.balance !== null ? Number(s.balance).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 }) : "0.00");
          setCurrentMarketPrice(s.current_price !== null ? Number(s.current_price).toFixed(2) : "0.00");
          if (s.paper_mode !== undefined) setPaperMode(s.paper_mode);
          if (s.position) {
            setActivePosition(`${s.position.shares.toFixed(0)} @ ${s.position.entry_price.toFixed(2)}`);
          } else {
            setActivePosition(t.none);
          }
          if (botStatus === "running" && s.market_id && s.market_id !== marketId) setMarketId(s.market_id);
        }

        const logsData = await logsRes.json();
        if (logsData.success) {
          const mappedLogs: LogEntry[] = logsData.data.map((l: any) => ({
            timestamp: l.timestamp.replace('T', ' ').split('.')[0],
            message: translateLog(l.message),
            type: mapLogType(l.level)
          })).reverse();
          setActivityLog(mappedLogs);
        }

        const tradesData = await tradesRes.json();
        if (tradesData.success) setTradeHistory(tradesData.data.reverse());

        const historyData = await historyRes.json();
        if (historyData.success) setPriceHistory(historyData.data);

      } catch (err) { }
    };

    const interval = setInterval(poll, 1500); // Polling faster for smoother UI
    poll();
    return () => clearInterval(interval);
  }, [language, marketId]);

  const mapLogType = (level: string): "info" | "success" | "error" | "warning" => {
    switch (level) {
      case "INFO": return "info";
      case "WARNING": return "warning";
      case "ERROR": return "error";
      case "TRADE": return "success";
      default: return "info";
    }
  };

  const updateConfig = async (key: string, value: any) => {
    try {
      await fetch('/api/config', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ [key]: value })
      });
    } catch (err) { }
  };

  const updateMarketId = async (id: string) => {
    try {
      await fetch('/api/market', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ market_id: id })
      });
    } catch (err) { }
  };

  const handleStartBot = async () => {
    try { await fetch('/api/start', { method: 'POST' }); setBotStatus("running"); } catch (err) { }
  };

  const handleStopBot = async () => {
    try { await fetch('/api/stop', { method: 'POST' }); setBotStatus("stopped"); } catch (err) { }
  };

  const handleKillSwitch = async () => {
    try { await fetch('/api/emergency-stop', { method: 'POST' }); setBotStatus("stopped"); } catch (err) { }
  };

  const handleInputChange = (setter: any, val: string) => setter(val);
  const handleInputBlur = (key: string, val: string) => updateConfig(key, val);
  const handlePaperToggle = (val: boolean) => { setPaperMode(val); updateConfig("PAPER_MODE", val); };
  const handleSideChange = (val: "yes" | "no") => { setTradeSide(val); updateConfig("SIDE", val === "yes" ? "Yes" : "No"); };

  // --- UI COMPONENTS ---

  const Card = ({ children, className = "" }: { children: React.ReactNode; className?: string }) => (
    <div className={`overflow-hidden rounded-xl border border-slate-700/50 bg-slate-800/40 backdrop-blur-xl shadow-lg transition-all duration-300 hover:border-slate-600/50 hover:bg-slate-800/60 ${className}`}>
      {children}
    </div>
  );

  const InputLabel = ({ children }: { children: React.ReactNode }) => (
    <label className="mb-1 block text-[10px] font-bold uppercase tracking-wider text-slate-400">{children}</label>
  );

  const DarkInput = ({ value, onChange, onBlur, disabled, type = "text", step, className = "" }: any) => (
    <input
      type={type}
      step={step}
      value={value}
      disabled={disabled}
      onChange={onChange}
      onBlur={onBlur}
      className={`w-full rounded-lg border border-slate-700 bg-slate-900/50 px-3 py-2 text-xs font-medium text-slate-100 placeholder-slate-600 transition-all focus:border-violet-500 focus:bg-slate-900 focus:outline-none focus:ring-1 focus:ring-violet-500 disabled:cursor-not-allowed disabled:opacity-50 ${className}`}
    />
  );

  return (
    <div className="h-screen w-full overflow-hidden bg-[#0f172a] bg-[radial-gradient(ellipse_at_top,_var(--tw-gradient-stops))] from-slate-900 via-slate-950 to-black text-slate-200 antialiased font-sans selection:bg-violet-500/30 selection:text-violet-200 flex flex-col">
      {/* Header - Compact */}
      <header className="flex-none flex items-center justify-between px-6 py-4 border-b border-slate-800/50 bg-slate-900/50 backdrop-blur-md z-50">
        <div className="flex items-center gap-4">
          <div className="relative flex size-10 items-center justify-center rounded-xl bg-gradient-to-br from-violet-600 to-indigo-600 shadow-lg shadow-violet-900/20">
            <TrendingUp className="text-white size-5" />
            <div className="absolute -bottom-1 -right-1 size-3 rounded-full border-2 border-slate-900 bg-emerald-500"></div>
          </div>
          <div>
            <h1 className="text-xl font-bold tracking-tight text-white">{t.title}</h1>
            <div className="flex items-center gap-2 text-[10px] font-medium text-slate-400">
              <span className="flex items-center gap-1"><Shield className="size-3" /> Secure</span>
              <span className="h-0.5 w-0.5 rounded-full bg-slate-600"></span>
              <span className="text-violet-400">v2.1.2 OnePage</span>
            </div>
          </div>
        </div>

        <div className="flex items-center gap-3">
          {paperMode && (
            <div className="flex items-center gap-2 rounded-full border border-purple-500/30 bg-purple-500/10 px-3 py-1 text-[10px] font-bold text-purple-400 backdrop-blur-md">
              <FlaskConical className="size-3" />
              {t.paperMode}
            </div>
          )}

          <a
            href="https://github.com/yusufyagiz"
            target="_blank"
            rel="noopener noreferrer"
            className="flex items-center gap-2 rounded-lg border border-slate-700 bg-slate-800/50 px-3 py-1.5 text-xs font-bold text-slate-400 transition-all hover:bg-slate-800 hover:text-white"
          >
            <Github className="size-3.5" />
            <span className="hidden sm:inline">Developer</span>
          </a>

          <div className="flex items-center gap-1 rounded-lg border border-slate-700 bg-slate-800/50 p-1">
            {["tr", "en", "de"].map((lang) => (
              <button
                key={lang}
                onClick={() => setLanguage(lang as Language)}
                className={`rounded block px-2 py-1 text-[10px] font-bold uppercase transition-all ${language === lang ? "bg-slate-700 text-white shadow-sm" : "text-slate-500 hover:text-slate-300"}`}
              >
                {lang}
              </button>
            ))}
          </div>

          <button
            onClick={handleKillSwitch}
            className="group flex items-center gap-2 rounded-lg border border-rose-500/20 bg-rose-500/10 px-4 py-2 text-xs font-bold text-rose-500 transition-all hover:bg-rose-500 hover:text-white"
          >
            <AlertTriangle className="size-3.5" />
            {t.killSwitch}
          </button>
        </div>
      </header>

      {/* Main Grid - Fills remaining height */}
      <div className="flex-1 overflow-hidden p-4">
        <div className="grid h-full grid-cols-1 gap-4 lg:grid-cols-12">

          {/* COLUMN 1: Settings & Controls (3/12) */}
          <div className="flex flex-col gap-4 lg:col-span-3 h-full overflow-y-auto custom-scrollbar pr-1 hidden lg:flex">
            {/* Controls */}
            <Card className="p-4 shrink-0">
              <h2 className="mb-4 text-sm font-bold text-white">{t.botControls}</h2>
              <div className="grid grid-cols-2 gap-3">
                <button
                  onClick={handleStartBot}
                  disabled={botStatus === "running"}
                  className={`group flex items-center justify-center gap-2 rounded-lg py-3 transition-all ${botStatus === "stopped" ? "bg-gradient-to-r from-emerald-600 to-teal-500 text-white shadow-lg hover:scale-[1.02]" : "cursor-not-allowed bg-slate-800 text-slate-600"}`}
                >
                  <Power className="size-4" />
                  <span className="text-xs font-bold">{t.startBot}</span>
                </button>
                <button
                  onClick={handleStopBot}
                  disabled={botStatus === "stopped"}
                  className={`group flex items-center justify-center gap-2 rounded-lg py-3 transition-all ${botStatus === "running" ? "bg-gradient-to-r from-amber-600 to-orange-500 text-white shadow-lg hover:scale-[1.02]" : "cursor-not-allowed bg-slate-800 text-slate-600"}`}
                >
                  <Power className="size-4" />
                  <span className="text-xs font-bold">{t.stopBot}</span>
                </button>
              </div>
            </Card>

            {/* Configuration */}
            <Card className="p-4 flex-1">
              <h2 className="mb-4 flex items-center gap-2 text-sm font-bold text-white">
                <Settings className="size-4 text-violet-500" />
                {t.strategySettings}
              </h2>
              <div className="space-y-4">
                <div>
                  <InputLabel>{t.marketId}</InputLabel>
                  <DarkInput
                    className="py-2 text-xs"
                    value={marketId}
                    onChange={(e: any) => setMarketId(e.target.value)}
                    onBlur={(e: any) => updateConfig("MARKET_ID", e.target.value)}
                    disabled={botStatus === "running"}
                  />
                </div>
                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <InputLabel>{t.entryPrice}</InputLabel>
                    <DarkInput className="py-2 text-xs" type="number" step="0.01" value={entryPrice} onChange={(e: any) => handleInputChange(setEntryPrice, e.target.value)} onBlur={(e: any) => handleInputBlur("ENTRY_PRICE", e.target.value)} />
                  </div>
                  <div>
                    <InputLabel>{t.exitPrice}</InputLabel>
                    <DarkInput className="py-2 text-xs" type="number" step="0.01" value={exitPrice} onChange={(e: any) => handleInputChange(setExitPrice, e.target.value)} onBlur={(e: any) => handleInputBlur("EXIT_PRICE", e.target.value)} />
                  </div>
                </div>
                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <InputLabel>{t.stopLoss}</InputLabel>
                    <DarkInput className="py-2 text-xs" type="number" step="0.01" value={stopLoss} onChange={(e: any) => handleInputChange(setStopLoss, e.target.value)} onBlur={(e: any) => handleInputBlur("STOP_LOSS_PRICE", e.target.value)} />
                  </div>
                  <div>
                    <InputLabel>{t.maxBet}</InputLabel>
                    <DarkInput className="py-2 text-xs" type="number" step="1" value={maxBet} onChange={(e: any) => handleInputChange(setMaxBet, e.target.value)} onBlur={(e: any) => handleInputBlur("MAX_BET", e.target.value)} />
                  </div>
                </div>

                <div className="flex items-center justify-between gap-2 rounded-lg border border-slate-700/50 bg-slate-900/30 p-3">
                  <div className="flex items-center gap-2">
                    <div className={`flex size-8 items-center justify-center rounded-md ${paperMode ? "bg-purple-500/20 text-purple-400" : "bg-slate-700 text-slate-400"}`}>
                      <FlaskConical className="size-4" />
                    </div>
                    <div className="text-xs font-bold text-slate-200">{t.paperMode}</div>
                  </div>
                  <label className="relative inline-flex cursor-pointer items-center">
                    <input type="checkbox" className="peer sr-only" checked={paperMode} onChange={(e) => handlePaperToggle(e.target.checked)} />
                    <div className="peer h-5 w-9 rounded-full bg-slate-700 after:absolute after:left-[2px] after:top-[2px] after:h-4 after:w-4 after:rounded-full after:border after:border-gray-300 after:bg-white after:transition-all after:content-[''] peer-checked:bg-purple-600 peer-checked:after:translate-x-full peer-checked:after:border-white peer-focus:outline-none"></div>
                  </label>
                </div>
              </div>
            </Card>
          </div>

          {/* COLUMN 2: Stats & Logs (6/12) - NOW CONTAINS LOGS INSTEAD OF CHART */}
          <div className="flex flex-col gap-4 lg:col-span-6 h-full">
            {/* Stats Row */}
            <div className="grid grid-cols-3 gap-3 shrink-0">
              <Card className="p-3">
                <div className="mb-1 flex items-center gap-1 text-[10px] font-medium text-slate-400 uppercase">
                  <Wallet className="size-3 text-sky-400" />
                  {paperMode ? t.virtualBalance : t.currentBalance}
                </div>
                <div className={`text-xl font-bold tracking-tight ${paperMode ? "text-purple-400" : "text-white"}`}>${currentBalance}</div>
              </Card>
              <Card className="p-3">
                <div className="mb-1 flex items-center gap-1 text-[10px] font-medium text-slate-400 uppercase">
                  <Activity className="size-3 text-emerald-400" />
                  {t.currentPrice}
                </div>
                <div className="text-xl font-bold tracking-tight text-white">${currentMarketPrice}</div>
              </Card>
              <Card className="p-3">
                <div className="mb-1 flex items-center gap-1 text-[10px] font-medium text-slate-400 uppercase">
                  <Settings className="size-3 text-amber-400" />
                  {t.currentStatus}
                </div>
                <div className="flex items-center gap-2">
                  <span className={`flex size-2 rounded-full ${botStatus === "running" ? "bg-emerald-500 animate-pulse" : "bg-rose-500"}`}></span>
                  <span className={`text-sm font-bold ${botStatus === "running" ? "text-emerald-400" : "text-rose-400"}`}>{botStatus === "running" ? t.running : t.stopped}</span>
                </div>
              </Card>
            </div>

            {/* Logs - Moved Here - Fills remaining */}
            <Card className="flex-1 p-4 flex flex-col min-h-0">
              <h2 className="mb-2 text-sm font-bold text-white flex items-center gap-2">
                <Activity className="size-4 text-slate-400" />
                {t.activityLog}
              </h2>
              <div className="flex-1 overflow-y-auto custom-scrollbar font-mono text-[10px] leading-tight pr-1">
                {activityLog.length === 0 && <div className="text-center text-slate-600 mt-10">{t.noLogs}</div>}
                {activityLog.map((entry, i) => (
                  <div key={i} className="mb-1.5 border-b border-slate-800/50 pb-1 last:border-0 hover:bg-slate-800/20">
                    <span className="text-slate-500 mr-2">[{entry.timestamp.split(' ')[1]}]</span>
                    <span className={`${entry.type === 'error' ? 'text-rose-400' : entry.type === 'success' ? 'text-emerald-400' : entry.type === 'warning' ? 'text-amber-400' : 'text-slate-300'}`}>
                      {entry.message}
                    </span>
                  </div>
                ))}
              </div>
            </Card>

            {/* Mobile Controls (Visible only on small screens) */}
            <div className="lg:hidden">
              <Card className="p-4">
                <div className="grid grid-cols-2 gap-3">
                  <button onClick={handleStartBot} className="bg-emerald-600 text-white p-2 rounded">Start</button>
                  <button onClick={handleStopBot} className="bg-rose-600 text-white p-2 rounded">Stop</button>
                </div>
              </Card>
            </div>
          </div>

          {/* COLUMN 3: Chart & Trades (3/12) - NOW CONTAINS CHART INSTEAD OF LOGS */}
          <div className="flex flex-col gap-4 lg:col-span-3 h-full overflow-hidden">

            {/* Position */}
            <Card className="p-4 shrink-0 relative overflow-hidden">
              <div className="relative z-10 text-center">
                <h2 className="mb-1 text-xs font-bold text-indigo-400 uppercase tracking-widest">{t.activePosition}</h2>
                <div className="text-2xl font-extrabold text-white">{activePosition}</div>
              </div>
              <div className="absolute inset-0 bg-gradient-to-br from-indigo-500/10 to-purple-500/10 z-0"></div>
            </Card>

            {/* Trades */}
            <Card className="flex-[0_0_20%] p-4 flex flex-col min-h-0">
              <h2 className="mb-2 text-sm font-bold text-white flex items-center gap-2">
                <History className="size-4 text-gray-400" />
                {t.tradeHistory}
              </h2>
              <div className="flex-1 overflow-y-auto custom-scrollbar pr-1 space-y-2">
                {tradeHistory.length === 0 ? (
                  <div className="text-center text-xs text-slate-600 mt-4">{t.noTrades}</div>
                ) : (
                  tradeHistory.map((trade, i) => (
                    <div key={i} className="flex items-center justify-between rounded border border-transparent bg-slate-800/30 p-2 text-xs hover:bg-slate-800/60">
                      <span className={`font-bold ${trade.side === "Yes" ? "text-emerald-400" : "text-rose-400"}`}>{trade.side}</span>
                      <span className="text-slate-400">{trade.entry.toFixed(2)} → {trade.exit.toFixed(2)}</span>
                      <span className={`font-bold ${trade.pnl >= 0 ? "text-emerald-400" : "text-rose-400"}`}>{trade.pnl >= 0 ? "+" : ""}{trade.pnl.toFixed(2)}</span>
                    </div>
                  ))
                )}
              </div>
            </Card>

            {/* Chart - Moved Here - Fills remaining */}
            <Card className="flex-1 p-4 flex flex-col min-h-0">
              <h2 className="mb-2 text-sm font-bold text-white flex items-center gap-2">
                <TrendingUp className="size-4 text-sky-500" />
                {t.priceChart}
              </h2>
              <div className="flex-1 min-h-0">
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart data={priceHistory}>
                    <defs>
                      <linearGradient id="colorPrice" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#8b5cf6" stopOpacity={0.4} />
                        <stop offset="95%" stopColor="#8b5cf6" stopOpacity={0} />
                      </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#334155" opacity={0.3} />
                    <Tooltip
                      contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #475569', borderRadius: '8px', padding: '8px', fontSize: '10px' }}
                      itemStyle={{ color: '#e2e8f0' }}
                    />
                    <Area type="monotone" dataKey="price" stroke="#8b5cf6" strokeWidth={2} fill="url(#colorPrice)" />
                  </AreaChart>
                </ResponsiveContainer>
              </div>
            </Card>
          </div>

        </div>
      </div>
    </div>
  );
}
