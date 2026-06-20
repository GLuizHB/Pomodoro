import flet as ft
import threading
import time
import winsound

CONFIG = {
    "pomodoro_min": 25,
    "short_break_min": 5,
    "long_break_min": 15,
    "bg_color": "#1e1e2e",
    "fill_color_focus": "#f38ba8",
    "fill_color_short": "#a6e3a1",
    "fill_color_long": "#89b4fa",
    "text_color": "#cdd6f4",
}

# ── Temas prontos ─────────────────────────────────────────────────
THEMES = {
    "🌙 Catppuccin": {
        "bg_color": "#1e1e2e",
        "fill_color_focus": "#f38ba8",
        "fill_color_short": "#a6e3a1",
        "fill_color_long": "#89b4fa",
        "text_color": "#cdd6f4",
    },
    "🌊 Ocean": {
        "bg_color": "#0a1628",
        "fill_color_focus": "#00b4d8",
        "fill_color_short": "#90e0ef",
        "fill_color_long": "#0077b6",
        "text_color": "#caf0f8",
    },
    "🌲 Forest": {
        "bg_color": "#1a2e1a",
        "fill_color_focus": "#95d44a",
        "fill_color_short": "#52b788",
        "fill_color_long": "#2d6a4f",
        "text_color": "#d8f3dc",
    },
    "🌸 Sakura": {
        "bg_color": "#2d1b2e",
        "fill_color_focus": "#ff6eb4",
        "fill_color_short": "#ffb3d9",
        "fill_color_long": "#c77dff",
        "text_color": "#ffe0f0",
    },
    "🔥 Dracula": {
        "bg_color": "#282a36",
        "fill_color_focus": "#ff5555",
        "fill_color_short": "#50fa7b",
        "fill_color_long": "#bd93f9",
        "text_color": "#f8f8f2",
    },
    "☀️ Latte": {
        "bg_color": "#eff1f5",
        "fill_color_focus": "#d20f39",
        "fill_color_short": "#40a02b",
        "fill_color_long": "#1e66f5",
        "text_color": "#4c4f69",
    },
}

PHASES = ["FOCO", "PAUSA CURTA", "PAUSA LONGA"]

def main(page: ft.Page):
    page.title = "Pomodoro 🍅"
    page.padding = 0
    page.spacing = 0
    page.bgcolor = CONFIG["bg_color"]

    # ── Sons ──────────────────────────────────────────────────────
    def play_timer_end():
        threading.Thread(
            target=lambda: winsound.Beep(880, 600),
            daemon=True
        ).start()

    def play_click():
        threading.Thread(
            target=lambda: winsound.Beep(1200, 80),
            daemon=True
        ).start()

    # ── Estado ────────────────────────────────────────────────────
    state = {
        "remaining": CONFIG["pomodoro_min"] * 60,
        "running": False,
        "thread": None,
        "focus_count": 0,
        "phase": "FOCO",
    }

    def get_phase_seconds(phase):
        if phase == "FOCO":
            return CONFIG["pomodoro_min"] * 60
        elif phase == "PAUSA CURTA":
            return CONFIG["short_break_min"] * 60
        else:
            return CONFIG["long_break_min"] * 60

    def get_phase_color(phase):
        if phase == "FOCO":
            return CONFIG["fill_color_focus"]
        elif phase == "PAUSA CURTA":
            return CONFIG["fill_color_short"]
        else:
            return CONFIG["fill_color_long"]

    def next_phase():
        if state["phase"] == "FOCO":
            state["focus_count"] += 1
            if state["focus_count"] % 4 == 0:
                return "PAUSA LONGA"
            else:
                return "PAUSA CURTA"
        else:
            return "FOCO"

    # ── Lógica ───────────────────────────────────────────────────
    def format_time(seconds):
        m, s = divmod(seconds, 60)
        return f"{m:02d}:{s:02d}"

    def apply_theme(theme: dict):
        CONFIG.update(theme)
        state["running"] = False
        state["phase"] = "FOCO"
        state["focus_count"] = 0
        state["remaining"] = get_phase_seconds("FOCO")

        page.bgcolor            = CONFIG["bg_color"]
        fill_bar.bgcolor        = CONFIG["fill_color_focus"]
        fill_bar.height         = 0
        timer_text.color        = CONFIG["text_color"]
        timer_text.value        = format_time(state["remaining"])
        label_text.color        = CONFIG["text_color"]
        label_text.value        = "FOCO"
        cycle_text.color        = CONFIG["text_color"]
        cycle_text.value        = "Ciclo 1"
        settings_btn.icon_color = CONFIG["text_color"]

        new_style = make_btn_style()
        btn_start.style = new_style
        btn_pause.style = new_style
        btn_reset.style = new_style
        btn_start.visible = True
        btn_pause.visible = False

        page.update()

    def update_ui():
        phase = state["phase"]
        total = get_phase_seconds(phase)
        elapsed = total - state["remaining"]
        progress = elapsed / total if total > 0 else 0

        fill_bar.height = progress * (page.height or 800)
        fill_bar.bgcolor = get_phase_color(phase)
        timer_text.value = format_time(state["remaining"])
        page.update()

    def start_phase(phase):
        state["phase"] = phase
        state["remaining"] = get_phase_seconds(phase)
        state["running"] = True

        label_text.value = phase
        fill_bar.height = 0
        fill_bar.bgcolor = get_phase_color(phase)
        cycle_text.value = f"Ciclo {state['focus_count'] + (1 if phase == 'FOCO' else 0)}"
        btn_start.visible = False
        btn_pause.visible = True
        page.update()

        state["thread"] = threading.Thread(target=tick, daemon=True)
        state["thread"].start()

    def tick():
        while state["running"] and state["remaining"] > 0:
            time.sleep(1)
            state["remaining"] -= 1
            update_ui()

        if state["remaining"] == 0 and state["running"]:
            state["running"] = False
            play_timer_end()
            time.sleep(1)
            phase = next_phase()
            start_phase(phase)

    def on_start(e):
        if not state["running"]:
            play_click()
            start_phase(state["phase"])

    def on_pause(e):
        play_click()
        state["running"] = False
        btn_start.visible = True
        btn_pause.visible = False
        label_text.value = f"{state['phase']} — PAUSADO"
        page.update()

    def on_reset(e):
        play_click()
        state["running"] = False
        state["phase"] = "FOCO"
        state["focus_count"] = 0
        state["remaining"] = get_phase_seconds("FOCO")
        btn_start.visible = True
        btn_pause.visible = False
        label_text.value = "FOCO"
        fill_bar.height = 0
        fill_bar.bgcolor = CONFIG["fill_color_focus"]
        cycle_text.value = "Ciclo 1"
        timer_text.value = format_time(state["remaining"])
        page.update()

    # ── Botões ────────────────────────────────────────────────────
    def make_btn_style():
        return ft.ButtonStyle(
            color=CONFIG["text_color"],
            side=ft.BorderSide(width=1.5, color=CONFIG["text_color"]),
            shape=ft.RoundedRectangleBorder(radius=40),
            padding=ft.Padding(left=28, right=28, top=14, bottom=14),
        )

    btn_start = ft.OutlinedButton("Iniciar", style=make_btn_style(), on_click=on_start)
    btn_pause = ft.OutlinedButton("Pausar",  style=make_btn_style(), on_click=on_pause, visible=False)
    btn_reset = ft.OutlinedButton("Resetar", style=make_btn_style(), on_click=on_reset)

    buttons = ft.Row(
        [btn_start, btn_pause, btn_reset],
        alignment=ft.MainAxisAlignment.CENTER,
        spacing=12,
    )

    # ── Textos ────────────────────────────────────────────────────
    timer_text = ft.Text(
        value=format_time(state["remaining"]),
        size=80,
        weight=ft.FontWeight.BOLD,
        color=CONFIG["text_color"],
        text_align=ft.TextAlign.CENTER,
    )

    label_text = ft.Text(
        value="FOCO",
        size=16,
        color=CONFIG["text_color"],
        opacity=0.6,
        text_align=ft.TextAlign.CENTER,
        weight=ft.FontWeight.W_500,
    )

    cycle_text = ft.Text(
        value="Ciclo 1",
        size=13,
        color=CONFIG["text_color"],
        opacity=0.4,
        text_align=ft.TextAlign.CENTER,
    )

    # ── Barra de progresso ────────────────────────────────────────
    fill_bar = ft.Container(
        bgcolor=CONFIG["fill_color_focus"],
        height=0,
        border_radius=ft.BorderRadius(
            top_left=16, top_right=16,
            bottom_left=0, bottom_right=0,
        ),
        animate=ft.Animation(
            duration=980,
            curve=ft.AnimationCurve.EASE_IN_OUT,
        ),
        animate_opacity=ft.Animation(
            duration=500,
            curve=ft.AnimationCurve.EASE_IN_OUT,
        ),
    )

    # ── Menu de personalização ────────────────────────────────────
    def open_settings(e):
        play_click()

        def apply(e):
            play_click()
            try:
                CONFIG["pomodoro_min"]    = int(field_pomo.value)
                CONFIG["short_break_min"] = int(field_short.value)
                CONFIG["long_break_min"]  = int(field_long.value)
            except ValueError:
                pass

            CONFIG["bg_color"]          = field_bg.value.strip()
            CONFIG["fill_color_focus"]  = field_focus.value.strip()
            CONFIG["fill_color_short"]  = field_short_c.value.strip()
            CONFIG["fill_color_long"]   = field_long_c.value.strip()
            CONFIG["text_color"]        = field_txt.value.strip()

            state["running"] = False
            on_reset(None)

            page.bgcolor            = CONFIG["bg_color"]
            timer_text.color        = CONFIG["text_color"]
            label_text.color        = CONFIG["text_color"]
            cycle_text.color        = CONFIG["text_color"]
            settings_btn.icon_color = CONFIG["text_color"]

            new_style = make_btn_style()
            btn_start.style = new_style
            btn_pause.style = new_style
            btn_reset.style = new_style

            page.close(dlg)
            page.update()

        def on_theme_select(theme_name):
            play_click()
            apply_theme(THEMES[theme_name])
            page.close(dlg)

        # ── Botões de tema usando Container ──────────────────────
        theme_buttons = ft.Column(
            [
                ft.Container(
                    content=ft.Text(
                        name,
                        color=THEMES[name]["text_color"],
                        weight=ft.FontWeight.W_500,
                        size=14,
                    ),
                    bgcolor=THEMES[name]["bg_color"],
                    border=ft.border.all(1.5, THEMES[name]["fill_color_focus"]),
                    border_radius=8,
                    padding=ft.Padding(left=16, right=16, top=12, bottom=12),
                    width=280,
                    on_click=lambda e, n=name: on_theme_select(n),
                )
                for name in THEMES
            ],
            spacing=8,
        )

        field_pomo    = ft.TextField(label="⏱ Pomodoro (min)",         value=str(CONFIG["pomodoro_min"]),    border_radius=12)
        field_short   = ft.TextField(label="☕ Pausa curta (min)",     value=str(CONFIG["short_break_min"]), border_radius=12)
        field_long    = ft.TextField(label="🌙 Pausa longa (min)",     value=str(CONFIG["long_break_min"]),  border_radius=12)
        field_bg      = ft.TextField(label="🎨 Cor de fundo (hex)",    value=CONFIG["bg_color"],             border_radius=12)
        field_focus   = ft.TextField(label="🍅 Cor foco (hex)",        value=CONFIG["fill_color_focus"],     border_radius=12)
        field_short_c = ft.TextField(label="☕ Cor pausa curta (hex)", value=CONFIG["fill_color_short"],     border_radius=12)
        field_long_c  = ft.TextField(label="🌙 Cor pausa longa (hex)", value=CONFIG["fill_color_long"],      border_radius=12)
        field_txt     = ft.TextField(label="✏️ Cor do texto (hex)",    value=CONFIG["text_color"],           border_radius=12)

        dlg = ft.AlertDialog(
            title=ft.Text("⚙️  Personalizar", weight=ft.FontWeight.BOLD),
            content=ft.Container(
                width=320,
                height=500,
                content=ft.Column(
                    [
                        ft.Text("Temas prontos", opacity=0.5, size=12),
                        theme_buttons,
                        ft.Divider(height=16),
                        ft.Text("Tempos", opacity=0.5, size=12),
                        field_pomo, field_short, field_long,
                        ft.Divider(height=16),
                        ft.Text("Cores personalizadas", opacity=0.5, size=12),
                        field_bg, field_focus, field_short_c, field_long_c, field_txt,
                    ],
                    spacing=10,
                    scroll=ft.ScrollMode.AUTO,
                ),
            ),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: [play_click(), page.close(dlg)]),
                ft.FilledButton("Aplicar cores", on_click=apply),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        page.open(dlg)

    settings_btn = ft.IconButton(
        icon=ft.Icons.TUNE,
        icon_color=CONFIG["text_color"],
        icon_size=26,
        on_click=open_settings,
    )

    # ── Layout ───────────────────────────────────────────────────
    background = ft.Container(
        expand=True,
        content=ft.Column(
            [
                ft.Container(expand=True, bgcolor=CONFIG["bg_color"]),
                fill_bar,
            ],
            spacing=0,
            expand=True,
        ),
    )

    ui = ft.Column(
        [
            ft.Container(
                content=ft.Row(
                    [ft.Container(expand=True), settings_btn],
                ),
                padding=ft.Padding(top=40, right=12, left=12, bottom=0),
            ),
            ft.Container(expand=True),
            ft.Column(
                [cycle_text, label_text, timer_text, ft.Container(height=20), buttons],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=4,
                tight=True,
            ),
            ft.Container(expand=True),
            ft.Container(height=60),
        ],
        spacing=0,
        expand=True,
    )

    page.add(
        ft.Stack(
            [background, ui],
            expand=True,
        )
    )

ft.app(target=main, view=ft.AppView.WEB_BROWSER)