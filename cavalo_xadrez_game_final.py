import json
import random
import time
from dataclasses import dataclass
from typing import List, Tuple

import plotly.graph_objects as go
import streamlit as st


# ==========================================================
# CONFIGURAÇÃO
# ==========================================================
st.set_page_config(
    page_title="Horse of Chess",
    page_icon="♞",
    layout="wide"
)


# ==========================================================
# CSS
# ==========================================================
st.markdown("""
<style>
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}

html, body, [data-testid="stAppViewContainer"] {
    background: radial-gradient(circle at top, #1e1b4b 0%, #020617 55%, #000000 100%);
    color: #f8fafc;
}

.block-container {
    padding-top: 1rem;
    max-width: 1900px;
    padding-left: 2rem;
    padding-right: 2rem;
}

.game-title {
    font-size: clamp(2rem, 4vw, 3.2rem);
    font-weight: 900;
    text-align: center;
    color: #facc15;
    text-shadow: 0 0 22px rgba(250,204,21,0.8);
    margin-bottom: 0.2rem;
}

.game-subtitle {
    text-align: center;
    color: #93c5fd;
    margin-bottom: 1rem;
    font-size: clamp(0.9rem, 1.5vw, 1.15rem);
}

.panel {
    background: rgba(15,23,42,0.88);
    border: 1px solid rgba(59,130,246,0.35);
    border-radius: 18px;
    padding: 16px;
    box-shadow: 0 0 24px rgba(37,99,235,0.18);
    margin-bottom: 16px;
}

.info-card {
    background: linear-gradient(180deg, #111827, #020617);
    border: 1px solid rgba(250,204,21,0.28);
    border-radius: 16px;
    padding: 15px;
    min-height: 150px;
    box-shadow: 0 0 18px rgba(250,204,21,0.10);
    overflow-wrap: break-word;
}

.info-title {
    font-size: 1.1rem;
    font-weight: 900;
    color: #facc15;
    margin-bottom: 8px;
}

.info-text {
    font-size: 0.9rem;
    color: #dbeafe;
    line-height: 1.35;
}

.kpi-card {
    background: linear-gradient(180deg, #111827, #020617);
    border: 1px solid rgba(56,189,248,0.35);
    border-radius: 16px;
    padding: 12px;
    text-align: center;
    box-shadow: 0 0 18px rgba(56,189,248,0.10);
}

.kpi-value {
    font-size: clamp(1.2rem, 2vw, 1.8rem);
    font-weight: 900;
    color: #38bdf8;
    text-shadow: 0 0 12px rgba(56,189,248,0.55);
}

.kpi-label {
    font-size: clamp(0.65rem, 1vw, 0.85rem);
    color: #cbd5e1;
    text-transform: uppercase;
}

.stButton>button {
    background: linear-gradient(90deg, #2563eb, #7c3aed);
    color: white;
    border: none;
    border-radius: 12px;
    min-height: 46px;
    font-weight: 800;
    box-shadow: 0 0 18px rgba(59,130,246,0.35);
    white-space: normal;
}

.stButton>button:hover {
    color: #facc15;
    background: linear-gradient(90deg, #7c3aed, #2563eb);
}

@media (max-width: 900px) {
    .block-container {
        padding-left: 0.8rem;
        padding-right: 0.8rem;
    }

    .info-card {
        min-height: auto;
        margin-bottom: 8px;
    }
}
</style>
""", unsafe_allow_html=True)


# ==========================================================
# CONSTANTES
# ==========================================================
N = 8
MOVES = [
    (2, 1), (1, 2), (-1, 2), (-2, 1),
    (-2, -1), (-1, -2), (1, -2), (2, -1)
]


@dataclass
class Resultado:
    path: List[Tuple[int, int]]
    generations_used: int
    history: List[int]
    method: str
    tempo_exec: float = 0.0


# ==========================================================
# FUNÇÕES BASE
# ==========================================================
def inside(r: int, c: int) -> bool:
    return 0 <= r < N and 0 <= c < N


def legal_moves(pos: Tuple[int, int], visited: set) -> List[Tuple[int, int]]:
    r, c = pos
    moves = []
    for dr, dc in MOVES:
        nr, nc = r + dr, c + dc
        if inside(nr, nc) and (nr, nc) not in visited:
            moves.append((nr, nc))
    return moves


def degree(pos: Tuple[int, int], visited: set) -> int:
    return len(legal_moves(pos, visited))


def square_label(r: int, c: int) -> str:
    return f"{'ABCDEFGH'[c]}{8-r}"


# ==========================================================
# WARNSDORFF
# ==========================================================
def warnsdorff(start: Tuple[int, int], max_seconds: float = 10.0) -> Resultado:
    t0 = time.time()

    path = [start]
    visited = {start}
    current = start

    for _ in range(63):
        if time.time() - t0 > max_seconds:
            break

        candidates = legal_moves(current, visited)
        if not candidates:
            break

        candidates.sort(key=lambda p: degree(p, visited | {p}))
        current = candidates[0]
        path.append(current)
        visited.add(current)

    return Resultado(
        path=path,
        generations_used=1,
        history=[len(path)],
        method="Warnsdorff",
        tempo_exec=time.time() - t0
    )

    candidates.sort(key=lambda p: degree(p, visited | {p}))
    current = candidates[0]
    path.append(current)
    visited.add(current)

    return Resultado(
        path=path,
        generations_used=1,
        history=[len(path)],
        method="Warnsdorff",
        tempo_exec=time.time() - t0
    )


# ==========================================================
# GRAFOS + BACKTRACKING
# ==========================================================
def graph_backtracking(
    start: Tuple[int, int],
    max_seconds: float = 10.0,
    max_iterations: int = 1_000_000
) -> Resultado:
    t0 = time.time()

    path = [start]
    visited = {start}
    best_path = path[:]

    iterations = 0
    history = []

    def dfs(pos):
        nonlocal iterations, best_path

        iterations += 1

        if iterations >= max_iterations:
            return False

        if len(path) > len(best_path):
            best_path = path[:]
            history.append(len(best_path))

        if len(path) == 64:
            return True

        if time.time() - t0 > max_seconds:
            return False

        candidates = legal_moves(pos, visited)
        random.shuffle(candidates)

        for nxt in candidates:
            visited.add(nxt)
            path.append(nxt)

            if dfs(nxt):
                return True

            path.pop()
            visited.remove(nxt)

        return False

    dfs(start)

    if not history:
        history = [len(best_path)]

    return Resultado(
        path=best_path,
        generations_used=iterations,
        history=history,
        method="Grafos",
        tempo_exec=time.time() - t0
    )


# ==========================================================
# ALGORITMO GENÉTICO
# ==========================================================
def decode_chromosome(chromosome: List[int], start: Tuple[int, int]) -> List[Tuple[int, int]]:
    path = [start]
    visited = {start}
    current = start

    for gene in chromosome:
        candidates = legal_moves(current, visited)
        if not candidates:
            break

        candidates.sort(key=lambda p: (degree(p, visited | {p}), p[0], p[1]))
        chosen = candidates[gene % len(candidates)]

        path.append(chosen)
        visited.add(chosen)
        current = chosen

        if len(path) == 64:
            break

    return path


def create_individual() -> List[int]:
    return [random.randint(0, 7) for _ in range(63)]


def ga_fitness(chromosome: List[int], start: Tuple[int, int]) -> int:
    return len(decode_chromosome(chromosome, start))


def crossover(p1: List[int], p2: List[int]):
    point = random.randint(1, 62)
    return p1[:point] + p2[point:], p2[:point] + p1[point:]


def mutate(chromosome: List[int], rate: float = 0.08):
    child = chromosome[:]
    for i in range(len(child)):
        if random.random() < rate:
            child[i] = random.randint(0, 7)
    return child


def genetic_algorithm(start: Tuple[int, int], generations: int, max_seconds: float = 10.0) -> Resultado:
    t0 = time.time()

    pop_size = 220
    elite = 10
    population = [create_individual() for _ in range(pop_size)]

    best_chrom = population[0][:]
    best_fit = 0
    history = []

    for _ in range(1, generations + 1):
        if time.time() - t0 > max_seconds:
            break

        population.sort(key=lambda ch: ga_fitness(ch, start), reverse=True)

        current = population[0]
        current_fit = ga_fitness(current, start)

        if current_fit > best_fit:
            best_fit = current_fit
            best_chrom = current[:]

        history.append(best_fit)

        if best_fit == 64:
            break

        new_pop = population[:elite]

        while len(new_pop) < pop_size:
            p1, p2 = random.sample(population[:60], 2)
            c1, c2 = crossover(p1, p2)

            new_pop.append(mutate(c1))
            if len(new_pop) < pop_size:
                new_pop.append(mutate(c2))

        population = new_pop

    path = decode_chromosome(best_chrom, start)

    return Resultado(
        path=path,
        generations_used=len(history),
        history=history,
        method="Algoritmo Genético",
        tempo_exec=time.time() - t0
    )


# ==========================================================
# TABULEIRO 2D ANIMADO HTML
# ==========================================================
def render_game_board(path: List[Tuple[int, int]], speed_ms: int = 420, board_size: int = 410, uid: str = "board"):
    safe_uid = f"{uid}_{random.randint(1000, 9999)}"
    path_json = json.dumps([{"r": r, "c": c, "label": square_label(r, c)} for r, c in path])
    complete = "true" if len(path) == 64 else "false"

    html = f"""
    <html>
    <head>
    <style>
        body {{ margin: 0; background: transparent; font-family: Segoe UI, Arial, sans-serif; }}
        .wrap {{ display:flex; justify-content:center; padding:6px; }}
        .container {{
            position:relative;
            width:{board_size}px;
            height:{board_size}px;
            border:3px solid #facc15;
            border-radius:18px;
            overflow:hidden;
            background:#111827;
            box-shadow:0 0 22px rgba(250,204,21,.45);
        }}
        .board {{
            display:grid;
            grid-template-columns:repeat(8,1fr);
            grid-template-rows:repeat(8,1fr);
            width:100%;
            height:100%;
        }}
        .cell {{
            display:flex;
            align-items:center;
            justify-content:center;
            font-size:9px;
            font-weight:800;
        }}
        .light {{ background:#fef3c7; color:#333; }}
        .dark {{ background:#7c2d12; color:#fff; }}
        .trail {{
            position:absolute;
            width:{board_size/16}px;
            height:{board_size/16}px;
            border-radius:50%;
            background:rgba(34,197,94,.75);
            color:white;
            font-size:10px;
            font-weight:900;
            display:flex;
            align-items:center;
            justify-content:center;
            transform:translate(-50%,-50%);
            z-index:4;
        }}
        .line {{
            position:absolute;
            height:4px;
            background:#38bdf8;
            transform-origin:left center;
            border-radius:999px;
            box-shadow:0 0 8px #38bdf8;
            z-index:3;
        }}
        .knight {{
            position:absolute;
            transform:translate(-50%,-50%);
            font-size:{board_size/12}px;
            color:#facc15;
            text-shadow:0 0 16px rgba(250,204,21,.9);
            z-index:10;
            transition:left {speed_ms}ms ease-in-out, top {speed_ms}ms ease-in-out;
        }}
        .hud {{
            position:absolute;
            top:8px;
            left:8px;
            z-index:20;
            background:rgba(15,23,42,.85);
            color:#e0f2fe;
            padding:5px 8px;
            border-radius:10px;
            font-size:11px;
            font-weight:800;
        }}
        .victory {{
            position:absolute;
            inset:0;
            display:none;
            align-items:center;
            justify-content:center;
            flex-direction:column;
            background:radial-gradient(circle, rgba(250,204,21,.35), rgba(2,6,23,.92));
            z-index:30;
        }}
        .victory h1 {{
            color:#facc15;
            font-size:34px;
            text-shadow:0 0 25px rgba(250,204,21,1);
        }}
    </style>
    </head>
    <body>
    <div class="wrap">
        <div class="container" id="{safe_uid}_container">
            <div class="board" id="{safe_uid}_board"></div>
            <div class="hud" id="{safe_uid}_hud">Jogada: 0 / {len(path)}</div>
            <div class="knight" id="{safe_uid}_knight">♞</div>
            <div class="victory" id="{safe_uid}_victory">
                <h1>CHECK MATE</h1>
                <p>64 casas visitadas</p>
            </div>
        </div>
    </div>

    <script>
        const path = {path_json};
        const complete = {complete};
        const speed = {speed_ms};
        const size = {board_size};

        const board = document.getElementById("{safe_uid}_board");
        const knight = document.getElementById("{safe_uid}_knight");
        const container = document.getElementById("{safe_uid}_container");
        const hud = document.getElementById("{safe_uid}_hud");
        const victory = document.getElementById("{safe_uid}_victory");

        for (let r = 0; r < 8; r++) {{
            for (let c = 0; c < 8; c++) {{
                const cell = document.createElement("div");
                cell.className = "cell " + (((r+c)%2===0) ? "light" : "dark");
                cell.innerText = String.fromCharCode(65+c) + (8-r);
                board.appendChild(cell);
            }}
        }}

        function center(pos) {{
            const cellSize = size / 8;
            return {{
                x: pos.c * cellSize + cellSize / 2,
                y: pos.r * cellSize + cellSize / 2
            }};
        }}

        function addTrail(pos, index) {{
            const p = center(pos);
            const t = document.createElement("div");
            t.className = "trail";
            t.style.left = p.x + "px";
            t.style.top = p.y + "px";
            t.innerText = index + 1;
            container.appendChild(t);
        }}

        function addLine(a, b) {{
            const p1 = center(a);
            const p2 = center(b);
            const dx = p2.x - p1.x;
            const dy = p2.y - p1.y;
            const len = Math.sqrt(dx*dx + dy*dy);
            const ang = Math.atan2(dy, dx) * 180 / Math.PI;

            const line = document.createElement("div");
            line.className = "line";
            line.style.left = p1.x + "px";
            line.style.top = p1.y + "px";
            line.style.width = len + "px";
            line.style.transform = "rotate(" + ang + "deg)";
            container.appendChild(line);
        }}

        async function animate() {{
            if (!path || path.length === 0) return;

            let p0 = center(path[0]);
            knight.style.left = p0.x + "px";
            knight.style.top = p0.y + "px";
            addTrail(path[0], 0);
            hud.innerText = "Jogada: 1 / " + path.length;

            await new Promise(r => setTimeout(r, speed));

            for (let i = 1; i < path.length; i++) {{
                addLine(path[i-1], path[i]);
                const p = center(path[i]);
                knight.style.left = p.x + "px";
                knight.style.top = p.y + "px";
                hud.innerText = "Jogada: " + (i+1) + " / " + path.length;
                await new Promise(r => setTimeout(r, speed + 50));
                addTrail(path[i], i);
            }}

            if (complete) {{
                await new Promise(r => setTimeout(r, 500));
                victory.style.display = "flex";
            }}
        }}

        setTimeout(animate, 250);
    </script>
    </body>
    </html>
    """

    st.components.v1.html(html, height=board_size + 90, scrolling=False)


# ==========================================================
# TABULEIRO 3D
# ==========================================================
def tabuleiro_3d(path: List[Tuple[int, int]], titulo: str = "Arena 3D do Cavalo") -> go.Figure:
    fig = go.Figure()

    # Tabuleiro 3D
    for r in range(8):
        for c in range(8):
            color = "#fef3c7" if (r + c) % 2 == 0 else "#7c2d12"

            fig.add_trace(go.Mesh3d(
                x=[c, c + 1, c + 1, c],
                y=[r, r, r + 1, r + 1],
                z=[0, 0, 0, 0],
                i=[0, 0],
                j=[1, 2],
                k=[2, 3],
                color=color,
                opacity=1,
                showscale=False,
                hoverinfo="skip",
                name="Casa"
            ))

# ==========================================================
# ANIMAÇÃO 3D DO AG
# ==========================================================
def animacao_3d_ag(path, speed=0.2):
    import time
    placeholder = st.empty()

    for i in range(1, len(path) + 1):
        sub_path = path[:i]

        xs = [c + 0.5 for r, c in sub_path]
        ys = [r + 0.5 for r, c in sub_path]
        zs = [j * 0.15 + 0.3 for j in range(len(sub_path))]

        fig = go.Figure()

        # TABULEIRO 3D
        for r in range(8):
            for c in range(8):
                color = "#fef3c7" if (r + c) % 2 == 0 else "#7c2d12"

                fig.add_trace(go.Mesh3d(
                    x=[c, c+1, c+1, c],
                    y=[r, r, r+1, r+1],
                    z=[0, 0, 0.2, 0.2],
                    i=[0, 0],
                    j=[1, 2],
                    k=[2, 3],
                    color=color,
                    showscale=False
                ))

        # TRAJETÓRIA
        fig.add_trace(go.Scatter3d(
            x=xs,
            y=ys,
            z=zs,
            mode="lines+markers",
            line=dict(color="#38bdf8", width=6),
            marker=dict(size=5, color="#22c55e")
        ))

        # CAVALO
        fig.add_trace(go.Scatter3d(
            x=[xs[-1]],
            y=[ys[-1]],
            z=[zs[-1] + 0.3],
            mode="text",
            text=["♞"],
            textfont=dict(size=40, color="#facc15")
        ))

        fig.update_layout(
            title="Arena 3D — AG em execução",
            height=700,
            paper_bgcolor="#020617",
            scene=dict(
                bgcolor="#020617",
                camera=dict(eye=dict(x=1.6, y=1.6, z=1.2))
            )
        )

        placeholder.plotly_chart(fig, use_container_width=True)
        time.sleep(speed)

    # Linhas do grid
    for i in range(9):
        fig.add_trace(go.Scatter3d(
            x=[0, 8],
            y=[i, i],
            z=[0.01, 0.01],
            mode="lines",
            line=dict(color="#0f172a", width=3),
            showlegend=False,
            hoverinfo="skip"
        ))
        fig.add_trace(go.Scatter3d(
            x=[i, i],
            y=[0, 8],
            z=[0.01, 0.01],
            mode="lines",
            line=dict(color="#0f172a", width=3),
            showlegend=False,
            hoverinfo="skip"
        ))

    if path:
        xs = [c + 0.5 for r, c in path]
        ys = [r + 0.5 for r, c in path]
        zs = [i * 0.10 + 0.25 for i in range(len(path))]

        fig.add_trace(go.Scatter3d(
            x=xs,
            y=ys,
            z=zs,
            mode="lines+markers+text",
            text=[str(i + 1) for i in range(len(path))],
            textposition="top center",
            marker=dict(
                size=5,
                color=zs,
                colorscale="Viridis",
                opacity=0.95
            ),
            line=dict(color="#38bdf8", width=8),
            hovertext=[square_label(r, c) for r, c in path],
            hovertemplate="Casa: %{hovertext}<br>Jogada: %{text}<extra></extra>",
            name="Trajetória"
        ))

        fig.add_trace(go.Scatter3d(
            x=[xs[-1]],
            y=[ys[-1]],
            z=[zs[-1] + 0.35],
            mode="text",
            text=["♞"],
            textfont=dict(size=42, color="#facc15"),
            name="Cavalo"
        ))

    fig.update_layout(
        title="Arena 3D — AG em execução",
        height=780,
        paper_bgcolor="#020617",
        plot_bgcolor="#020617",
        font=dict(color="#f8fafc"),
        margin=dict(l=0, r=0, t=55, b=0),
        scene=dict(
            bgcolor="#020617",
            xaxis=dict(title="Colunas", range=[0, 8], showbackground=False, color="#e5e7eb"),
            yaxis=dict(title="Linhas", range=[0, 8], showbackground=False, color="#e5e7eb"),
            zaxis=dict(title="Ordem da jogada", showbackground=False, color="#e5e7eb"),
            camera=dict(eye=dict(x=1.55, y=1.55, z=1.15))
        ),
        showlegend=False
    )

    return fig


# ==========================================================
# ESTADO
# ==========================================================
if "resultado_cavalo" not in st.session_state:
    st.session_state["resultado_cavalo"] = None

if "resultados_metodos" not in st.session_state:
    st.session_state["resultados_metodos"] = {
        "Algoritmo Genético": None,
        "Warnsdorff": None,
        "Grafos": None
    }


# ==========================================================
# INTERFACE
# ==========================================================
st.markdown('<div class="game-title">♞ Horse of Chess </div>', unsafe_allow_html=True)
st.markdown(
    '<div class="game-subtitle">Trabalho 07 — Cavalo do Xadrez | AG • Warnsdorff • Grafos</div>',
    unsafe_allow_html=True
)

st.markdown('<div class="panel">', unsafe_allow_html=True)

c1, c2, c3, c4, c5, c6 = st.columns([1, 1, 1.2, 1.2, 1.2, 1.3])

with c1:
    start_col = st.selectbox("Coluna inicial", list("ABCDEFGH"), index=0)

with c2:
    start_row = st.selectbox("Linha inicial", list(range(1, 9)), index=0)

with c3:
    generations = st.number_input(
        "Gerações do AG",
        min_value=5,
        max_value=5000,
        value=500,
        step=5
    )

with c4:
    speed_ms = st.slider(
        "Velocidade da animação",
        min_value=150,
        max_value=1200,
        value=480,
        step=30
    )

with c5:
    tempo_maximo = st.number_input(
        "Tempo máximo por método (s)",
        min_value=1,
        max_value=60,
        value=10,
        step=1
    )

with c6:
    max_iter_grafos = st.number_input(
        "Interações máximas dos Grafos",
        min_value=500,
        max_value=10_000_000,
        value=1_000_000,
        step=1000
    )    

start = (8 - int(start_row), list("ABCDEFGH").index(start_col))

b1, b2, b3, b4, b5 = st.columns(5)

with b1:
    testar_ag = st.button("🧬 AG", use_container_width=True)

with b2:
    testar_warn = st.button("⚡ Warnsdorff", use_container_width=True)

with b3:
    testar_grafos = st.button("🕸️ Grafos", use_container_width=True)

with b4:
    testar_todos = st.button("🎮 Testar todos", use_container_width=True)

with b5:
    resetar = st.button("🔄 Resetar", use_container_width=True)

st.markdown('</div>', unsafe_allow_html=True)


# ==========================================================
# BOXES EXPLICATIVAS
# ==========================================================
box1, box2, box3 = st.columns(3)

with box1:
    st.markdown("""
    <div class="info-card">
        <div class="info-title">🧬 Algoritmo Genético</div>
        <div class="info-text">
        Gera várias soluções possíveis, seleciona as melhores, cruza rotas e aplica mutações.
        As gerações representam ciclos de evolução da população.
        </div>
    </div>
    """, unsafe_allow_html=True)

with box2:
    st.markdown("""
    <div class="info-card">
        <div class="info-title">⚡ Warnsdorff</div>
        <div class="info-text">
        Heurística rápida: o cavalo escolhe a próxima casa com menos movimentos futuros disponíveis.
        Reduz o risco de ficar preso no tabuleiro.
        </div>
    </div>
    """, unsafe_allow_html=True)

with box3:
    st.markdown("""
    <div class="info-card">
        <div class="info-title">🕸️ Grafos + Interações</div>
        <div class="info-text">
        O tabuleiro vira um grafo: casas são nós e movimentos do cavalo são arestas.
        As interações representam tentativas da busca para encontrar uma trajetória válida.
        </div>
    </div>
    """, unsafe_allow_html=True)


# ==========================================================
# EXECUÇÃO
# ==========================================================
if resetar:
    st.session_state["resultado_cavalo"] = None
    st.session_state["resultados_metodos"] = {
        "Algoritmo Genético": None,
        "Warnsdorff": None,
        "Grafos": None
    }
    st.rerun()

if testar_ag:
    resultado = genetic_algorithm(
    start,
    int(generations),
    max_seconds=float(tempo_maximo)
)
    st.session_state["resultado_cavalo"] = resultado
    st.session_state["resultados_metodos"]["Algoritmo Genético"] = resultado

if testar_warn:
    resultado = warnsdorff(
    start,
    max_seconds=float(tempo_maximo)
)
    st.session_state["resultado_cavalo"] = resultado
    st.session_state["resultados_metodos"]["Warnsdorff"] = resultado

if testar_grafos:
    resultado = graph_backtracking(
    start,
    max_seconds=float(tempo_maximo),
    max_iterations=int(max_iter_grafos)
)
    st.session_state["resultado_cavalo"] = resultado
    st.session_state["resultados_metodos"]["Grafos"] = resultado

if testar_todos:
    resultado_ag = genetic_algorithm(
        start,
        int(generations),
        max_seconds=float(tempo_maximo)
    )

    resultado_warn = warnsdorff(
        start,
        max_seconds=float(tempo_maximo)
    )

    resultado_grafos = graph_backtracking(
        start,
        max_seconds=float(tempo_maximo),
        max_iterations=int(max_iter_grafos)
    )

    st.session_state["resultados_metodos"]["Algoritmo Genético"] = resultado_ag
    st.session_state["resultados_metodos"]["Warnsdorff"] = resultado_warn
    st.session_state["resultados_metodos"]["Grafos"] = resultado_grafos

    melhor = max(
        [resultado_ag, resultado_warn, resultado_grafos],
        key=lambda r: len(r.path)
    )

    st.session_state["resultado_cavalo"] = melhor


# ==========================================================
# VISOR DOS MÉTODOS
# ==========================================================
v1, v2, v3 = st.columns(3)


def visor_metodo(nome: str, resultado: Resultado | None):
    if resultado is None:
        casas = "-"
        ger = "-"
        tempo = "-"
        status = "-"
    else:
        casas = len(resultado.path)
        ger = resultado.generations_used
        tempo = f"{resultado.tempo_exec:.3f}s"
        status = "COMPLETO" if len(resultado.path) == 64 else "INCOMPLETO"

    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-value">{casas}</div>
        <div class="kpi-label">{nome} | Casas visitadas</div>
        <div style="height:8px"></div>
        <div class="kpi-value" style="font-size:1.2rem;color:#facc15;">{ger}</div>
        <div class="kpi-label">Gerações / Interações</div>
        <div style="height:8px"></div>
        <div class="kpi-label">Tempo: {tempo} | {status}</div>
    </div>
    """, unsafe_allow_html=True)


with v1:
    visor_metodo("AG", st.session_state["resultados_metodos"]["Algoritmo Genético"])

with v2:
    visor_metodo("Warnsdorff", st.session_state["resultados_metodos"]["Warnsdorff"])

with v3:
    visor_metodo("Grafos", st.session_state["resultados_metodos"]["Grafos"])


# ==========================================================
# 3 TABULEIROS 2D
# ==========================================================
if any(res is not None for res in st.session_state["resultados_metodos"].values()):
    st.markdown("## 🎮 Comparação dos métodos")

    t1, t2, t3 = st.columns(3)

    with t1:
        st.markdown("### 🧬 AG")
        res = st.session_state["resultados_metodos"]["Algoritmo Genético"]
        if res is not None:
            render_game_board(res.path, speed_ms=int(speed_ms), board_size=410, uid="ag")
        else:
            st.info("AG ainda não executado.")

    with t2:
        st.markdown("### ⚡ Warnsdorff")
        res = st.session_state["resultados_metodos"]["Warnsdorff"]
        if res is not None:
            render_game_board(res.path, speed_ms=int(speed_ms), board_size=410, uid="warn")
        else:
            st.info("Warnsdorff ainda não executado.")

    with t3:
        st.markdown("### 🕸️ Grafos")
        res = st.session_state["resultados_metodos"]["Grafos"]
        if res is not None:
            render_game_board(res.path, speed_ms=int(speed_ms), board_size=410, uid="grafos")
        else:
            st.info("Grafos ainda não executado.")


# ==========================================================
# ARENA 3D
# ==========================================================
if st.session_state["resultado_cavalo"] is not None:
    result = st.session_state["resultado_cavalo"]

    st.markdown("## 🧊 Arena 3D — simulação do cavalo")

    if result.method == "Algoritmo Genético" and len(result.path) > 1:
        animacao_3d_ag(result.path, speed=0.12)

    else:
        st.plotly_chart(
            tabuleiro_3d(
                result.path,
                titulo=f"Arena 3D — {result.method} | {len(result.path)} casas visitadas"
            ),
            use_container_width=True
        )

else:
    st.info("Escolha a casa inicial e execute um dos métodos.")