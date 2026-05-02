"""California Water Early Warning — Past / Present / Future risk dashboard.

Run:
    streamlit run starter/app.py

What this app does:
1. Fetches a JSON water-data feed from a URL (preset or pasted by the user).
2. Normalizes the columns into canonical signals (snowpack, reservoir, precip,
   temperature, streamflow, groundwater).
3. Tells a three-part story:
     Past    — what's happened (trend charts, data health).
     Present — current state, 0–100 risk score, persona-aware alert + actions.
     Future  — linear projection of each signal + summer outlook tier.
4. Reframes everything for the selected persona (Water Expert / Farmer /
   Concerned Citizen) and language (English / Español).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import requests
import streamlit as st


# ─────────────────────────────────────────────────────────────────────────────
# Page config + theme  (must be first Streamlit calls)
# ─────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="California Water Early Warning",
    page_icon="💧",
    layout="wide",
)

# One small CSS escape hatch: Streamlit's theme system can't render gradients,
# so this is the only place we inject CSS. Keeps the rest of the app pure
# Streamlit primitives.
st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(180deg, #FFFFFF 0%, #E5F1F8 50%, #BFE0F2 100%);
    }
    [data-testid="stSidebar"] {
        background-color: #F4FAFC;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ─────────────────────────────────────────────────────────────────────────────
# Translations — every user-visible string flows through t(key, lang).
# If a key is missing, fall back to English so the UI never shows raw keys.
# ─────────────────────────────────────────────────────────────────────────────
TRANSLATIONS: dict[str, dict[str, str]] = {
    # Hero
    "title":            {"en": "California Water Early Warning",
                         "es": "Alerta Temprana del Agua de California"},
    "tagline":          {"en": "Translates raw water-data feeds into a plain-English risk and action alert — past, present, and future.",
                         "es": "Convierte datos hidrológicos en una alerta clara de riesgo y acción — pasado, presente y futuro."},

    # Tabs
    "tab_past":         {"en": "📜 Past",                     "es": "📜 Pasado"},
    "tab_present":      {"en": "⚡ Present",                  "es": "⚡ Presente"},
    "tab_future":       {"en": "🔮 Future",                   "es": "🔮 Futuro"},

    # Sections
    "section_input":    {"en": "Data Source",                 "es": "Fuente de Datos"},
    "section_raw":      {"en": "Raw Data",                    "es": "Datos Originales"},
    "section_health":   {"en": "Data Health",                 "es": "Salud de los Datos"},
    "section_trends":   {"en": "Recent Trends",               "es": "Tendencias Recientes"},
    "section_signals":  {"en": "Key Water Signals (Now)",     "es": "Señales Clave del Agua (Ahora)"},
    "section_score":    {"en": "Risk Score",                  "es": "Nivel de Riesgo"},
    "section_alert":    {"en": "Water Timing Alert",          "es": "Alerta de Tiempo del Agua"},
    "section_actions":  {"en": "Recommended Actions",         "es": "Acciones Recomendadas"},
    "section_projection":{"en": "Projection (next ~60 days)", "es": "Proyección (próximos ~60 días)"},
    "section_outlook":  {"en": "Summer Outlook",              "es": "Perspectiva de Verano"},
    "section_future":   {"en": "What to Expect",              "es": "Qué Esperar"},

    # Sidebar controls
    "sidebar_controls": {"en": "Controls",                    "es": "Controles"},
    "persona_label":    {"en": "👤 I am a...",                "es": "👤 Soy un/una..."},
    "persona_expert":   {"en": "Water Expert",                "es": "Experto/a en Agua"},
    "persona_farmer":   {"en": "Farmer",                      "es": "Agricultor/a"},
    "persona_citizen":  {"en": "Concerned Citizen",           "es": "Ciudadano/a Preocupado/a"},
    "lang_label":       {"en": "🌐 Language / Idioma",        "es": "🌐 Idioma / Language"},
    "preset_label":     {"en": "Preset",                      "es": "Predefinido"},
    "preset_custom":    {"en": "Custom...",                   "es": "Personalizado..."},
    "url_label":        {"en": "API URL (JSON)",              "es": "URL de la API (JSON)"},
    "fetch_btn":        {"en": "Fetch data",                  "es": "Obtener datos"},

    # Metric labels
    "metric_snowpack":  {"en": "❄️ Snowpack",                 "es": "❄️ Manto de Nieve"},
    "metric_reservoir": {"en": "💧 Reservoir",                "es": "💧 Embalse"},
    "metric_precip":    {"en": "☔ Precipitation",            "es": "☔ Precipitación"},
    "metric_temp":      {"en": "🌡️ Temperature",             "es": "🌡️ Temperatura"},
    "metric_flow":      {"en": "🏞️ Streamflow",              "es": "🏞️ Caudal"},
    "metric_gw":        {"en": "🚰 Groundwater",              "es": "🚰 Agua Subterránea"},

    # Tier labels
    "tier_low":         {"en": "Low",                         "es": "Bajo"},
    "tier_moderate":    {"en": "Moderate",                    "es": "Moderado"},
    "tier_high":        {"en": "High",                        "es": "Alto"},

    # Outlook labels
    "outlook_abundant": {"en": "Abundant",                    "es": "Abundante"},
    "outlook_normal":   {"en": "Normal",                      "es": "Normal"},
    "outlook_tight":    {"en": "Tight",                       "es": "Ajustado"},
    "outlook_severe":   {"en": "Severe shortage risk",        "es": "Riesgo de escasez severa"},

    # Rule labels (used in present alert text)
    "rule_low_snow":    {"en": "Snowpack is below normal.",
                         "es": "El manto de nieve está por debajo de lo normal."},
    "rule_capture":     {"en": "Reservoirs have limited remaining capture space.",
                         "es": "Los embalses tienen poco espacio de captura restante."},
    "rule_warm":        {"en": "Temperatures are above normal.",
                         "es": "Las temperaturas están por encima de lo normal."},
    "rule_flood":       {"en": "Heavy precipitation while reservoirs are near full.",
                         "es": "Lluvia intensa mientras los embalses están casi llenos."},
    "rule_compound":    {"en": "Low snowpack and warm temperatures may reduce summer water availability.",
                         "es": "Poca nieve y calor pueden reducir la disponibilidad de agua en verano."},

    # Data Health labels
    "rows":             {"en": "Rows",                        "es": "Filas"},
    "columns":          {"en": "Columns",                     "es": "Columnas"},
    "missing":          {"en": "Missing values",              "es": "Valores faltantes"},
    "latest":           {"en": "Latest timestamp",            "es": "Última marca"},

    # Misc
    "score_of_100":     {"en": "Risk score (0–100)",          "es": "Puntaje de riesgo (0–100)"},
    "how_it_works":     {"en": "How this works",              "es": "Cómo funciona"},
    "no_data":          {"en": "No data loaded yet. Pick a preset or paste a URL in the sidebar, then click Fetch data.",
                         "es": "Aún no se han cargado datos. Elija un predefinido o pegue una URL en la barra lateral y haga clic en Obtener datos."},
    "no_trend":         {"en": "Not enough rows to chart trends.",
                         "es": "No hay suficientes filas para graficar tendencias."},
    "no_projection":    {"en": "Not enough history to project forward — need at least 5 timestamped rows.",
                         "es": "No hay suficiente historia para proyectar — se necesitan al menos 5 filas con fecha."},
    "trend_falling":    {"en": "trending down",               "es": "tendencia a la baja"},
    "trend_rising":     {"en": "trending up",                 "es": "tendencia al alza"},
    "trend_flat":       {"en": "stable",                      "es": "estable"},
    "vs_normal":        {"en": "vs normal",                   "es": "vs normal"},
    "err_fetch":        {"en": "Could not fetch URL — check it and try again.",
                         "es": "No se pudo obtener la URL — verifíquela e intente de nuevo."},
    "err_parse":        {"en": "Could not parse the response.",
                         "es": "No se pudo procesar la respuesta."},
    "projected":        {"en": "projected",                   "es": "proyectado"},
    "history":          {"en": "history",                     "es": "historial"},
}


def t(key: str, lang: str) -> str:
    """Look up a translated string. Falls back to English, then to the key itself."""
    entry = TRANSLATIONS.get(key)
    if not entry:
        return key
    return entry.get(lang) or entry.get("en") or key


# ─────────────────────────────────────────────────────────────────────────────
# Persona-aware framing — present alert, present actions, future outlook.
#   tier / outlook → persona → lang → string (or list of strings)
# ─────────────────────────────────────────────────────────────────────────────
ALERT_FRAMING = {
    "low": {
        "expert":  {"en": "Conditions are within seasonal norms. Routine monitoring sufficient.",
                    "es": "Las condiciones están dentro de las normas estacionales. El monitoreo de rutina es suficiente."},
        "farmer":  {"en": "Water signals look healthy right now. No action needed beyond your normal routine.",
                    "es": "Las señales del agua se ven bien ahora. No se requiere acción más allá de su rutina normal."},
        "citizen": {"en": "Water conditions look normal right now. No special action needed.",
                    "es": "Las condiciones del agua se ven normales ahora. No se necesita acción especial."},
    },
    "moderate": {
        "expert":  {"en": "Mixed signals — one or more indicators outside seasonal range. Monitor runoff timing and reservoir release schedules.",
                    "es": "Señales mixtas — uno o más indicadores fuera del rango estacional. Vigile el deshielo y los calendarios de liberación de embalses."},
        "farmer":  {"en": "Some water signals are off-normal. Plan ahead — irrigation timing may need to shift this season.",
                    "es": "Algunas señales del agua están fuera de lo normal. Planifique con anticipación — el riego podría necesitar ajustes esta temporada."},
        "citizen": {"en": "Water conditions are slightly unusual. Be mindful of water use and watch local notices.",
                    "es": "Las condiciones del agua son un poco inusuales. Tenga en cuenta el uso del agua y revise los avisos locales."},
    },
    "high": {
        "expert":  {"en": "Compound risk detected — multiple indicators outside seasonal norms. Coordinate with reservoir release schedules and SGMA recharge windows; advance summer-shortage planning.",
                    "es": "Riesgo compuesto detectado — múltiples indicadores fuera de la norma estacional. Coordine con los calendarios de liberación de embalses y las ventanas de recarga SGMA; avance la planificación para escasez en verano."},
        "farmer":  {"en": "Multiple warning signs — water that should arrive in summer may come too early. Plan for a tighter irrigation season and top off groundwater while runoff is available.",
                    "es": "Múltiples señales de alerta — el agua que debería llegar en verano puede venir demasiado pronto. Planifique una temporada de riego más ajustada y recargue el agua subterránea mientras haya escurrimiento."},
        "citizen": {"en": "Conditions point to possible water shortages later this summer. Conserve water now and follow local advisories.",
                    "es": "Las condiciones indican posibles escaseces de agua más adelante este verano. Ahorre agua ahora y siga los avisos locales."},
    },
}

ACTIONS = {
    "low": {
        "expert":  {"en": ["Continue routine monitoring of CDEC stations.", "Track snow telemetry on the standard cadence.", "No release-schedule changes recommended."],
                    "es": ["Continuar el monitoreo rutinario de estaciones CDEC.", "Seguir la telemetría de nieve con cadencia estándar.", "No se recomiendan cambios en los calendarios de liberación."]},
        "farmer":  {"en": ["Stay on your normal irrigation schedule.", "Check snow telemetry monthly.", "No special groundwater action needed."],
                    "es": ["Mantener su calendario de riego normal.", "Revisar la telemetría de nieve mensualmente.", "No se necesita acción especial sobre el agua subterránea."]},
        "citizen": {"en": ["Continue normal water use.", "No conservation alert in effect.", "Stay aware of seasonal updates."],
                    "es": ["Continuar el uso normal del agua.", "No hay alerta de conservación vigente.", "Manténgase al tanto de las actualizaciones estacionales."]},
    },
    "moderate": {
        "expert":  {"en": ["Track FNF (full natural flow) timing closely.", "Review storage release schedules.", "Confirm recharge basin readiness."],
                    "es": ["Seguir de cerca el tiempo del FNF (flujo natural completo).", "Revisar los calendarios de liberación de almacenamiento.", "Confirmar la preparación de las cuencas de recarga."]},
        "farmer":  {"en": ["Watch snowmelt timing — runoff may shift earlier.", "Consider an early groundwater top-off.", "Confirm reservoir capacity with your district."],
                    "es": ["Vigilar el deshielo — el escurrimiento puede adelantarse.", "Considerar una recarga temprana de agua subterránea.", "Confirmar la capacidad del embalse con su distrito."]},
        "citizen": {"en": ["Be mindful of indoor and outdoor water use.", "Check local district notices weekly.", "Fix small leaks promptly."],
                    "es": ["Tener en cuenta el uso del agua interior y exterior.", "Revisar los avisos del distrito local semanalmente.", "Reparar fugas pequeñas con prontitud."]},
    },
    "high": {
        "expert":  {"en": ["Prioritize groundwater recharge windows now.", "Coordinate flood-control releases with downstream operators.", "Begin summer-shortage planning and stakeholder briefings."],
                    "es": ["Priorizar ventanas de recarga de agua subterránea ahora.", "Coordinar liberaciones de control de inundaciones con operadores aguas abajo.", "Iniciar la planificación para escasez en verano e informar a las partes interesadas."]},
        "farmer":  {"en": ["Top off groundwater while runoff is available.", "Plan for a tighter irrigation season — consider planting decisions.", "Coordinate early with your water district."],
                    "es": ["Recargar el agua subterránea mientras haya escurrimiento.", "Planificar una temporada de riego más ajustada — considere decisiones de siembra.", "Coordinar con anticipación con su distrito de agua."]},
        "citizen": {"en": ["Conserve water now (shorter showers, fix leaks).", "Follow local advisories closely.", "Prepare for possible summer water restrictions."],
                    "es": ["Ahorrar agua ahora (duchas más cortas, reparar fugas).", "Seguir de cerca los avisos locales.", "Prepararse para posibles restricciones de agua en verano."]},
    },
}

FUTURE_FRAMING = {
    "abundant": {
        "expert":  {"en": "Projections show signals trending favorably toward summer. Storage carryover should remain healthy if release schedules hold.",
                    "es": "Las proyecciones muestran señales que tienden favorablemente hacia el verano. El almacenamiento debería mantenerse saludable si se mantienen los calendarios de liberación."},
        "farmer":  {"en": "Looking ahead, summer water supply should be in good shape. Plan for a normal-to-strong irrigation season.",
                    "es": "Mirando hacia adelante, el suministro de agua para el verano debería estar en buena forma. Planifique una temporada de riego normal o fuerte."},
        "citizen": {"en": "If trends continue, summer should have plenty of water. No restrictions are expected.",
                    "es": "Si las tendencias continúan, el verano debería tener suficiente agua. No se esperan restricciones."},
    },
    "normal": {
        "expert":  {"en": "Forward projection is broadly within seasonal norms. Maintain standard monitoring cadence and release planning.",
                    "es": "La proyección hacia adelante está en general dentro de las normas estacionales. Mantenga la cadencia de monitoreo estándar y la planificación de liberaciones."},
        "farmer":  {"en": "Summer outlook looks roughly average. Continue planning for a typical irrigation season but stay alert to weekly updates.",
                    "es": "La perspectiva de verano se ve más o menos promedio. Continúe planificando una temporada de riego típica pero esté atento a las actualizaciones semanales."},
        "citizen": {"en": "Looking ahead, summer water should be roughly normal. No major changes to expect right now.",
                    "es": "Mirando hacia adelante, el agua del verano debería ser más o menos normal. No se esperan grandes cambios por ahora."},
    },
    "tight": {
        "expert":  {"en": "Trajectory points to constrained summer supply. Recommend advancing recharge operations and tightening allocation modeling.",
                    "es": "La trayectoria apunta a un suministro de verano limitado. Se recomienda avanzar las operaciones de recarga y ajustar el modelado de asignación."},
        "farmer":  {"en": "Looking ahead, summer water will likely be tight. Consider crop choices, irrigation efficiency upgrades, and groundwater backup now.",
                    "es": "Mirando hacia adelante, el agua del verano probablemente será limitada. Considere la elección de cultivos, mejoras de eficiencia de riego y respaldo de agua subterránea ahora."},
        "citizen": {"en": "Summer water may be limited. Building water-saving habits now will help if restrictions come later.",
                    "es": "El agua del verano puede ser limitada. Crear hábitos de ahorro de agua ahora ayudará si las restricciones llegan más tarde."},
    },
    "severe": {
        "expert":  {"en": "Compound trajectory indicates severe summer-shortage risk. Initiate emergency-coordination protocols and stakeholder briefings.",
                    "es": "La trayectoria compuesta indica un riesgo severo de escasez en verano. Inicie protocolos de coordinación de emergencia e informes a partes interesadas."},
        "farmer":  {"en": "Outlook points to severe summer shortage. Coordinate immediately with your district; consider fallowing or shifting crop plans.",
                    "es": "La perspectiva apunta a una escasez severa en verano. Coordine de inmediato con su distrito; considere dejar tierras en barbecho o cambiar los planes de cultivos."},
        "citizen": {"en": "Summer water shortages look likely. Conserve aggressively now and prepare for possible local restrictions.",
                    "es": "Las escaseces de agua en verano parecen probables. Ahorre agresivamente ahora y prepárese para posibles restricciones locales."},
    },
}


# ─────────────────────────────────────────────────────────────────────────────
# Column normalization — map common variants to canonical signal names.
# Lowercase + strip before matching. Non-matching columns stay as-is.
# ─────────────────────────────────────────────────────────────────────────────
ALIASES: dict[str, list[str]] = {
    "snowpack_pct":     ["snowpack_pct", "snow_pct", "snowpack", "swe_pct", "snow_water_equivalent_pct"],
    "reservoir_pct":    ["reservoir_pct", "reservoir", "storage_pct", "pct_full", "capacity_pct", "reservoir_pct_full"],
    "precipitation":    ["precipitation", "precip", "rain", "precip_in", "precip_inches", "precip_pct"],
    "temperature":      ["temperature", "temp", "temp_f", "temp_c", "air_temp"],
    "streamflow":       ["streamflow", "flow", "discharge", "cfs"],
    "groundwater_level":["groundwater_level", "gw_level", "water_level", "groundwater"],
}

# "Normal" baselines used to compute the delta arrows on metric cards.
# These are reasonable rule-of-thumb values for California, not site-calibrated.
# Precipitation here is treated as % of normal (the hackathon API uses % too);
# if you ever swap in a feed reporting inches, set NORMALS["precipitation"] to
# a typical inches value and tweak UNITS / score() accordingly.
NORMALS = {
    "snowpack_pct":     100.0,  # % of normal SWE — 100 means at-normal
    "reservoir_pct":    70.0,   # % full — typical late-spring storage target
    "precipitation":    100.0,  # % of normal precipitation (100 = at-normal)
    "temperature":      65.0,   # °F   — typical seasonal temperature
    "streamflow":       1000.0, # cfs  — placeholder; varies wildly by river
    "groundwater_level":50.0,   # ft   — placeholder depth
}

UNITS = {
    "snowpack_pct":     "%",
    "reservoir_pct":    "%",
    "precipitation":    "%",
    "temperature":      "°F",
    "streamflow":       " cfs",
    "groundwater_level":" ft",
}

METRIC_KEYS = {
    "snowpack_pct":     "metric_snowpack",
    "reservoir_pct":    "metric_reservoir",
    "precipitation":    "metric_precip",
    "temperature":      "metric_temp",
    "streamflow":       "metric_flow",
    "groundwater_level":"metric_gw",
}


# ─────────────────────────────────────────────────────────────────────────────
# Helpers — data loading, parsing, scoring
# ─────────────────────────────────────────────────────────────────────────────
def load_presets(path: str = "starter/presets.json") -> list[dict]:
    """Load preset URLs from JSON. Returns [] if file is missing or malformed."""
    p = Path(path)
    if not p.exists():
        return []
    try:
        data = json.loads(p.read_text())
        return data.get("presets", []) or []
    except Exception:
        return []


@st.cache_data(show_spinner=False, ttl=300)
def fetch(url: str) -> dict | list:
    """GET the URL, parse JSON. Cached for 5 min so repeated reruns don't hammer the API."""
    # Strip an accidental "GET " / "POST " HTTP-method prefix that users sometimes
    # paste in from curl-style examples.
    cleaned = url.strip()
    for prefix in ("GET ", "POST ", "get ", "post "):
        if cleaned.startswith(prefix):
            cleaned = cleaned[len(prefix):].strip()
            break
    resp = requests.get(cleaned, timeout=10)
    resp.raise_for_status()
    return resp.json()


def to_df(payload) -> pd.DataFrame:
    """Best-effort conversion of arbitrary JSON shapes to a DataFrame.
    Tries: list → {data:[]} → {results:[]} → pd.json_normalize fallback.
    """
    if isinstance(payload, list):
        return pd.DataFrame(payload)
    if isinstance(payload, dict):
        for key in ("data", "results", "items", "records"):
            if key in payload and isinstance(payload[key], list):
                return pd.DataFrame(payload[key])
        # Last resort: flatten the whole thing.
        return pd.json_normalize(payload)
    raise ValueError("Unsupported JSON shape — expected list or dict.")


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Rename columns to canonical signal names where they match a known alias."""
    if df.empty:
        return df
    rename = {}
    seen_canonicals: set[str] = set()
    for col in df.columns:
        key = str(col).strip().lower()
        for canonical, aliases in ALIASES.items():
            if canonical in seen_canonicals:
                continue
            if key in aliases:
                rename[col] = canonical
                seen_canonicals.add(canonical)
                break
    if rename:
        df = df.rename(columns=rename)
    return df


def detect_date_column(df: pd.DataFrame) -> str | None:
    """Find a column that looks like a timestamp."""
    for col in df.columns:
        if str(col).lower() in ("date", "timestamp", "time", "datetime", "obs_date"):
            try:
                df[col] = pd.to_datetime(df[col], errors="coerce")
                if df[col].notna().any():
                    return col
            except Exception:
                continue
    return None


def latest_signals(df: pd.DataFrame) -> dict[str, float | None]:
    """For each canonical signal present in df, return the most recent numeric value."""
    out: dict[str, float | None] = {}
    if df.empty:
        return out
    date_col = detect_date_column(df)
    work = df.sort_values(date_col) if date_col else df
    for canonical in ALIASES:
        if canonical in work.columns:
            series = pd.to_numeric(work[canonical], errors="coerce").dropna()
            out[canonical] = float(series.iloc[-1]) if len(series) else None
    return out


def score(signals: dict[str, float | None]) -> tuple[int, list[str]]:
    """Apply transparent rule-based scoring. Returns (0–100, list of fired rule keys)."""
    fired: list[str] = []
    total = 0

    snow = signals.get("snowpack_pct")
    res = signals.get("reservoir_pct")
    temp = signals.get("temperature")
    precip = signals.get("precipitation")

    if snow is not None and snow < 70:
        total += 20
        fired.append("rule_low_snow")
    if res is not None and res > 85:
        total += 20
        fired.append("rule_capture")
    if temp is not None and temp > 70:
        total += 15
        fired.append("rule_warm")
    # Precipitation is % of normal here. >110% = wetter than typical; combined
    # with a near-full reservoir, that's a flood / forced-release risk.
    if precip is not None and res is not None and precip > 110 and res > 85:
        total += 20
        fired.append("rule_flood")
    if snow is not None and temp is not None and snow < 70 and temp > 70:
        total += 25
        fired.append("rule_compound")

    return min(total, 100), fired


def tier_for(s: int) -> tuple[str, callable]:
    """Bucket score into low/moderate/high and pick the matching alert renderer."""
    if s < 34:
        return "low", st.success
    if s <= 66:
        return "moderate", st.warning
    return "high", st.error


def alert_text(tier: str, persona: str, lang: str, fired: list[str]) -> str:
    """Persona-aware framing + the fired rule labels for the present-state alert."""
    framing = ALERT_FRAMING[tier][persona][lang]
    if not fired:
        return framing
    rules_text = " ".join(t(r, lang) for r in fired)
    return f"{framing} {rules_text}"


def actions_for(tier: str, persona: str, lang: str) -> list[str]:
    return ACTIONS[tier][persona][lang]


def trend_slope(series: pd.Series, n: int = 30) -> float:
    """Linear slope (units per row) over the last n points. 0 if not enough data."""
    s = pd.to_numeric(series, errors="coerce").dropna()
    if len(s) < 2:
        return 0.0
    s = s.tail(n)
    x = np.arange(len(s))
    slope, _ = np.polyfit(x, s.values, 1)
    return float(slope)


def project_value(series: pd.Series, days_ahead: int = 60) -> float | None:
    """Linear projection of a numeric series `days_ahead` steps forward."""
    s = pd.to_numeric(series, errors="coerce").dropna()
    if len(s) < 2:
        return None
    slope = trend_slope(s)
    return float(s.iloc[-1] + slope * days_ahead)


def summer_outlook(projected: dict[str, float | None]) -> str:
    """Pick an outlook tier based on projected snowpack/reservoir/temp.
    Returns one of: 'abundant', 'normal', 'tight', 'severe'.
    """
    p_snow = projected.get("snowpack_pct")
    p_res = projected.get("reservoir_pct")
    p_temp = projected.get("temperature")

    # Severe: projected snowpack very low + (warm temps OR very low reservoir).
    # Without temperature data, fall back to snowpack-and-reservoir-only check.
    if p_snow is not None and p_snow < 40:
        if (p_temp is not None and p_temp > 75) or (p_res is not None and p_res < 40):
            return "severe"
    # Tight: projected snowpack low, OR warm temps + low reservoir.
    if (p_snow is not None and p_snow < 60) or \
       (p_temp is not None and p_res is not None and p_temp > 75 and p_res < 50):
        return "tight"
    # Abundant: projected snowpack high AND reservoir healthy
    if p_snow is not None and p_snow > 90 and (p_res is None or p_res > 60):
        return "abundant"
    return "normal"


def trend_word(slope: float, lang: str) -> str:
    """Short descriptor of trend direction for use in summary sentences."""
    if abs(slope) < 0.05:
        return t("trend_flat", lang)
    return t("trend_falling", lang) if slope < 0 else t("trend_rising", lang)


# ─────────────────────────────────────────────────────────────────────────────
# Sidebar — language, persona, data source
# ─────────────────────────────────────────────────────────────────────────────
# Language first, so all subsequent labels render in the chosen language.
with st.sidebar:
    # Language label is bilingual on first render (no lang chosen yet).
    lang_choice = st.radio(
        "🌐 Language / Idioma",
        options=["English", "Español"],
        horizontal=True,
        key="lang",
    )
lang = "es" if lang_choice == "Español" else "en"

PERSONA_OPTS = [
    ("expert",  t("persona_expert",  lang)),
    ("farmer",  t("persona_farmer",  lang)),
    ("citizen", t("persona_citizen", lang)),
]

with st.sidebar:
    st.header(t("sidebar_controls", lang))

    persona_label = st.radio(
        t("persona_label", lang),
        options=[label for _, label in PERSONA_OPTS],
        key="persona",
    )
    persona = next(key for key, label in PERSONA_OPTS if label == persona_label)

    st.divider()
    st.subheader(t("section_input", lang))

    presets = load_presets("starter/presets.json")
    preset_names = [p["name"] for p in presets] + [t("preset_custom", lang)]
    chosen = st.selectbox(t("preset_label", lang), options=preset_names)
    default_url = ""
    if chosen != t("preset_custom", lang):
        default_url = next(p["url"] for p in presets if p["name"] == chosen)

    url = st.text_input(t("url_label", lang), value=default_url)
    fetch_clicked = st.button(t("fetch_btn", lang), type="primary", use_container_width=True)


# ─────────────────────────────────────────────────────────────────────────────
# Hero header — small SVG water drop "drying out" on the left, title on right.
# The drop fades from solid water-blue at the bottom to transparent at the top,
# with a few evaporation droplets above, evoking the water-shortage theme.
# ─────────────────────────────────────────────────────────────────────────────
DROP_SVG = """
<svg width="72" height="96" viewBox="0 0 64 80" xmlns="http://www.w3.org/2000/svg" aria-label="water drop">
  <defs>
    <linearGradient id="waterGrad" x1="0" y1="1" x2="0" y2="0">
      <stop offset="0%"  stop-color="#1E6FA8" stop-opacity="1"/>
      <stop offset="55%" stop-color="#3FB6E1" stop-opacity="0.85"/>
      <stop offset="100%" stop-color="#BFE0F2" stop-opacity="0.15"/>
    </linearGradient>
  </defs>
  <circle cx="44" cy="6"  r="1.5" fill="#1E6FA8" opacity="0.35"/>
  <circle cx="22" cy="10" r="1.2" fill="#1E6FA8" opacity="0.45"/>
  <circle cx="34" cy="14" r="1.0" fill="#1E6FA8" opacity="0.55"/>
  <path d="M32 22 C 22 38, 14 50, 14 60 a 18 18 0 0 0 36 0 C 50 50, 42 38, 32 22 Z"
        fill="url(#waterGrad)" stroke="#1E6FA8" stroke-width="1.5" opacity="0.95"/>
</svg>
"""

icon_col, title_col = st.columns([1, 9])
with icon_col:
    st.markdown(DROP_SVG, unsafe_allow_html=True)
with title_col:
    st.title(t("title", lang))
    st.caption(t("tagline", lang))
st.divider()


# ─────────────────────────────────────────────────────────────────────────────
# Fetch + parse data (cached). On first load, prompt user to fetch.
# ─────────────────────────────────────────────────────────────────────────────
df = pd.DataFrame()
payload = None
fetch_error = None

# Persist the last-fetched data across reruns so toggling persona/language
# doesn't require re-fetching.
if "df" not in st.session_state:
    st.session_state.df = pd.DataFrame()
    st.session_state.payload = None

if fetch_clicked and url:
    try:
        payload = fetch(url)
        df = to_df(payload)
        df = normalize_columns(df)
        st.session_state.df = df
        st.session_state.payload = payload
    except requests.RequestException:
        fetch_error = t("err_fetch", lang)
    except Exception:
        fetch_error = t("err_parse", lang)
else:
    df = st.session_state.df
    payload = st.session_state.payload

if fetch_error:
    st.error(fetch_error)

if df.empty:
    st.info(t("no_data", lang))
    st.stop()


# Compute everything used across tabs once.
date_col = detect_date_column(df)
df_sorted = df.sort_values(date_col) if date_col else df
signals = latest_signals(df)
risk_score, fired = score(signals)
tier, alert_render = tier_for(risk_score)

# Project each signal 60 days forward via linear extrapolation.
projected: dict[str, float | None] = {}
slopes: dict[str, float] = {}
for canonical in ALIASES:
    if canonical in df_sorted.columns:
        series = pd.to_numeric(df_sorted[canonical], errors="coerce").dropna()
        if len(series) >= 2:
            slopes[canonical] = trend_slope(series)
            projected[canonical] = project_value(series, days_ahead=60)

outlook = summer_outlook(signals, projected)


# ─────────────────────────────────────────────────────────────────────────────
# Tabs: Past / Present / Future
# ─────────────────────────────────────────────────────────────────────────────
tab_past, tab_present, tab_future = st.tabs(
    [t("tab_past", lang), t("tab_present", lang), t("tab_future", lang)]
)


# ── PAST ────────────────────────────────────────────────────────────────────
with tab_past:
    st.subheader(t("section_health", lang))
    h1, h2, h3, h4 = st.columns(4)
    h1.metric(t("rows", lang), f"{len(df):,}")
    h2.metric(t("columns", lang), f"{df.shape[1]}")
    h3.metric(t("missing", lang), f"{int(df.isna().sum().sum()):,}")
    if date_col:
        latest_ts = pd.to_datetime(df[date_col], errors="coerce").max()
        h4.metric(t("latest", lang), latest_ts.strftime("%Y-%m-%d") if pd.notna(latest_ts) else "—")
    else:
        h4.metric(t("latest", lang), "—")

    st.caption(", ".join(str(c) for c in df.columns))
    st.divider()

    st.subheader(t("section_trends", lang))
    if date_col and len(df_sorted) >= 2:
        # Build trend summary lines + line charts per available signal.
        trend_lines: list[str] = []
        for canonical in ALIASES:
            if canonical not in df_sorted.columns:
                continue
            series = pd.to_numeric(df_sorted[canonical], errors="coerce").dropna()
            if len(series) < 2:
                continue
            slope = slopes.get(canonical, 0.0)
            label = t(METRIC_KEYS[canonical], lang)
            unit = UNITS[canonical]
            first_v, last_v = series.iloc[0], series.iloc[-1]
            trend_lines.append(
                f"- **{label}**: {first_v:.1f}{unit} → {last_v:.1f}{unit} "
                f"({trend_word(slope, lang)})"
            )
        if trend_lines:
            st.markdown("\n".join(trend_lines))
            chart_cols = [c for c in ALIASES if c in df_sorted.columns]
            chart_df = df_sorted.set_index(date_col)[chart_cols]
            st.line_chart(chart_df)
        else:
            st.info(t("no_trend", lang))
    else:
        st.info(t("no_trend", lang))

    st.divider()
    st.subheader(t("section_raw", lang))
    raw_tab1, raw_tab2 = st.tabs(["📋 Table", "🧾 JSON"])
    with raw_tab1:
        st.dataframe(df, use_container_width=True, hide_index=True)
    with raw_tab2:
        if payload is not None:
            st.json(payload, expanded=False)


# ── PRESENT ─────────────────────────────────────────────────────────────────
with tab_present:
    st.subheader(t("section_signals", lang))

    # Build the signal cards dynamically — only render signals we actually have.
    available = [k for k in ALIASES if signals.get(k) is not None]
    if available:
        cols = st.columns(min(len(available), 4))
        for i, key in enumerate(available):
            with cols[i % len(cols)]:
                val = signals[key]
                normal = NORMALS[key]
                unit = UNITS[key]
                # "Inverse" delta_color so red means "worse than normal" for
                # signals where lower is bad (snowpack, reservoir-too-full is
                # also tracked but we leave it as default; precip/temp default).
                if key == "snowpack_pct":
                    delta_color = "normal"  # higher is better
                elif key == "reservoir_pct":
                    delta_color = "off"  # both directions are nuanced — neutral
                else:
                    delta_color = "off"
                delta = f"{val - normal:+.1f}{unit} {t('vs_normal', lang)}"
                st.metric(
                    label=t(METRIC_KEYS[key], lang),
                    value=f"{val:.1f}{unit}",
                    delta=delta,
                    delta_color=delta_color,
                )
    st.divider()

    # Risk score + tier + progress bar
    st.subheader(t("section_score", lang))
    sc1, sc2 = st.columns([1, 2])
    sc1.metric(t("score_of_100", lang), f"{risk_score} / 100")
    sc2.progress(risk_score / 100)
    st.write(f"**{t('tier_' + tier, lang)}**")
    st.divider()

    # Persona-aware alert paragraph
    st.subheader(t("section_alert", lang))
    alert_render(alert_text(tier, persona, lang, fired))
    st.divider()

    # Persona-aware action bullets
    st.subheader(t("section_actions", lang))
    for action in actions_for(tier, persona, lang):
        st.markdown(f"- {action}")


# ── FUTURE ──────────────────────────────────────────────────────────────────
with tab_future:
    st.subheader(t("section_projection", lang))

    if date_col and projected:
        # Build a combined "history + projection" dataframe and chart it.
        # Solid line for history, gap, then projected endpoint extended.
        last_date = pd.to_datetime(df_sorted[date_col]).max()
        future_dates = pd.date_range(
            start=last_date, periods=61, freq="D"
        )[1:]  # next 60 days

        chart_data = {}
        for canonical, p_val in projected.items():
            if p_val is None:
                continue
            historical = pd.to_numeric(df_sorted[canonical], errors="coerce")
            history_idx = pd.to_datetime(df_sorted[date_col])
            slope = slopes[canonical]
            # Build the projected portion as a linear extension from the last value.
            last_v = historical.dropna().iloc[-1]
            future_vals = [last_v + slope * (i + 1) for i in range(60)]

            label = t(METRIC_KEYS[canonical], lang)
            chart_data[f"{label} ({t('history', lang)})"] = pd.Series(
                historical.values, index=history_idx
            )
            chart_data[f"{label} ({t('projected', lang)})"] = pd.Series(
                future_vals, index=future_dates
            )

        if chart_data:
            chart_df = pd.DataFrame(chart_data).sort_index()
            st.line_chart(chart_df)
        else:
            st.info(t("no_projection", lang))
    else:
        st.info(t("no_projection", lang))

    st.divider()

    # Summer outlook tag
    st.subheader(t("section_outlook", lang))
    outlook_label = t(f"outlook_{outlook}", lang)
    if outlook == "abundant":
        st.success(f"**{outlook_label}**")
    elif outlook == "normal":
        st.info(f"**{outlook_label}**")
    elif outlook == "tight":
        st.warning(f"**{outlook_label}**")
    else:  # severe
        st.error(f"**{outlook_label}**")

    # Show projected values per signal so the outlook is auditable.
    if projected:
        proj_cols = st.columns(min(len(projected), 4))
        i = 0
        for canonical, p_val in projected.items():
            if p_val is None:
                continue
            with proj_cols[i % len(proj_cols)]:
                label = t(METRIC_KEYS[canonical], lang)
                unit = UNITS[canonical]
                current = signals.get(canonical)
                delta = f"{p_val - current:+.1f}{unit}" if current is not None else None
                st.metric(label, f"{p_val:.1f}{unit}", delta=delta, delta_color="off")
                i += 1

    st.divider()

    # Persona-aware future narrative
    st.subheader(t("section_future", lang))
    framing = FUTURE_FRAMING[outlook][persona][lang]
    if outlook == "abundant":
        st.success(framing)
    elif outlook == "normal":
        st.info(framing)
    elif outlook == "tight":
        st.warning(framing)
    else:
        st.error(framing)


# ─────────────────────────────────────────────────────────────────────────────
# How this works (transparent methodology, same in all personas)
# ─────────────────────────────────────────────────────────────────────────────
with st.expander(t("how_it_works", lang)):
    if lang == "es":
        st.markdown(
            """
            **Lógica de puntaje (basada en reglas):**
            - Manto de nieve < 70% → +20
            - Embalse > 85% → +20
            - Temperatura > 70°F → +15
            - Lluvia > 2 in **y** embalse > 85% → +20
            - Manto de nieve < 70% **y** temperatura > 70°F → +25 (compuesto)

            **Niveles:** <34 Bajo · 34–66 Moderado · >66 Alto

            **Proyección:** extrapolación lineal del pendiente de los últimos 30 puntos,
            extendida 60 días hacia adelante. La perspectiva de verano se calcula a
            partir del manto de nieve, embalse y temperatura proyectados.

            **Limitaciones:** modelo basado en reglas, no aprendizaje automático;
            umbrales son valores predeterminados razonables, no calibrados al sitio.
            """
        )
    else:
        st.markdown(
            """
            **Scoring (rule-based):**
            - Snowpack < 70% → +20
            - Reservoir > 85% → +20
            - Temperature > 70°F → +15
            - Precipitation > 2 in **and** reservoir > 85% → +20
            - Snowpack < 70% **and** temperature > 70°F → +25 (compound)

            **Tiers:** <34 Low · 34–66 Moderate · >66 High

            **Projection:** linear extrapolation from the slope of the last
            30 data points, extended 60 days forward. The summer outlook is
            derived from projected snowpack, reservoir, and temperature.

            **Limitations:** rule-based, not machine learning; thresholds are
            reasonable defaults, not site-calibrated.
            """
        )
