"""Pure SVG rendering for dynamic covers and live status badges (no JS, camo-safe)."""

from dataclasses import dataclass
from typing import Literal
from xml.sax.saxutils import escape

from app.infrastructure.db.probe import DatabaseProbeState

Theme = Literal["dark", "light"]
Lang = Literal["en", "pt-BR", "es"]


@dataclass(frozen=True, slots=True)
class SystemSnapshot:
    """Point-in-time API and PostgreSQL readiness snapshot for SVG rendering."""

    api_ok: bool
    db_ok: bool
    db_state: DatabaseProbeState
    latency_ms: int | None
    api_version: str


@dataclass(frozen=True, slots=True)
class _Palette:
    bg_start: str
    bg_end: str
    card_bg: str
    card_border: str
    inner_bg: str
    inner_border: str
    grid_line: str
    text: str
    muted: str
    faint: str
    violet: str
    violet_soft: str
    sky: str
    ok: str
    warn: str
    err: str
    chip_bg: str
    chip_border: str
    badge_left_bg: str
    badge_right_bg: str
    badge_text: str


@dataclass(frozen=True, slots=True)
class _Copy:
    title: str
    eyebrow: str
    headline_1: str
    headline_2: str
    subtitle: str
    panel_label: str
    probe_label: str
    ledger_label: str
    api_label: str
    db_label: str
    status_online: str
    status_warming: str
    status_degraded: str
    db_reachable: str
    db_warming: str
    db_unavailable: str
    badge_status_left: str
    badge_invariants_left: str
    badge_invariants_right: str
    chips: tuple[str, str, str, str]


_PALETTES: dict[Theme, _Palette] = {
    "dark": _Palette(
        bg_start="#07080d",
        bg_end="#0e111b",
        card_bg="#0d101a",
        card_border="#24293d",
        inner_bg="#131726",
        inner_border="#2b314a",
        grid_line="#1a1f32",
        text="#eceff6",
        muted="#9aa3b8",
        faint="#66708a",
        violet="#8b5cf6",
        violet_soft="#c4b5fd",
        sky="#38bdf8",
        ok="#34d399",
        warn="#fbbf24",
        err="#fb7185",
        chip_bg="#151929",
        chip_border="#2d344e",
        badge_left_bg="#181c2b",
        badge_right_bg="#111421",
        badge_text="#eceff6",
    ),
    "light": _Palette(
        bg_start="#f8fafc",
        bg_end="#eef2ff",
        card_bg="#ffffff",
        card_border="#dbe3f0",
        inner_bg="#f4f6fb",
        inner_border="#d8e0ee",
        grid_line="#e8edf7",
        text="#0f172a",
        muted="#475569",
        faint="#64748b",
        violet="#7c3aed",
        violet_soft="#6d28d9",
        sky="#0284c7",
        ok="#059669",
        warn="#d97706",
        err="#e11d48",
        chip_bg="#f1f5f9",
        chip_border="#cbd5e1",
        badge_left_bg="#334155",
        badge_right_bg="#f1f5f9",
        badge_text="#0f172a",
    ),
}

_COPY: dict[Lang, _Copy] = {
    "en": _Copy(
        title="Ledgerly: Live API and PostgreSQL status cover",
        eyebrow="DOUBLE-ENTRY DIGITAL WALLET",
        headline_1="Every cent accounted for,",
        headline_2="even under pressure.",
        subtitle="FastAPI · PostgreSQL 17 · Nuxt 4 · Single-origin at lab.esdras.tech",
        panel_label="4-RING ARCHITECTURE",
        probe_label="LIVE PROBE",
        ledger_label="DOUBLE-ENTRY",
        api_label="API",
        db_label="Postgres",
        status_online="online",
        status_warming="warming",
        status_degraded="degraded",
        db_reachable="reachable",
        db_warming="cold start",
        db_unavailable="unavailable",
        badge_status_left="API + Postgres",
        badge_invariants_left="ledger",
        badge_invariants_right="int cents · FOR UPDATE · Σ=0",
        chips=("int cents", "FOR UPDATE", "Idempotency-Key", "Clean Arch"),
    ),
    "pt-BR": _Copy(
        title="Ledgerly: Capa dinâmica com status da API e PostgreSQL",
        eyebrow="CARTEIRA DIGITAL EM PARTIDA DOBRADA",
        headline_1="Cada centavo no lugar,",
        headline_2="mesmo sob pressão.",
        subtitle="FastAPI · PostgreSQL 17 · Nuxt 4 · Origem única em lab.esdras.tech",
        panel_label="ARQUITETURA 4 ANÉIS",
        probe_label="SONDA AO VIVO",
        ledger_label="PARTIDA DOBRADA",
        api_label="API",
        db_label="Postgres",
        status_online="no ar",
        status_warming="aquecendo",
        status_degraded="degradada",
        db_reachable="acessível",
        db_warming="cold start",
        db_unavailable="indisponível",
        badge_status_left="API + Postgres",
        badge_invariants_left="razão",
        badge_invariants_right="centavos int · FOR UPDATE · Σ=0",
        chips=("centavos int", "FOR UPDATE", "Idempotency-Key", "Clean Arch"),
    ),
    "es": _Copy(
        title="Ledgerly: Portada dinámica con estado de API y PostgreSQL",
        eyebrow="BILLETERA DIGITAL EN PARTIDA DOBLE",
        headline_1="Cada centavo en su lugar,",
        headline_2="incluso bajo presión.",
        subtitle="FastAPI · PostgreSQL 17 · Nuxt 4 · Origen único en lab.esdras.tech",
        panel_label="ARQUITECTURA 4 ANILLOS",
        probe_label="SONDA EN VIVO",
        ledger_label="PARTIDA DOBLE",
        api_label="API",
        db_label="Postgres",
        status_online="en línea",
        status_warming="iniciando",
        status_degraded="degradada",
        db_reachable="disponible",
        db_warming="cold start",
        db_unavailable="no disponible",
        badge_status_left="API + Postgres",
        badge_invariants_left="libro",
        badge_invariants_right="centavos int · FOR UPDATE · Σ=0",
        chips=("centavos int", "FOR UPDATE", "Idempotency-Key", "Clean Arch"),
    ),
}

_FONT_SANS = "'Geist','Space Grotesk',-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif"
_FONT_MONO = "'JetBrains Mono',ui-monospace,SFMono-Regular,Menlo,monospace"


def normalize_theme(value: str | None) -> Theme:
    """Resolve query theme into a supported Theme value."""
    return "light" if (value or "").strip().lower() == "light" else "dark"


def normalize_lang(value: str | None) -> Lang:
    """Resolve query language into one of the three supported README locales."""
    cleaned = (value or "").strip().lower().replace("_", "-")
    if cleaned.startswith("pt"):
        return "pt-BR"
    if cleaned.startswith("es"):
        return "es"
    return "en"


def _status_meta(snapshot: SystemSnapshot, p: _Palette, c: _Copy) -> tuple[str, str, str]:
    """Return (color, full_label, db_label) from the probe snapshot."""
    if snapshot.api_ok and snapshot.db_ok:
        latency = f" · {snapshot.latency_ms}ms" if snapshot.latency_ms is not None else ""
        return p.ok, f"{c.status_online}{latency}", f"{c.db_reachable}{latency}"
    if snapshot.db_state == "warming":
        return p.warn, c.status_warming, c.db_warming
    return p.err, c.status_degraded, c.db_unavailable


def _estimate_width(text: str, *, px_per_char: float = 6.7, pad: int = 18) -> int:
    return max(36, round(len(text) * px_per_char) + pad)


def _render_chips(chips: tuple[str, str, str, str], p: _Palette) -> str:
    parts: list[str] = []
    x = 64
    for idx, label in enumerate(chips):
        width = _estimate_width(label, px_per_char=7.1, pad=22)
        delay = f"{idx * 120}ms"
        escaped = escape(label)
        parts.append(
            f'<g class="fade-in" style="animation-delay:{delay}">'
            f'<rect x="{x}" y="334" width="{width}" height="32" rx="9" '
            f'fill="{p.chip_bg}" stroke="{p.chip_border}"/>'
            f'<text x="{x + width / 2:.1f}" y="354" text-anchor="middle" '
            f'font-family="{_FONT_MONO}" font-size="11.5" font-weight="600" '
            f'fill="{p.violet_soft}">{escaped}</text></g>'
        )
        x += width + 10
    return "\n  ".join(parts)


def render_cover_svg(snapshot: SystemSnapshot, *, theme: Theme = "dark", lang: Lang = "en") -> str:
    """Render the animated Ledgerly cover SVG with live API + PostgreSQL telemetry."""
    p = _PALETTES[theme]
    c = _COPY[lang]
    status_color, status_label, db_status = _status_meta(snapshot, p, c)
    pill_width = _estimate_width(f"{c.api_label} · {status_label}", px_per_char=6.9, pad=34)
    chips_svg = _render_chips(c.chips, p)
    version_text = escape(f"v{snapshot.api_version}")
    api_state_text = escape(f"{c.api_label}: {c.status_online}")
    db_state_text = escape(f"{c.db_label}: {db_status}")
    pill_text = escape(f"{c.api_label} · {status_label}")
    title_text = escape(c.title)

    return f"""<svg xmlns="http://www.w3.org/2000/svg"
     viewBox="0 0 1200 420"
     width="1200"
     height="420"
     role="img"
     aria-label="{title_text}">
  <title>{title_text}</title>
  <defs>
    <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{p.bg_start}"/>
      <stop offset="100%" stop-color="{p.bg_end}"/>
    </linearGradient>
    <linearGradient id="markGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#a78bfa"/>
      <stop offset="55%" stop-color="#7c3aed"/>
      <stop offset="100%" stop-color="#2563eb"/>
    </linearGradient>
    <radialGradient id="glowViolet" cx="24%" cy="32%" r="48%">
      <stop offset="0%" stop-color="{p.violet}" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="{p.violet}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glowSky" cx="84%" cy="68%" r="44%">
      <stop offset="0%" stop-color="{p.sky}" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="{p.sky}" stop-opacity="0"/>
    </radialGradient>
    <pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse">
      <path d="M 32 0 L 0 0 0 32" fill="none" stroke="{p.grid_line}" stroke-width="1"/>
    </pattern>
  </defs>
  <style>
    @keyframes pulse {{
      0%, 100% {{ opacity: 1; transform: scale(1); }}
      50% {{ opacity: 0.45; transform: scale(0.86); }}
    }}
    @keyframes flow {{
      from {{ stroke-dashoffset: 24; }}
      to {{ stroke-dashoffset: 0; }}
    }}
    @keyframes fadeIn {{
      from {{ opacity: 0; transform: translateY(4px); }}
      to {{ opacity: 1; transform: translateY(0); }}
    }}
    .pulse-dot {{
      transform-box: fill-box;
      transform-origin: center;
      animation: pulse 2.2s ease-in-out infinite;
    }}
    .flow-line {{
      stroke-dasharray: 6 6;
      animation: flow 1.8s linear infinite;
    }}
    .fade-in {{ animation: fadeIn 0.6s ease-out both; }}
    @media (prefers-reduced-motion: reduce) {{
      .pulse-dot, .flow-line, .fade-in {{ animation: none; }}
    }}
  </style>

  <rect width="1200" height="420" rx="24" fill="url(#bgGrad)"/>
  <rect width="1200" height="420" rx="24" fill="url(#grid)" opacity="0.65"/>
  <rect width="1200" height="420" rx="24" fill="url(#glowViolet)"/>
  <rect width="1200" height="420" rx="24" fill="url(#glowSky)"/>
  <rect x="0.5" y="0.5" width="1199" height="419" rx="23.5"
        fill="none" stroke="{p.card_border}" stroke-width="1"/>

  <g transform="translate(64, 48)">
    <rect width="44" height="44" rx="11" fill="url(#markGrad)"/>
    <path d="M14 11v22h16" fill="none" stroke="#fff" stroke-width="3.8"
          stroke-linecap="round" stroke-linejoin="round"/>
    <path d="M21 18h10M21 25.5h6" fill="none" stroke="#fff" stroke-opacity="0.74"
          stroke-width="3.2" stroke-linecap="round"/>
    <text x="58" y="21" font-family="{_FONT_SANS}" font-size="18.5"
          font-weight="700" fill="{p.text}" letter-spacing="-0.3">Ledgerly</text>
    <text x="58" y="39" font-family="{_FONT_MONO}" font-size="11"
          font-weight="600" fill="{p.violet_soft}"
          letter-spacing="0.8">{escape(c.eyebrow)}</text>
  </g>

  <g transform="translate({668 - pill_width}, 54)">
    <rect width="{pill_width}" height="28" rx="14"
          fill="{p.chip_bg}" stroke="{p.chip_border}"/>
    <circle class="pulse-dot" cx="15" cy="14" r="4.5" fill="{status_color}"/>
    <text x="27" y="18" font-family="{_FONT_MONO}" font-size="11.5"
          font-weight="600" fill="{p.text}">{pill_text}</text>
  </g>

  <text x="64" y="176" font-family="{_FONT_SANS}" font-size="44"
        font-weight="700" fill="{p.text}"
        letter-spacing="-0.9">{escape(c.headline_1)}</text>
  <text x="64" y="230" font-family="{_FONT_SANS}" font-size="44"
        font-weight="700" fill="{p.violet_soft}"
        letter-spacing="-0.9">{escape(c.headline_2)}</text>
  <text x="64" y="276" font-family="{_FONT_SANS}" font-size="16"
        font-weight="500" fill="{p.muted}">{escape(c.subtitle)}</text>

  {chips_svg}

  <g transform="translate(696, 48)">
    <rect width="452" height="324" rx="18" fill="{p.card_bg}"
          stroke="{p.card_border}" stroke-width="1.2"/>
    <text x="24" y="36" font-family="{_FONT_MONO}" font-size="11"
          font-weight="700" fill="{p.muted}"
          letter-spacing="1.1">{escape(c.panel_label)}</text>
    <rect x="332" y="18" width="96" height="24" rx="12"
          fill="{p.inner_bg}" stroke="{p.inner_border}"/>
    <circle class="pulse-dot" cx="345" cy="30" r="3.5" fill="{status_color}"/>
    <text x="354" y="34" font-family="{_FONT_MONO}" font-size="10"
          font-weight="600" fill="{p.text}">{escape(c.probe_label)}</text>

    <rect x="24" y="64" width="184" height="50" rx="10"
          fill="{p.inner_bg}" stroke="{p.inner_border}"/>
    <text x="116" y="85" text-anchor="middle" font-family="{_FONT_MONO}"
          font-size="11.5" font-weight="600" fill="{p.sky}">interfaces/http</text>
    <text x="116" y="102" text-anchor="middle" font-family="{_FONT_MONO}"
          font-size="10" fill="{p.faint}">FastAPI · SVG · OpenAPI</text>

    <rect x="244" y="64" width="184" height="50" rx="10"
          fill="{p.inner_bg}" stroke="{p.inner_border}"/>
    <text x="336" y="85" text-anchor="middle" font-family="{_FONT_MONO}"
          font-size="11.5" font-weight="600" fill="{p.sky}">infrastructure</text>
    <text x="336" y="102" text-anchor="middle" font-family="{_FONT_MONO}"
          font-size="10" fill="{p.faint}">SQLAlchemy · NullPool</text>

    <line class="flow-line" x1="116" y1="114" x2="180" y2="144"
          stroke="{p.violet}" stroke-width="1.8"/>
    <line class="flow-line" x1="336" y1="114" x2="272" y2="144"
          stroke="{p.violet}" stroke-width="1.8"/>

    <rect x="64" y="144" width="324" height="50" rx="10"
          fill="{p.inner_bg}" stroke="{p.violet}" stroke-opacity="0.55"/>
    <text x="226" y="165" text-anchor="middle" font-family="{_FONT_MONO}"
          font-size="12" font-weight="700" fill="{p.violet_soft}">application</text>
    <text x="226" y="182" text-anchor="middle" font-family="{_FONT_MONO}"
          font-size="10" fill="{p.muted}">Use cases · UnitOfWork · Idempotency</text>

    <line class="flow-line" x1="226" y1="194" x2="226" y2="220"
          stroke="{p.ok}" stroke-width="1.8"/>

    <rect x="104" y="220" width="244" height="50" rx="10"
          fill="{p.inner_bg}" stroke="{p.ok}" stroke-opacity="0.6"/>
    <text x="226" y="241" text-anchor="middle" font-family="{_FONT_MONO}"
          font-size="12" font-weight="700" fill="{p.ok}">domain</text>
    <text x="226" y="258" text-anchor="middle" font-family="{_FONT_MONO}"
          font-size="10" fill="{p.muted}">Money · Account · Σ postings = 0</text>

    <line x1="24" y1="286" x2="428" y2="286"
          stroke="{p.card_border}" stroke-width="1"/>
    <text x="24" y="308" font-family="{_FONT_MONO}" font-size="10.5"
          font-weight="600" fill="{p.ok}">{api_state_text}</text>
    <text x="150" y="308" font-family="{_FONT_MONO}" font-size="10.5"
          font-weight="600" fill="{status_color}">{db_state_text}</text>
    <text x="428" y="308" text-anchor="end" font-family="{_FONT_MONO}"
          font-size="10.5" font-weight="600" fill="{p.faint}">{version_text}</text>
  </g>
</svg>
"""


def _render_badge_svg(
    left_text: str,
    right_text: str,
    *,
    left_bg: str,
    right_bg: str,
    left_fg: str,
    right_fg: str,
    border: str,
    title: str,
    dot_color: str | None = None,
) -> str:
    left_w = _estimate_width(left_text, px_per_char=6.6, pad=14)
    dot_pad = 12 if dot_color else 0
    right_w = _estimate_width(right_text, px_per_char=6.6, pad=14 + dot_pad)
    total_w = left_w + right_w
    right_text_x = left_w + (18 if dot_color else 7)
    title_text = escape(title)

    dot_markup = ""
    if dot_color:
        dot_markup = (
            f'<circle class="pulse-dot" cx="{left_w + 10}" cy="10" r="3.5" fill="{dot_color}"/>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg"
     width="{total_w}"
     height="20"
     role="img"
     aria-label="{title_text}">
  <title>{title_text}</title>
  <style>
    @keyframes pulse {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.4; }}
    }}
    .pulse-dot {{ animation: pulse 2s ease-in-out infinite; }}
    @media (prefers-reduced-motion: reduce) {{
      .pulse-dot {{ animation: none; }}
    }}
  </style>
  <clipPath id="clip">
    <rect width="{total_w}" height="20" rx="3"/>
  </clipPath>
  <g clip-path="url(#clip)">
    <rect width="{left_w}" height="20" fill="{left_bg}"/>
    <rect x="{left_w}" width="{right_w}" height="20" fill="{right_bg}"/>
  </g>
  <rect x="0.5" y="0.5" width="{total_w - 1}" height="19" rx="2.5"
        fill="none" stroke="{border}"/>
  {dot_markup}
  <text x="{left_w / 2:.1f}" y="13.5" text-anchor="middle"
        font-family="{_FONT_MONO}" font-size="10.5"
        font-weight="600" fill="{left_fg}">{escape(left_text)}</text>
  <text x="{right_text_x}" y="13.5"
        font-family="{_FONT_MONO}" font-size="10.5"
        font-weight="600" fill="{right_fg}">{escape(right_text)}</text>
</svg>
"""


def render_status_badge_svg(
    snapshot: SystemSnapshot, *, theme: Theme = "dark", lang: Lang = "en"
) -> str:
    """Render a compact live status badge showing API + PostgreSQL state."""
    p = _PALETTES[theme]
    c = _COPY[lang]
    status_color, status_label, _ = _status_meta(snapshot, p, c)
    return _render_badge_svg(
        c.badge_status_left,
        status_label,
        left_bg=p.badge_left_bg,
        right_bg=p.badge_right_bg,
        left_fg="#eceff6",
        right_fg=p.badge_text,
        border=p.card_border,
        title=f"{c.badge_status_left}: {status_label}",
        dot_color=status_color,
    )


def render_invariants_badge_svg(
    snapshot: SystemSnapshot, *, theme: Theme = "dark", lang: Lang = "en"
) -> str:
    """Render a compact badge summarizing Ledgerly's core ledger invariants."""
    p = _PALETTES[theme]
    c = _COPY[lang]
    status_color, _, _ = _status_meta(snapshot, p, c)
    return _render_badge_svg(
        c.badge_invariants_left,
        c.badge_invariants_right,
        left_bg=p.violet,
        right_bg=p.badge_right_bg,
        left_fg="#ffffff",
        right_fg=p.badge_text,
        border=p.card_border,
        title=f"{c.badge_invariants_left}: {c.badge_invariants_right}",
        dot_color=status_color,
    )
