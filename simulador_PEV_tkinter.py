# =============================================================================
# SIMULADOR DE CURVA PEV — Interface Tkinter + Matplotlib
# Análise de Destilação de Petróleo e Derivados
#
# por Renato Dutra Pereira Filho com uso de Claude (vibecoding)
# contato: renatodutrapereira em gmail.com 
# 
# SEM GARANTIAS DE USO - USO EXCLUSIVO DIDÁTICO
#
# Uso: python simulador_PEV_tkinter.py
#
# Referências:
#   - Riazi, M.R. (2005) Characterization and Properties of Petroleum Fractions
#   - Riazi & Daubert (1980) Ind. Eng. Chem. Process Des. Dev. 19(2)
#   - API Technical Data Book, 7ª ed.
#   - Edmister & Okamoto (1959)
#   - Lee & Kesler (1975) AIChE J.
#   - ASTM D86 / D1160 / D2887 — ANP 798/2019
# =============================================================================

import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure
from scipy.interpolate import PchipInterpolator
import warnings
warnings.filterwarnings("ignore")

# =============================================================================
# BANCO DE DADOS — Curvas PEV
# =============================================================================

BANCO = {
    # ── PETRÓLEOS ──────────────────────────────────────────────────────────
    "🛢️ Petróleo Brent (38° API)": {
        "grupo": "Petróleo", "API": 38.0, "enxofre": 0.37,
        "pvol": [0,5,10,20,30,40,50,60,70,80,90,95,100],
        "tpev": [10,48,85,148,208,268,328,395,468,540,620,672,740],
        "cor": "#4fc3f7",
    },
    "🛢️ Petróleo Leve WTI (40° API)": {
        "grupo": "Petróleo", "API": 40.0, "enxofre": 0.24,
        "pvol": [0,5,10,20,30,40,50,60,70,80,90,95,100],
        "tpev": [5,38,70,128,185,245,308,375,448,522,605,658,728],
        "cor": "#81d4fa",
    },
    "🛢️ Petróleo Leve Árabe (34° API)": {
        "grupo": "Petróleo", "API": 34.0, "enxofre": 1.80,
        "pvol": [0,5,10,20,30,40,50,60,70,80,90,95,100],
        "tpev": [20,62,100,168,230,295,358,428,500,570,645,695,760],
        "cor": "#0288d1",
    },
    "🛢️ Petróleo Pesado Marlim (20° API)": {
        "grupo": "Petróleo", "API": 20.0, "enxofre": 0.68,
        "pvol": [0,5,10,20,30,40,50,60,70,80,90,95,100],
        "tpev": [60,128,185,280,355,425,490,558,630,700,772,815,880],
        "cor": "#0277bd",
    },
    "🛢️ Petróleo Médio Mexicano (25° API)": {
        "grupo": "Petróleo", "API": 25.0, "enxofre": 3.40,
        "pvol": [0,5,10,20,30,40,50,60,70,80,90,95,100],
        "tpev": [40,95,148,235,310,385,455,528,600,672,748,795,858],
        "cor": "#01579b",
    },
    "🛢️ Petróleo Extra-Pesado Orinoco (8° API)": {
        "grupo": "Petróleo", "API": 8.0, "enxofre": 4.50,
        "pvol": [0,5,10,20,30,40,50,60,70,80,90,95,100],
        "tpev": [150,228,300,410,490,562,635,705,778,848,918,960,1020],
        "cor": "#b3e5fc",
    },
    # ── GASOLINAS ──────────────────────────────────────────────────────────
    "⛽ Gasolina Comum C (RON 87)": {
        "grupo": "Gasolina", "API": 60.0, "octanagem": 87,
        "pvol": [0,10,20,30,40,50,60,70,80,90,95,100],
        "tpev": [28,52,65,76,88,102,118,138,162,185,196,215],
        "cor": "#ef5350",
    },
    "⛽ Gasolina Premium A (RON 98)": {
        "grupo": "Gasolina", "API": 62.5, "octanagem": 98,
        "pvol": [0,10,20,30,40,50,60,70,80,90,95,100],
        "tpev": [32,55,68,80,93,108,124,144,168,192,202,220],
        "cor": "#e53935",
    },
    "⛽ Gasolina de Aviação AVGAS 100LL": {
        "grupo": "Gasolina", "API": 65.0, "octanagem": 100,
        "pvol": [0,10,20,30,40,50,60,70,80,90,95,100],
        "tpev": [38,58,70,82,95,110,126,145,162,178,188,205],
        "cor": "#f57f17",
    },
    "⛽ Nafta Pesada (Reforma Catalítica)": {
        "grupo": "Gasolina", "API": 52.0, "octanagem": None,
        "pvol": [0,10,20,30,40,50,60,70,80,90,95,100],
        "tpev": [85,100,112,122,132,142,152,162,172,185,193,208],
        "cor": "#e65100",
    },
    # ── QUEROSENES ─────────────────────────────────────────────────────────
    "✈️ Querosene Jet A-1 (aviação)": {
        "grupo": "Querosene", "API": 43.0, "ponto_fulgor": 38,
        "pvol": [0,10,20,30,40,50,60,70,80,90,95,100],
        "tpev": [155,172,182,192,202,212,222,232,244,262,272,290],
        "cor": "#66bb6a",
    },
    "✈️ Querosene Iluminante": {
        "grupo": "Querosene", "API": 40.0, "ponto_fulgor": 43,
        "pvol": [0,10,20,30,40,50,60,70,80,90,95,100],
        "tpev": [165,185,198,210,222,234,245,258,272,290,302,322],
        "cor": "#2e7d32",
    },
    "✈️ Querosene JP-8 (militar)": {
        "grupo": "Querosene", "API": 44.5, "ponto_fulgor": 38,
        "pvol": [0,10,20,30,40,50,60,70,80,90,95,100],
        "tpev": [148,165,175,185,195,205,218,230,242,260,270,288],
        "cor": "#a5d6a7",
    },
    # ── DIESELS ────────────────────────────────────────────────────────────
    "🚛 Diesel S-10 (10 ppm S)": {
        "grupo": "Diesel", "API": 36.0, "cetano": 51, "enxofre_ppm": 10,
        "pvol": [0,10,20,30,40,50,60,70,80,90,95,100],
        "tpev": [175,208,228,248,268,288,308,330,355,382,400,422],
        "cor": "#42a5f5",
    },
    "🚛 Diesel S-500 (500 ppm S)": {
        "grupo": "Diesel", "API": 34.5, "cetano": 48, "enxofre_ppm": 500,
        "pvol": [0,10,20,30,40,50,60,70,80,90,95,100],
        "tpev": [185,218,238,260,280,302,322,345,370,398,418,442],
        "cor": "#1565c0",
    },
    "🚛 Diesel Marítimo MGO": {
        "grupo": "Diesel", "API": 33.0, "cetano": 45, "enxofre_ppm": 1500,
        "pvol": [0,10,20,30,40,50,60,70,80,90,95,100],
        "tpev": [195,232,258,282,305,328,352,378,405,435,455,480],
        "cor": "#00838f",
    },
    "🚛 Diesel ULSD (ultra-baixo S)": {
        "grupo": "Diesel", "API": 37.5, "cetano": 55, "enxofre_ppm": 10,
        "pvol": [0,10,20,30,40,50,60,70,80,90,95,100],
        "tpev": [168,198,218,238,258,278,298,320,342,368,386,408],
        "cor": "#1976d2",
    },
}

CORTES_REFINO = [
    ("GLP / C1-C4",           -160,  36,  "#A78BFA"),
    ("Nafta Leve",               36, 100,  "#F59E0B"),
    ("Nafta Pesada",            100, 180,  "#FBBF24"),
    ("Querosene / Jet",         180, 270,  "#34D399"),
    ("Diesel",                  270, 370,  "#60A5FA"),
    ("Gasóleo Leve (LGO)",     370, 480,  "#F87171"),
    ("Gasóleo Pesado (HGO)",   480, 565,  "#FB923C"),
    ("Resíduo Atmosférico",     565, 900,  "#6B7280"),
]

# =============================================================================
# CORRELAÇÕES EMPÍRICAS
# =============================================================================

def propriedades_fracao(T_med_C, SG):
    """Riazi-Daubert (1980) + Lee-Kesler (1975)."""
    Tb_R = (T_med_C + 273.15) * 9 / 5
    try:
        M = (42.965
             * np.exp(2.097e-4 * Tb_R - 7.78712 * SG + 2.08476e-3 * Tb_R * SG)
             * Tb_R**2.26789 * SG**1.98786)
        M = float(np.clip(M, 50, 1200))
    except Exception:
        M = 200.0
    Tc_R = 24.2787 * Tb_R**0.58848 * SG**0.3596
    Tc   = Tc_R * 5 / 9 - 273.15
    Pc_psia = 3.12281e9 * Tb_R**(-2.3125) * SG**2.3201
    Pc_bar  = Pc_psia * 0.06895
    Tbr = Tb_R / Tc_R if Tc_R > 0 else 0.7
    if 0 < Tbr < 1.0:
        f0 = -5.92714 + 6.09648/Tbr + 1.28862*np.log(Tbr) - 0.169347*Tbr**6
        f1 = 15.2518  - 15.6875/Tbr - 13.4721*np.log(Tbr) + 0.43577 *Tbr**6
        omega = (-np.log(Pc_psia / 14.696) - f0) / f1 if abs(f1) > 0.01 else 0.3
        omega = float(np.clip(omega, 0, 2.0))
    else:
        omega = 0.3
    return M, Tc, Pc_bar, omega

def calcular_rendimentos(dados):
    """Rendimento de cada corte de destilação por integração numérica."""
    pvol = np.array(dados["pvol"], dtype=float)
    tpev = np.array(dados["tpev"], dtype=float)
    interp = PchipInterpolator(pvol, tpev)
    vols  = np.linspace(0, 100, 5000)
    temps = interp(vols)
    result = []
    for nome_c, Ti, Tf, cor in CORTES_REFINO:
        mask = (temps >= Ti) & (temps <= Tf)
        rend = float(np.trapezoid(mask.astype(float), vols))
        result.append((nome_c, Ti, Tf, cor, max(rend, 0.0)))
    return result

# =============================================================================
# APLICAÇÃO TKINTER
# =============================================================================

COR_BG      = "#0d1117"
COR_PANEL   = "#161b22"
COR_BORDA   = "#30363d"
COR_TEXTO   = "#f0f6fc"
COR_SUBTXT  = "#8b949e"
COR_ACCENT  = "#58a6ff"
COR_VERDE   = "#3fb950"
COR_AMARELO = "#d29922"
COR_VERMELHO= "#f85149"

GRUPOS = ["Petróleo", "Gasolina", "Querosene", "Diesel"]
GRUPO_COR = {
    "Petróleo":  COR_ACCENT,
    "Gasolina":  COR_VERMELHO,
    "Querosene": COR_VERDE,
    "Diesel":    "#a371f7",
}


class AppPEV(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Simulador de Curva PEV — Petróleo & Derivados")
        self.configure(bg=COR_BG)
        self.state("zoomed")          # maximizado no Windows
        self.resizable(True, True)

        # variáveis de seleção por fluido
        self.vars_fluido = {nome: tk.BooleanVar(value=False) for nome in BANCO}
        # opções de exibição
        self.var_cortes     = tk.BooleanVar(value=True)
        self.var_pontos     = tk.BooleanVar(value=True)
        self.var_legenda    = tk.BooleanVar(value=True)
        self.var_grade      = tk.BooleanVar(value=True)
        self.var_propriedades = tk.BooleanVar(value=False)

        self._build_ui()
        self._selecionar_grupo("Petróleo")   # seleção inicial
        self.atualizar_grafico()

    # ── CONSTRUÇÃO DA INTERFACE ──────────────────────────────────────────

    def _build_ui(self):
        # Frame esquerdo (painel de controle)
        self.frame_ctrl = tk.Frame(self, bg=COR_PANEL, width=290)
        self.frame_ctrl.pack(side=tk.LEFT, fill=tk.Y, padx=(8,0), pady=8)
        self.frame_ctrl.pack_propagate(False)

        # Frame direito (gráfico)
        self.frame_graf = tk.Frame(self, bg=COR_BG)
        self.frame_graf.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=8, pady=8)

        self._build_painel_controle()
        self._build_painel_grafico()

    def _build_painel_controle(self):
        p = self.frame_ctrl

        # Título do painel
        tk.Label(p, text="⚗️  Simulador PEV", bg=COR_PANEL, fg=COR_ACCENT,
                 font=("Consolas", 13, "bold")).pack(pady=(14,2))
        tk.Label(p, text="Ponto de Ebulição Verdadeiro", bg=COR_PANEL,
                 fg=COR_SUBTXT, font=("Consolas", 8)).pack(pady=(0,10))

        ttk.Separator(p, orient="horizontal").pack(fill=tk.X, padx=10, pady=4)

        # ── Botões de grupo ─────────────────────────────────────────────
        tk.Label(p, text="SELECIONAR GRUPO", bg=COR_PANEL, fg=COR_SUBTXT,
                 font=("Consolas", 8, "bold")).pack(anchor="w", padx=14, pady=(6,3))

        frame_grupos = tk.Frame(p, bg=COR_PANEL)
        frame_grupos.pack(fill=tk.X, padx=10, pady=(0,6))
        for g in GRUPOS:
            cor = GRUPO_COR[g]
            tk.Button(
                frame_grupos, text=g, bg=COR_BG, fg=cor,
                activebackground=cor, activeforeground=COR_BG,
                font=("Consolas", 8, "bold"), bd=0, padx=6, pady=3,
                cursor="hand2", relief="flat",
                command=lambda grp=g: self._selecionar_grupo(grp)
            ).pack(side=tk.LEFT, padx=2, pady=2)

        # Botões Todos / Nenhum
        frame_tn = tk.Frame(p, bg=COR_PANEL)
        frame_tn.pack(fill=tk.X, padx=10, pady=(0,8))
        tk.Button(frame_tn, text="✔ Todos", bg="#21262d", fg=COR_TEXTO,
                  font=("Consolas", 8), bd=0, padx=8, pady=3, cursor="hand2",
                  command=self._selecionar_todos).pack(side=tk.LEFT, padx=2)
        tk.Button(frame_tn, text="✖ Nenhum", bg="#21262d", fg=COR_TEXTO,
                  font=("Consolas", 8), bd=0, padx=8, pady=3, cursor="hand2",
                  command=self._deselecionar_todos).pack(side=tk.LEFT, padx=2)

        ttk.Separator(p, orient="horizontal").pack(fill=tk.X, padx=10, pady=4)

        # ── Lista de fluidos com scroll ──────────────────────────────────
        tk.Label(p, text="FLUIDOS DISPONÍVEIS", bg=COR_PANEL, fg=COR_SUBTXT,
                 font=("Consolas", 8, "bold")).pack(anchor="w", padx=14, pady=(4,3))

        frame_lista = tk.Frame(p, bg=COR_PANEL)
        frame_lista.pack(fill=tk.BOTH, expand=True, padx=6)

        canvas_lista = tk.Canvas(frame_lista, bg=COR_PANEL, highlightthickness=0)
        scrollbar = ttk.Scrollbar(frame_lista, orient="vertical",
                                  command=canvas_lista.yview)
        self.frame_checks = tk.Frame(canvas_lista, bg=COR_PANEL)

        self.frame_checks.bind("<Configure>",
            lambda e: canvas_lista.configure(
                scrollregion=canvas_lista.bbox("all")))

        canvas_lista.create_window((0, 0), window=self.frame_checks, anchor="nw")
        canvas_lista.configure(yscrollcommand=scrollbar.set)
        canvas_lista.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Scroll com mouse
        canvas_lista.bind_all("<MouseWheel>",
            lambda e: canvas_lista.yview_scroll(-1*(e.delta//120), "units"))

        # Checkboxes por grupo
        self.checks = {}
        grupo_atual = None
        for nome, dados in BANCO.items():
            grp = dados["grupo"]
            if grp != grupo_atual:
                grupo_atual = grp
                cor_g = GRUPO_COR[grp]
                tk.Label(self.frame_checks, text=f"── {grp.upper()} ──",
                         bg=COR_PANEL, fg=cor_g,
                         font=("Consolas", 8, "bold")).pack(
                             anchor="w", padx=6, pady=(8,2))

            cb = tk.Checkbutton(
                self.frame_checks,
                text=nome,
                variable=self.vars_fluido[nome],
                bg=COR_PANEL, fg=dados["cor"],
                selectcolor=COR_BG,
                activebackground=COR_PANEL,
                activeforeground=dados["cor"],
                font=("Consolas", 8),
                anchor="w", cursor="hand2",
                command=self.atualizar_grafico,
            )
            cb.pack(fill=tk.X, padx=8, pady=1)
            self.checks[nome] = cb

        ttk.Separator(p, orient="horizontal").pack(fill=tk.X, padx=10, pady=6)

        # ── Opções de exibição ───────────────────────────────────────────
        tk.Label(p, text="OPÇÕES DE EXIBIÇÃO", bg=COR_PANEL, fg=COR_SUBTXT,
                 font=("Consolas", 8, "bold")).pack(anchor="w", padx=14, pady=(2,4))

        opcoes = [
            (self.var_cortes,      "🏷️  Bandas de corte"),
            (self.var_pontos,      "⚬  Pontos experimentais"),
            (self.var_legenda,     "📋  Legenda"),
            (self.var_grade,       "⊞  Grade"),
            (self.var_propriedades,"🔬  Tabela de propriedades"),
        ]
        for var, txt in opcoes:
            tk.Checkbutton(
                p, text=txt, variable=var,
                bg=COR_PANEL, fg=COR_TEXTO,
                selectcolor=COR_BG,
                activebackground=COR_PANEL, activeforeground=COR_ACCENT,
                font=("Consolas", 8), anchor="w", cursor="hand2",
                command=self.atualizar_grafico,
            ).pack(fill=tk.X, padx=14, pady=2)

        ttk.Separator(p, orient="horizontal").pack(fill=tk.X, padx=10, pady=6)

        # ── Botão plotar e exportar ───────────────────────────────────────
        tk.Button(p, text="📊  ATUALIZAR GRÁFICO",
                  bg=COR_ACCENT, fg=COR_BG,
                  font=("Consolas", 9, "bold"), bd=0, pady=7, cursor="hand2",
                  command=self.atualizar_grafico
                  ).pack(fill=tk.X, padx=14, pady=(0,4))

        tk.Button(p, text="💾  EXPORTAR PNG",
                  bg="#21262d", fg=COR_TEXTO,
                  font=("Consolas", 9), bd=0, pady=6, cursor="hand2",
                  command=self.exportar_png
                  ).pack(fill=tk.X, padx=14, pady=(0,4))

        # Rodapé
        tk.Label(p, text="Riazi-Daubert (1980) · Lee-Kesler (1975)\nASTM D86 · API TDB · ANP 798/2019",
                 bg=COR_PANEL, fg=COR_SUBTXT, font=("Consolas", 7),
                 justify="center").pack(pady=(8,10))

    def _build_painel_grafico(self):
        # Figura Matplotlib embutida
        self.fig = Figure(facecolor=COR_BG)
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.frame_graf)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        toolbar_frame = tk.Frame(self.frame_graf, bg=COR_BG)
        toolbar_frame.pack(fill=tk.X)
        toolbar = NavigationToolbar2Tk(self.canvas, toolbar_frame)
        toolbar.config(bg=COR_BG)
        toolbar.update()

    # ── LÓGICA DE SELEÇÃO ────────────────────────────────────────────────

    def _selecionar_grupo(self, grupo):
        for nome, dados in BANCO.items():
            self.vars_fluido[nome].set(dados["grupo"] == grupo)
        self.atualizar_grafico()

    def _selecionar_todos(self):
        for v in self.vars_fluido.values():
            v.set(True)
        self.atualizar_grafico()

    def _deselecionar_todos(self):
        for v in self.vars_fluido.values():
            v.set(False)
        self.atualizar_grafico()

    # ── PLOTAGEM PRINCIPAL ───────────────────────────────────────────────

    def atualizar_grafico(self):
        selecionados = [n for n, v in self.vars_fluido.items() if v.get()]
        self.fig.clear()

        mostrar_props = self.var_propriedades.get() and len(selecionados) == 1

        if mostrar_props:
            gs = self.fig.add_gridspec(2, 1, height_ratios=[2.5, 1],
                                       hspace=0.38, top=0.93, bottom=0.08,
                                       left=0.08, right=0.97)
            ax = self.fig.add_subplot(gs[0])
            ax_tab = self.fig.add_subplot(gs[1])
        else:
            ax = self.fig.add_subplot(111)
            self.fig.subplots_adjust(top=0.92, bottom=0.09, left=0.08, right=0.97)
            ax_tab = None

        ax.set_facecolor(COR_PANEL)
        for sp in ax.spines.values():
            sp.set_color(COR_BORDA)

        # Bandas de corte de destilação
        if self.var_cortes.get():
            for nome_c, Ti, Tf, cor_c in CORTES_REFINO:
                ax.axvspan(max(Ti, -20), min(Tf, 1050),
                           alpha=0.09, color=cor_c, zorder=0)
                ax.text((max(Ti,-20)+min(Tf,1050))/2, 98, nome_c,
                        ha="center", va="top", fontsize=6,
                        color=cor_c, rotation=90, alpha=0.85, zorder=1)

        if not selecionados:
            ax.text(0.5, 0.5, "Selecione ao menos um fluido no painel esquerdo",
                    transform=ax.transAxes, ha="center", va="center",
                    color=COR_SUBTXT, fontsize=12)
        else:
            for nome in selecionados:
                dados = BANCO[nome]
                pv = np.array(dados["pvol"], dtype=float)
                tp = np.array(dados["tpev"], dtype=float)
                interp = PchipInterpolator(tp, pv)
                tf = np.linspace(tp[0], tp[-1], 600)
                vf = np.clip(interp(tf), 0, 100)
                cor = dados["cor"]

                # Linha suavizada
                ax.plot(tf, vf, lw=2.4, color=cor,
                        label=nome, zorder=5)

                # Pontos experimentais
                if self.var_pontos.get():
                    ax.scatter(tp, pv, s=32, color=cor, zorder=6,
                               edgecolors="white", linewidths=0.5)

            # Marcadores T10, T50, T90 para cada curva
            for nome in selecionados:
                dados = BANCO[nome]
                pv = np.array(dados["pvol"], dtype=float)
                tp = np.array(dados["tpev"], dtype=float)
                interp_inv = PchipInterpolator(pv, tp)
                for pct, lbl in [(10,"T10"),(50,"T50"),(90,"T90")]:
                    if pv[0] <= pct <= pv[-1]:
                        t_ref = float(interp_inv(pct))
                        ax.plot([t_ref, t_ref], [0, pct],
                                ls=":", lw=0.8, color=dados["cor"], alpha=0.45, zorder=3)
                        ax.plot([ax.get_xlim()[0] if ax.get_xlim()[0] > -100 else 0, t_ref],
                                [pct, pct],
                                ls=":", lw=0.8, color=dados["cor"], alpha=0.45, zorder=3)

        # Eixos e decoração
        ax.set_xlim(-20, 1050)
        ax.set_ylim(0, 100)
        ax.set_xlabel("Temperatura de Ebulição (°C)", color=COR_SUBTXT, fontsize=10)
        ax.set_ylabel("Volume Recuperado (%)", color=COR_SUBTXT, fontsize=10)
        ax.tick_params(colors=COR_SUBTXT, labelsize=9)
        if self.var_grade.get():
            ax.grid(True, color="#21262d", lw=0.7, ls="--", zorder=0)

        titulo = "CURVA PEV — Ponto de Ebulição Verdadeiro"
        if selecionados:
            grupos_sel = sorted({BANCO[n]["grupo"] for n in selecionados})
            titulo += f"  [{' · '.join(grupos_sel)}]"
        ax.set_title(titulo, color=COR_ACCENT, fontsize=11,
                     fontweight="bold", pad=10)
        self.fig.patch.set_facecolor(COR_BG)

        if self.var_legenda.get() and selecionados:
            leg = ax.legend(
                loc="upper left", fontsize=7.5,
                framealpha=0.4, facecolor=COR_PANEL,
                edgecolor=COR_BORDA, labelcolor=COR_TEXTO,
                ncol=2 if len(selecionados) > 6 else 1,
            )

        # ── Tabela de propriedades (apenas 1 fluido selecionado) ──────────
        if mostrar_props and ax_tab is not None:
            nome_u = selecionados[0]
            dados_u = BANCO[nome_u]
            SG = 141.5 / (dados_u["API"] + 131.5)
            rendimentos = calcular_rendimentos(dados_u)

            ax_tab.set_facecolor(COR_PANEL)
            ax_tab.axis("off")
            ax_tab.set_title(
                f"Propriedades das Frações — {nome_u}  "
                f"(Riazi-Daubert 1980 · Lee-Kesler 1975)",
                color=COR_AMARELO, fontsize=9, fontweight="bold", pad=5)

            cab   = ["Fração", "Tini\n(°C)", "Tfim\n(°C)", "Tmed\n(°C)",
                     "Rend.\n(% vol)", "MM\n(g/mol)", "Tc\n(°C)", "Pc\n(bar)", "ω"]
            linhas = []
            for nome_c, Ti, Tf, cor_c, rend in rendimentos:
                if rend > 0.5:
                    T_med = (max(Ti, 20) + Tf) / 2
                    M, Tc, Pc, omega = propriedades_fracao(T_med, SG)
                    linhas.append([nome_c, str(Ti), str(Tf),
                                   f"{T_med:.0f}", f"{rend:.1f}",
                                   f"{M:.0f}", f"{Tc:.0f}",
                                   f"{Pc:.1f}", f"{omega:.3f}"])

            if linhas:
                tab = ax_tab.table(
                    cellText=linhas, colLabels=cab,
                    cellLoc="center", loc="center",
                    bbox=[0.0, 0.0, 1.0, 1.0])
                tab.auto_set_font_size(False)
                tab.set_fontsize(8)
                for (row, col), cell in tab.get_celld().items():
                    if row == 0:
                        cell.set_facecolor("#21262d")
                        cell.set_text_props(color=COR_ACCENT,
                                            fontweight="bold", fontsize=8)
                        cell.set_height(0.22)
                    else:
                        cell.set_facecolor(
                            "#0d1117" if row % 2 == 0 else COR_PANEL)
                        cell.set_text_props(color=COR_TEXTO, fontsize=8)
                        cell.set_height(0.16)
                    cell.set_edgecolor(COR_BORDA)
            else:
                ax_tab.text(0.5, 0.5, "Nenhuma fração com rendimento significativo",
                            transform=ax_tab.transAxes, ha="center",
                            color=COR_SUBTXT, fontsize=9)

        self.canvas.draw()

    # ── EXPORTAR PNG ──────────────────────────────────────────────────────

    def exportar_png(self):
        from tkinter.filedialog import asksaveasfilename
        path = asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG", "*.png"), ("PDF", "*.pdf"), ("SVG", "*.svg")],
            title="Salvar gráfico como...",
            initialfile="curva_PEV"
        )
        if path:
            self.fig.savefig(path, dpi=150, bbox_inches="tight",
                             facecolor=self.fig.get_facecolor())
            messagebox.showinfo("Exportado", f"Gráfico salvo em:\n{path}")


# =============================================================================
# ENTRY POINT
# =============================================================================

if __name__ == "__main__":
    app = AppPEV()
    app.mainloop()
