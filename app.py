"""
Bloom — Period & Wellness Tracker
Shiny for Python App

Run:
shiny run app.py --port 8031
"""

from shiny import App, ui, render, reactive
from shinywidgets import output_widget, render_widget
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


# ── DATA ─────────────────────────────────────────────────────
df = pd.read_csv("period_wellness_data.csv")
df["date"] = pd.to_datetime(df["date"], errors="coerce")

ALL_USERS = sorted(df["user_id"].dropna().unique().tolist()) if "user_id" in df.columns else ["U001"]
PHASES = ["menstrual", "follicular", "ovulatory", "luteal"]

PHASE_COLORS = {
    "menstrual": "#d94f70",
    "follicular": "#f29bb2",
    "ovulatory": "#ffd6e0",
    "luteal": "#8b4f74",
}

PHASE_ICONS = {
    "menstrual": "🌑",
    "follicular": "🌒",
    "ovulatory": "🌕",
    "luteal": "🌖",
}

PHASE_DESC = {
    "menstrual": "Days 1–5 · Period phase · Rest & restore",
    "follicular": "Days 6–13 · Rising energy · Build & explore",
    "ovulatory": "Days 14–16 · Peak energy · Connect & achieve",
    "luteal": "Days 17–28 · Winding down · Reflect & prepare",
}

BG = "#fff5f7"
SURFACE = "#ffffff"
BORDER = "#f4c9d6"
ROSE = "#d94f70"
PINK = "#f29bb2"
BLUSH = "#ffd6e0"
MAUVE = "#8b4f74"
MUTED = "#8f6d77"
TEXT = "#41242d"

PLOTLY_BASE = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Segoe UI, sans-serif", color=TEXT),
    margin=dict(l=40, r=20, t=40, b=40),
    hoverlabel=dict(bgcolor=SURFACE, bordercolor=BORDER, font=dict(color=TEXT)),
    legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color=TEXT)),
)


def pl(fig, title="", **kw):
    fig.update_layout(
        title=dict(text=title, font=dict(color=ROSE, size=14, family="Segoe UI")),
        xaxis=dict(gridcolor="#f6d9e2", linecolor=BORDER, tickfont=dict(color=MUTED)),
        yaxis=dict(gridcolor="#f6d9e2", linecolor=BORDER, tickfont=dict(color=MUTED)),
        **PLOTLY_BASE,
        **kw,
    )
    return fig


# ── CONTENT ──────────────────────────────────────────────────
NUTRITION_MOVEMENT = {
    "menstrual": {
        "eat": [
            ("🥬 Iron-rich greens", "Spinach, kale, lentils can help replenish iron."),
            ("🐟 Omega-3 foods", "Salmon, flaxseed, walnuts may help with inflammation."),
            ("🍫 Dark chocolate", "Magnesium may help with cramps and mood."),
            ("🫚 Ginger & turmeric", "Useful warming anti-inflammatory foods."),
            ("🍌 Bananas", "Potassium can help with bloating and fatigue."),
        ],
        "avoid": ["Too much caffeine", "Very salty foods", "Alcohol", "Heavy sugary snacks"],
        "move": [
            ("🧘 Gentle yoga", "Low intensity", "Helps with cramps and stiffness"),
            ("🚶 Walk", "15–30 min", "Easy movement for circulation"),
            ("🤍 Rest day", "Recovery", "Rest is valid during this phase"),
        ],
        "exercise_note": "Go easy. Focus on comfort, mobility, and recovery.",
    },
    "follicular": {
        "eat": [
            ("🥚 Lean protein", "Eggs, chicken, tofu support recovery and energy."),
            ("🫐 Fermented foods", "Yogurt, kefir, kimchi support gut health."),
            ("🥑 Healthy fats", "Avocado and nuts support hormone balance."),
            ("🍓 Berries", "Antioxidants support recovery and energy."),
            ("🌱 Fresh foods", "Lighter meals often feel good in this phase."),
        ],
        "avoid": ["Highly processed foods", "Too much sugar", "Skipping meals"],
        "move": [
            ("🏋️ Strength training", "Moderate to high", "Good phase for building strength"),
            ("🏃 Running", "Moderate", "Energy often rises here"),
            ("💃 Dance / cardio", "Moderate", "Great for motivation and stamina"),
        ],
        "exercise_note": "Great phase to push a bit more and try challenging workouts.",
    },
    "ovulatory": {
        "eat": [
            ("🥦 Cruciferous vegetables", "Broccoli and cabbage support overall balance."),
            ("🌾 Fiber-rich foods", "Whole grains and vegetables can feel good."),
            ("🥕 Fresh vegetables", "Lighter meals often match high energy."),
            ("🫘 Zinc-rich foods", "Seeds and legumes support recovery."),
            ("💧 Hydrating foods", "Cucumber, watermelon, fruit help hydration."),
        ],
        "avoid": ["Very heavy meals", "Too much alcohol", "Overdoing caffeine"],
        "move": [
            ("🔥 HIIT", "High intensity", "Good phase for peak performance"),
            ("🏋️ Heavy lifting", "High intensity", "Strength can feel strongest here"),
            ("⛹️ Team sports", "Moderate to high", "Energy and confidence may peak"),
        ],
        "exercise_note": "Often the strongest and highest-energy phase.",
    },
    "luteal": {
        "eat": [
            ("🍠 Complex carbs", "Oats, sweet potato, brown rice help stable energy."),
            ("🥜 Magnesium foods", "Pumpkin seeds, dark chocolate may help PMS."),
            ("🫐 Calcium-rich foods", "Yogurt and greens may help symptoms."),
            ("🍵 Herbal teas", "Chamomile or ginger tea can feel soothing."),
            ("🐚 B-vitamin foods", "Chickpeas, eggs, fish support energy and mood."),
        ],
        "avoid": ["Too much salt", "Refined sugar", "Excess caffeine late in day"],
        "move": [
            ("🧘 Pilates / yoga", "Moderate", "Supportive and steady"),
            ("🚶 Power walk", "Low to moderate", "Great if energy feels lower"),
            ("🏊 Light cardio", "Moderate", "Keeps body moving without pushing too hard"),
        ],
        "exercise_note": "Focus on supportive movement and steady energy.",
    },
}


# ── CSS ──────────────────────────────────────────────────────
CSS = """
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600;700&display=swap');

* { box-sizing: border-box; }
body { background: #fff5f7; color: #41242d; font-family: 'DM Sans', 'Segoe UI', sans-serif; margin: 0; }

.bloom-header {
    background: linear-gradient(135deg, #f29bb2 0%, #d94f70 100%);
    padding: 18px 32px;
    display: flex; align-items: center; gap: 14px;
}
.bloom-header h1 { color: white; font-size: 22px; font-weight: 700; margin: 0; }
.bloom-header p  { color: rgba(255,255,255,0.88); font-size: 12px; margin: 3px 0 0; }
.header-badge {
    margin-left: auto; background: rgba(255,255,255,0.22);
    border-radius: 20px; padding: 5px 14px;
    font-size: 11px; color: white; font-weight: 600;
}

.nav-tabs { background: white !important; border-bottom: 1px solid #f4c9d6 !important; padding: 0 24px; }
.nav-tabs .nav-link {
    color: #8f6d77 !important; border: none !important;
    border-bottom: 3px solid transparent !important;
    font-size: 13px; font-weight: 600; padding: 11px 16px;
    background: transparent !important;
}
.nav-tabs .nav-link.active, .nav-tabs .nav-link:hover {
    color: #d94f70 !important;
    border-bottom-color: #d94f70 !important;
}
.tab-content { background: #fff5f7; padding: 0; }

.well, .sidebar-panel {
    background: white !important;
    border: 1px solid #f4c9d6 !important;
    border-radius: 14px; box-shadow: none;
}
label, .form-label {
    color: #8f6d77 !important; font-size: 11px !important;
    font-weight: 700 !important; text-transform: uppercase; letter-spacing: 0.07em;
}
.form-control, .form-select {
    background: #fff8fa !important; color: #41242d !important;
    border: 1px solid #f4c9d6 !important; border-radius: 10px !important;
    font-size: 13px;
}
.form-control:focus, .form-select:focus {
    border-color: #d94f70 !important;
    box-shadow: 0 0 0 2px #d94f7033 !important;
}
.form-check-input:checked { background-color: #d94f70 !important; border-color: #d94f70 !important; }
input[type=range] { accent-color: #d94f70; }

.stat-card {
    background: white; border: 1px solid #f4c9d6;
    border-radius: 14px; padding: 16px 18px; border-top: 4px solid;
}
.stat-label { font-size: 11px; color: #8f6d77; margin-bottom: 5px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.06em; }
.stat-value { font-size: 28px; font-weight: 700; line-height: 1; }
.stat-sub   { font-size: 12px; color: #8f6d77; margin-top: 5px; }

.chart-card {
    background: white; border: 1px solid #f4c9d6;
    border-radius: 14px; padding: 18px 20px; margin-bottom: 16px;
}
.chart-card h4 { font-size: 14px; font-weight: 700; color: #41242d; margin: 0 0 14px; }

.content-card {
    background: white; border: 1px solid #f4c9d6;
    border-radius: 14px; padding: 18px 20px; margin-bottom: 16px;
}
.content-card h4 { font-size: 15px; font-weight: 700; color: #41242d; margin: 0 0 12px; }

.food-item, .move-item {
    background: #fff7f9; border-radius: 12px; padding: 12px 14px; margin-bottom: 10px;
    border-left: 4px solid;
}
.food-item h5, .move-item h5 { font-size: 13px; font-weight: 700; color: #41242d; margin: 0 0 4px; }
.food-item p, .move-item p  { font-size: 12px; color: #8f6d77; margin: 0; }

.tag {
    display: inline-block; background: #fff0f4; border: 1px solid #f4c9d6;
    border-radius: 20px; padding: 5px 12px; font-size: 12px; color: #d94f70;
    margin: 4px 6px 4px 0;
}

.info-note {
    background:#fff4f7;
    border:1px solid #f4c9d6;
    border-radius:12px;
    padding:10px 12px;
    font-size:12px;
    color:#8f6d77;
    margin-bottom:12px;
}

hr { border: none; border-top: 1px solid #f4c9d6; margin: 12px 0; }
.section-label {
    font-size: 10px; font-weight: 700; letter-spacing: 0.1em;
    text-transform: uppercase; color: #8f6d77; margin-bottom: 8px;
}

.bloom-footer {
    background: white; border-top: 1px solid #f4c9d6;
    padding: 10px 32px; font-size: 11px; color: #8f6d77; text-align: center;
}
"""


# ── UI ───────────────────────────────────────────────────────
app_ui = ui.page_fluid(
    ui.tags.style(CSS),
    ui.tags.head(ui.tags.title("Bloom — Period & Wellness Tracker")),

    ui.div(
        ui.tags.h1("🌸 Bloom"),
        
        ui.div("Track • Nourish • Move • Understand", class_="header-badge"),
        class_="bloom-header",
    ),

    ui.navset_tab(

        # ═══════════════════════════════════════
        # TAB 1 — CYCLE TRACKER
        # ═══════════════════════════════════════
        ui.nav_panel("🌙 Cycle Tracker",
            ui.layout_sidebar(
                ui.sidebar(
                    ui.div("Upload Your Dataset", class_="section-label"),
                    ui.input_file("ct_file", "Upload CSV", accept=[".csv"]),
                    ui.tags.p(
                        "Upload your own cycle dataset. If no file is uploaded, the app uses the built-in sample dataset.",
                        style="font-size:12px;color:#8f6d77;line-height:1.5;"
                    ),
                    ui.hr(),
                    ui.div("Sample Data User", class_="section-label"),
                    ui.input_select("ct_user", None, {u: u for u in ALL_USERS}, selected=ALL_USERS[0] if ALL_USERS else None),
                    ui.hr(),
                    ui.div("Cycle Number", class_="section-label"),
                    ui.input_slider("ct_cycle", None, 1, 12, 1, step=1),
                    ui.hr(),
                    ui.output_ui("ct_data_source_note"),
                    width=260,
                ),
                ui.div(
                    ui.output_ui("ct_kpi_cards"),
                    ui.layout_columns(
                        ui.div(ui.output_ui("ct_calendar"), class_="chart-card"),
                        ui.div(output_widget("ct_energy_chart"), class_="chart-card"),
                        col_widths=[5, 7],
                    ),
                    ui.layout_columns(
                        ui.div(output_widget("ct_sleep_chart"), class_="chart-card"),
                        ui.div(output_widget("ct_symptoms_chart"), class_="chart-card"),
                        col_widths=[6, 6],
                    ),
                    style="padding:20px 22px;display:flex;flex-direction:column;gap:0;"
                )
            )
        ),

        # ═══════════════════════════════════════
        # TAB 2 — NUTRITION + MOVEMENT
        # ═══════════════════════════════════════
        ui.nav_panel("🥗 Nutrition + Movement",
            ui.layout_sidebar(
                ui.sidebar(
                    ui.div("Cycle Phase", class_="section-label"),
                    ui.input_select("nm_phase", None, {
                        "menstrual": "🌑 Menstrual (Days 1–5)",
                        "follicular": "🌒 Follicular (Days 6–13)",
                        "ovulatory": "🌕 Ovulatory (Days 14–16)",
                        "luteal": "🌖 Luteal (Days 17–28)",
                    }, selected="menstrual"),
                    ui.hr(),
                    ui.output_ui("nm_phase_info"),
                    width=240,
                ),
                ui.div(
                    ui.layout_columns(
                        ui.div(ui.output_ui("nm_nutrition_content"), class_="content-card"),
                        ui.div(ui.output_ui("nm_movement_content"), class_="content-card"),
                        col_widths=[6, 6],
                    ),
                    style="padding:20px 22px;"
                )
            )
        ),

        # ═══════════════════════════════════════
        # TAB 3 — WELLNESS
        # ═══════════════════════════════════════
        ui.nav_panel("💆 Wellness",
            ui.layout_sidebar(
                ui.sidebar(
                    ui.div("Metric Focus", class_="section-label"),
                    ui.input_select("wl_metric", None, {
                        "energy_level": "Energy Level",
                        "sleep_hours": "Sleep Hours",
                        "stress_level": "Stress Level",
                        "water_intake_L": "Water Intake (L)",
                        "cramp_level": "Cramp Level",
                    }, selected="stress_level"),
                    ui.hr(),
                    ui.output_ui("wl_data_source_note"),
                    width=220,
                ),
                ui.div(
                    ui.layout_columns(
                        ui.div(output_widget("wl_phase_avg_chart"), class_="chart-card"),
                        ui.div(output_widget("wl_box_chart"), class_="chart-card"),
                        col_widths=[6, 6],
                    ),
                    ui.div(output_widget("wl_trend_chart"), class_="chart-card"),
                    style="padding:20px 22px;"
                )
            )
        ),
    ),

    ui.div(
        "🌸 Bloom · Track your cycle with your own dataset or the built-in sample data",
        class_="bloom-footer"
    ),
)


# ── SERVER ───────────────────────────────────────────────────
def server(input, output, session):

    # ── Helpers ───────────────────────────────────────────────
    def normalize_phase(series):
        return series.astype(str).str.strip().str.lower()

    def first_existing_col(frame, candidates):
        for c in candidates:
            if c in frame.columns:
                return c
        return None

    def prepare_uploaded_cycle_data(raw):
        if raw is None or raw.empty:
            return None

        dfu = raw.copy()
        dfu.columns = [str(c).strip() for c in dfu.columns]

        date_col = first_existing_col(dfu, ["date", "Date"])
        phase_col = first_existing_col(dfu, ["phase", "Phase"])
        cycle_day_col = first_existing_col(dfu, ["cycle_day", "Cycle Day", "cycle day"])
        cycle_num_col = first_existing_col(dfu, ["cycle_number", "Cycle Number", "cycle number"])
        energy_col = first_existing_col(dfu, ["energy_level", "Energy Level", "energy"])
        sleep_col = first_existing_col(dfu, ["sleep_hours", "Sleep Hours", "sleep"])
        stress_col = first_existing_col(dfu, ["stress_level", "Stress Level", "stress"])
        water_col = first_existing_col(dfu, ["water_intake_L", "Water Intake (L)", "water"])
        cramp_col = first_existing_col(dfu, ["cramp_level", "Cramp Level", "pain"])
        symptoms_col = first_existing_col(dfu, ["symptoms", "Symptoms"])
        cycle_length_col = first_existing_col(dfu, ["cycle_length", "Cycle Length"])
        period_length_col = first_existing_col(dfu, ["period_length", "Period Length"])

        if date_col:
            dfu["date"] = pd.to_datetime(dfu[date_col], errors="coerce")
        elif "date" not in dfu.columns:
            dfu["date"] = pd.NaT

        if phase_col:
            dfu["phase"] = normalize_phase(dfu[phase_col])
        elif "phase" not in dfu.columns:
            dfu["phase"] = None

        if cycle_day_col:
            dfu["cycle_day"] = pd.to_numeric(dfu[cycle_day_col], errors="coerce")
        elif "cycle_day" not in dfu.columns:
            if "date" in dfu.columns and dfu["date"].notna().any():
                dfu = dfu.sort_values("date").reset_index(drop=True)
                dfu["cycle_day"] = range(1, len(dfu) + 1)
            else:
                dfu["cycle_day"] = range(1, len(dfu) + 1)

        if cycle_num_col:
            dfu["cycle_number"] = pd.to_numeric(dfu[cycle_num_col], errors="coerce").fillna(1).astype(int)
        elif "cycle_number" not in dfu.columns:
            dfu["cycle_number"] = 1

        for source_col, final_col in [
            (energy_col, "energy_level"),
            (sleep_col, "sleep_hours"),
            (stress_col, "stress_level"),
            (water_col, "water_intake_L"),
            (cramp_col, "cramp_level"),
        ]:
            if source_col:
                dfu[final_col] = pd.to_numeric(dfu[source_col], errors="coerce")
            elif final_col not in dfu.columns:
                dfu[final_col] = None

        if symptoms_col:
            dfu["symptoms"] = dfu[symptoms_col].astype(str)
        elif "symptoms" not in dfu.columns:
            dfu["symptoms"] = "none"

        if "phase" in dfu.columns and dfu["phase"].isna().all():
            def infer_phase(day):
                if pd.isna(day):
                    return None
                d = int(day)
                if d <= 5:
                    return "menstrual"
                if d <= 13:
                    return "follicular"
                if d <= 16:
                    return "ovulatory"
                return "luteal"
            dfu["phase"] = dfu["cycle_day"].apply(infer_phase)

        if cycle_length_col:
            dfu["cycle_length"] = pd.to_numeric(dfu[cycle_length_col], errors="coerce")
        elif "cycle_length" not in dfu.columns:
            cycle_len = int(dfu["cycle_day"].max()) if dfu["cycle_day"].notna().any() else 28
            dfu["cycle_length"] = cycle_len

        if period_length_col:
            dfu["period_length"] = pd.to_numeric(dfu[period_length_col], errors="coerce")
        elif "period_length" not in dfu.columns:
            period_len = int((dfu["phase"] == "menstrual").sum()) if "phase" in dfu.columns else 5
            dfu["period_length"] = max(period_len, 1)

        dfu["is_period_day"] = dfu["phase"].eq("menstrual")
        return dfu

    # ── Cycle Tracker data source ────────────────────────────
    @reactive.calc
    def uploaded_cycle_data():
        fileinfo = input.ct_file()
        if not fileinfo:
            return None
        try:
            path = fileinfo[0]["datapath"]
            raw = pd.read_csv(path)
            return prepare_uploaded_cycle_data(raw)
        except Exception:
            return None

    @reactive.calc
    def using_uploaded_data():
        up = uploaded_cycle_data()
        return up is not None and not up.empty

    @reactive.calc
    def tracker_data():
        if using_uploaded_data():
            return uploaded_cycle_data()

        if "user_id" in df.columns:
            user_df = df[df["user_id"] == input.ct_user()].copy()
        else:
            user_df = df.copy()

        if "date" in user_df.columns:
            user_df["date"] = pd.to_datetime(user_df["date"], errors="coerce")
        if "phase" in user_df.columns:
            user_df["phase"] = normalize_phase(user_df["phase"])
        if "is_period_day" not in user_df.columns and "phase" in user_df.columns:
            user_df["is_period_day"] = user_df["phase"].eq("menstrual")
        return user_df

    @reactive.calc
    def tracker_cycle_data():
        td = tracker_data().copy()
        if "cycle_number" in td.columns and td["cycle_number"].notna().any():
            selected = input.ct_cycle()
            sub = td[td["cycle_number"] == selected].copy()
            if not sub.empty:
                return sub.sort_values("cycle_day")
        return td.sort_values("cycle_day").copy()

    @reactive.calc
    def wellness_data():
        # Wellness uses the same uploaded data if available
        return tracker_data().copy()

    # ══ CYCLE TRACKER ════════════════════════════════════════
    @output
    @render.ui
    def ct_data_source_note():
        msg = "Using uploaded dataset" if using_uploaded_data() else "Using built-in sample dataset"
        return ui.div(msg, class_="info-note")

    @output
    @render.ui
    def ct_kpi_cards():
        cd = tracker_cycle_data()
        if cd.empty:
            return ui.div()

        cycle_len = int(cd["cycle_length"].dropna().iloc[0]) if "cycle_length" in cd.columns and cd["cycle_length"].dropna().shape[0] > 0 else int(cd["cycle_day"].max())
        period_len = int(cd["period_length"].dropna().iloc[0]) if "period_length" in cd.columns and cd["period_length"].dropna().shape[0] > 0 else int((cd["phase"] == "menstrual").sum())
        avg_energy = cd["energy_level"].dropna().mean() if "energy_level" in cd.columns else None
        avg_sleep = cd["sleep_hours"].dropna().mean() if "sleep_hours" in cd.columns else None

        def card(label, val, sub, col):
            return ui.div(
                ui.div(label, class_="stat-label"),
                ui.div(val, class_="stat-value", style=f"color:{col}"),
                ui.div(sub, class_="stat-sub"),
                class_="stat-card", style=f"border-top-color:{col};"
            )

        cards = [
            card("Cycle Length", f"{cycle_len} days", "Current selected cycle", ROSE),
            card("Period Length", f"{period_len} days", "Estimated bleeding days", MAUVE),
        ]

        if pd.notna(avg_energy):
            cards.append(card("Avg Energy", f"{avg_energy:.1f}/10", "Within selected cycle", PINK))
        if pd.notna(avg_sleep):
            cards.append(card("Avg Sleep", f"{avg_sleep:.1f} hrs", "Within selected cycle", BLUSH))

        return ui.div(*cards, style="display:flex;gap:12px;flex-wrap:wrap;")

    @output
    @render.ui
    def ct_calendar():
        cd = tracker_cycle_data()
        if cd.empty or "cycle_day" not in cd.columns:
            return ui.div("No cycle data available.", style="font-size:13px;color:#8f6d77;")

        dots = []
        for _, row in cd.iterrows():
            phase = row["phase"] if row["phase"] in PHASE_COLORS else "follicular"
            col = PHASE_COLORS[phase]
            is_period = bool(row["phase"] == "menstrual")
            bg = col if is_period else f"{col}33"
            tc = "#ffffff" if is_period else col

            dots.append(
                ui.div(
                    str(int(row["cycle_day"])) if pd.notna(row["cycle_day"]) else "",
                    style=f"width:38px;height:38px;border-radius:50%;background:{bg};color:{tc};display:inline-flex;align-items:center;justify-content:center;font-size:11px;font-weight:700;margin:3px;"
                )
            )

        legend = ui.div(
            *[
                ui.div(
                    ui.div(style=f"width:10px;height:10px;border-radius:50%;background:{PHASE_COLORS[p]};display:inline-block;margin-right:6px;"),
                    p.capitalize(),
                    style="display:inline-flex;align-items:center;font-size:11px;color:#8f6d77;margin-right:12px;"
                )
                for p in PHASES
            ],
            style="margin-top:12px;"
        )

        return ui.div(
            ui.tags.h4("Cycle Day View", style="font-size:14px;font-weight:700;color:#41242d;margin:0 0 12px;"),
            ui.div(*dots),
            legend
        )

    @output
    @render_widget
    def ct_energy_chart():
        cd = tracker_cycle_data()
        if cd.empty or "energy_level" not in cd.columns or cd["energy_level"].dropna().empty:
            fig = go.Figure()
            pl(fig, "Energy Across Selected Cycle")
            return fig

        fig = go.Figure()
        for phase in PHASES:
            sub = cd[(cd["phase"] == phase) & (cd["energy_level"].notna())]
            if sub.empty:
                continue
            fig.add_trace(go.Scatter(
                x=sub["cycle_day"],
                y=sub["energy_level"],
                mode="lines+markers",
                name=phase.capitalize(),
                line=dict(color=PHASE_COLORS[phase], width=3),
                marker=dict(size=7),
                hovertemplate=f"Day %{{x}}<br>Energy: %{{y:.1f}}/10<extra>{phase}</extra>"
            ))

        pl(fig, "Energy Across Selected Cycle", yaxis_title="Energy (1–10)")
        fig.update_layout(yaxis=dict(range=[0, 10], gridcolor="#f6d9e2"))
        return fig

    @output
    @render_widget
    def ct_sleep_chart():
        cd = tracker_cycle_data()
        if cd.empty or "sleep_hours" not in cd.columns or cd["sleep_hours"].dropna().empty:
            fig = go.Figure()
            pl(fig, "Sleep Across Selected Cycle")
            return fig

        fig = px.bar(
            cd.dropna(subset=["sleep_hours"]),
            x="cycle_day",
            y="sleep_hours",
            color="phase",
            color_discrete_map=PHASE_COLORS,
            labels={"cycle_day": "Cycle Day", "sleep_hours": "Sleep (hrs)", "phase": "Phase"}
        )
        fig.update_traces(marker_line_color="white", marker_line_width=1)
        pl(fig, "Sleep Across Selected Cycle")
        ymax = max(10, float(cd["sleep_hours"].dropna().max()) + 1)
        fig.update_layout(yaxis=dict(range=[0, ymax]))
        return fig

    @output
    @render_widget
    def ct_symptoms_chart():
        cd = tracker_cycle_data()
        if cd.empty or "symptoms" not in cd.columns:
            fig = go.Figure()
            pl(fig, "Symptoms in Selected Cycle")
            return fig

        symptom_rows = []
        for _, row in cd.iterrows():
            if pd.notna(row["symptoms"]) and str(row["symptoms"]).lower() != "none":
                for s in str(row["symptoms"]).split("|"):
                    s = s.strip()
                    if s:
                        symptom_rows.append({"symptom": s.replace("_", " ").title(), "phase": row["phase"]})

        if not symptom_rows:
            fig = go.Figure()
            pl(fig, "Symptoms in Selected Cycle")
            return fig

        sdf = pd.DataFrame(symptom_rows)
        cnt = sdf.groupby(["symptom", "phase"]).size().reset_index(name="count")

        fig = px.bar(
            cnt,
            x="symptom",
            y="count",
            color="phase",
            color_discrete_map=PHASE_COLORS,
            labels={"symptom": "Symptom", "count": "Count", "phase": "Phase"}
        )
        fig.update_traces(marker_line_color="white", marker_line_width=1)
        pl(fig, "Symptoms in Selected Cycle")
        fig.update_layout(xaxis=dict(tickangle=-25))
        return fig

    # ══ NUTRITION + MOVEMENT ═════════════════════════════════
    @output
    @render.ui
    def nm_phase_info():
        p = input.nm_phase()
        col = PHASE_COLORS[p]
        return ui.div(
            ui.div(f"{PHASE_ICONS[p]} {p.capitalize()} Phase", style=f"font-size:14px;font-weight:700;color:{col};margin-bottom:6px;"),
            ui.tags.p(PHASE_DESC[p], style="font-size:12px;color:#8f6d77;line-height:1.5;"),
        )

    @output
    @render.ui
    def nm_nutrition_content():
        phase = input.nm_phase()
        data = NUTRITION_MOVEMENT[phase]
        col = PHASE_COLORS[phase]

        eat_items = [
            ui.div(
                ui.tags.h5(item[0]),
                ui.tags.p(item[1]),
                class_="food-item",
                style=f"border-left-color:{col};"
            ) for item in data["eat"]
        ]
        avoid_tags = [ui.div(a, class_="tag") for a in data["avoid"]]

        return ui.div(
            ui.tags.h4(f"Nutrition for {phase.capitalize()}"),
            *eat_items,
            ui.tags.h4("Foods to Limit", style="margin-top:16px;"),
            ui.div(*avoid_tags)
        )

    @output
    @render.ui
    def nm_movement_content():
        phase = input.nm_phase()
        data = NUTRITION_MOVEMENT[phase]
        col = PHASE_COLORS[phase]

        move_items = [
            ui.div(
                ui.tags.h5(f"{item[0]} · {item[1]}"),
                ui.tags.p(item[2]),
                class_="move-item",
                style=f"border-left-color:{col};"
            ) for item in data["move"]
        ]

        return ui.div(
            ui.tags.h4(f"Movement for {phase.capitalize()}"),
            *move_items,
            ui.tags.h4("Phase Exercise Note", style="margin-top:16px;"),
            ui.tags.p(data["exercise_note"], style="font-size:13px;color:#8f6d77;line-height:1.6;")
        )

    # ══ WELLNESS ═════════════════════════════════════════════
    @output
    @render.ui
    def wl_data_source_note():
        msg = "Using uploaded dataset" if using_uploaded_data() else "Using built-in sample dataset"
        return ui.div(msg, class_="info-note")

    @output
    @render_widget
    def wl_phase_avg_chart():
        wd = wellness_data().copy()
        metric = input.wl_metric()

        if metric not in wd.columns:
            fig = go.Figure()
            pl(fig, "Phase Averages")
            return fig

        wd = wd.dropna(subset=[metric, "phase"])
        if wd.empty:
            fig = go.Figure()
            pl(fig, "Phase Averages")
            return fig

        avg = wd.groupby("phase")[metric].mean().reindex(PHASES).dropna().reset_index()
        if avg.empty:
            fig = go.Figure()
            pl(fig, "Phase Averages")
            return fig

        avg.columns = ["Phase", "Value"]

        fig = px.bar(
            avg,
            x="Phase",
            y="Value",
            color="Phase",
            color_discrete_map=PHASE_COLORS,
            text=avg["Value"].round(1),
            labels={"Phase": "", "Value": metric.replace("_", " ").title()}
        )
        fig.update_traces(marker_line_color="white", marker_line_width=1, textposition="outside")
        pl(fig, f"Average {metric.replace('_', ' ').title()} by Phase")
        fig.update_layout(showlegend=False)
        return fig

    @output
    @render_widget
    def wl_box_chart():
        wd = wellness_data().copy()
        metric = input.wl_metric()

        if metric not in wd.columns:
            fig = go.Figure()
            pl(fig, "Distribution by Phase")
            return fig

        wd = wd.dropna(subset=[metric, "phase"])
        if wd.empty:
            fig = go.Figure()
            pl(fig, "Distribution by Phase")
            return fig

        fig = go.Figure()
        added = False

        for phase in PHASES:
            sub = wd.loc[wd["phase"] == phase, metric].dropna()
            if sub.empty:
                continue

            fig.add_trace(go.Box(
                y=sub,
                name=phase.capitalize(),
                marker_color=PHASE_COLORS[phase],
                line_color=PHASE_COLORS[phase],
                boxmean=True,
            ))
            added = True

        if not added:
            fig = go.Figure()
            pl(fig, "Distribution by Phase")
            return fig

        pl(fig, f"{metric.replace('_', ' ').title()} Distribution by Phase")
        fig.update_layout(showlegend=False)
        return fig

    @output
    @render_widget
    def wl_trend_chart():
        wd = wellness_data().copy()
        metric = input.wl_metric()

        if metric not in wd.columns or "date" not in wd.columns:
            fig = go.Figure()
            pl(fig, "Trend Over Time")
            return fig

        wd["date"] = pd.to_datetime(wd["date"], errors="coerce")
        wd = wd.dropna(subset=["date", metric]).sort_values("date")

        if wd.empty:
            fig = go.Figure()
            pl(fig, "Trend Over Time")
            return fig

        trend = wd.groupby("date")[metric].mean().reset_index()
        trend["rolling_avg"] = trend[metric].rolling(window=7, min_periods=1).mean()

        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=trend["date"],
            y=trend[metric],
            mode="lines",
            name="Daily Avg",
            line=dict(color=PINK, width=2),
            opacity=0.45,
            hovertemplate="%{x}<br>Value: %{y:.2f}<extra>Daily</extra>"
        ))

        fig.add_trace(go.Scatter(
            x=trend["date"],
            y=trend["rolling_avg"],
            mode="lines",
            name="7-Day Avg",
            line=dict(color=MAUVE, width=4),
            hovertemplate="%{x}<br>7-day avg: %{y:.2f}<extra>Smoothed</extra>"
        ))

        pl(fig, f"{metric.replace('_', ' ').title()} Trend Over Time")
        return fig


app = App(app_ui, server)
