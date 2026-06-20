import flet as ft
import threading
import time

CONFIG = {
    "pomodoro_min": 25,
    "short_break_min": 5,
    "long_break_min": 15,
    "bg_color": "#1e1e2e",
    "fill_color": "#f38ba8",
    "text_color": "#cdd6f4",
}

def main(page: ft.Page):
    page.title = "Pomodoro 🍅"
    page.padding = 0
    page.spacing = 0
    page.bgcolor = CONFIG["bg_color"]

    # ── Estado ────────────────────────────────────────────────────
    total_seconds = CONFIG["pomodoro_min"] * 60
    state = {
        "remaining": total_seconds,
        "running": False,
        "thread": None,
    }

    # ── Lógica ───────────────────────────────────────────────────
    def format_time(seconds):
        m, s = divmod(seconds, 60)
        return f"{m:02d}:{s:02d}"

    def update_ui():
        elapsed = total_seconds - state["remaining"]
        progress = elapsed / total_seconds if total_seconds > 0 else 0
        fill_bar.height = progress * (page.height or 800)
        timer_text.value = format_time(state["remaining"])
        page.update()

    def tick():
        while state["running"] and state["remaining"] > 0:
            time.sleep(1)
            state["remaining"] -= 1
            update_ui()
        if state["remaining"] == 0:
            state["running"] = False
            btn_start.visible = True
            btn_pause.visible = False
            label_text.value = "CONCLUÍDO ✓"
            page.update()

    def on_start(e):
        if not state["running"]:
            state["running"] = True
            btn_start.visible = False
            btn_pause.visible = True
            label_text.value = "FOCO"
            page.update()
            state["thread"] = threading.Thread(target=tick, daemon=True)
            state["thread"].start()

    def on_pause(e):
        state["running"] = False
        btn_start.visible = True
        btn_pause.visible = False
        label_text.value = "PAUSADO"
        page.update()

    def on_reset(e):
        nonlocal total_seconds
        state["running"] = False
        state["remaining"] = total_seconds
        btn_start.visible = True
        btn_pause.visible = False
        label_text.value = "FOCO"
        update_ui()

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
        value=format_time(total_seconds),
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

    # ── Barra de progresso ────────────────────────────────────────
    fill_bar = ft.Container(
        bgcolor=CONFIG["fill_color"],
        height=0,
        border_radius=ft.BorderRadius(
            top_left=16, top_right=16,
            bottom_left=0, bottom_right=0,
        ),
    )

    # ── Menu de personalização ────────────────────────────────────
    def open_settings(e):
        def apply(e):
            nonlocal total_seconds
            try:
                CONFIG["pomodoro_min"]    = int(field_pomo.value)
                CONFIG["short_break_min"] = int(field_short.value)
                CONFIG["long_break_min"]  = int(field_long.value)
            except ValueError:
                pass

            CONFIG["bg_color"]   = field_bg.value.strip()
            CONFIG["fill_color"] = field_fill.value.strip()
            CONFIG["text_color"] = field_txt.value.strip()

            state["running"] = False
            total_seconds = CONFIG["pomodoro_min"] * 60
            state["remaining"] = total_seconds

            page.bgcolor            = CONFIG["bg_color"]
            fill_bar.bgcolor        = CONFIG["fill_color"]
            fill_bar.height         = 0
            timer_text.color        = CONFIG["text_color"]
            label_text.color        = CONFIG["text_color"]
            settings_btn.icon_color = CONFIG["text_color"]

            new_style = make_btn_style()
            btn_start.style = new_style
            btn_pause.style = new_style
            btn_reset.style = new_style

            btn_start.visible = True
            btn_pause.visible = False
            label_text.value  = "FOCO"
            timer_text.value  = format_time(total_seconds)

            page.close(dlg)
            page.update()

        field_pomo  = ft.TextField(label="⏱ Pomodoro (min)",      value=str(CONFIG["pomodoro_min"]),    border_radius=12)
        field_short = ft.TextField(label="☕ Pausa curta (min)",  value=str(CONFIG["short_break_min"]), border_radius=12)
        field_long  = ft.TextField(label="🌙 Pausa longa (min)",  value=str(CONFIG["long_break_min"]),  border_radius=12)
        field_bg    = ft.TextField(label="🎨 Cor de fundo (hex)", value=CONFIG["bg_color"],             border_radius=12)
        field_fill  = ft.TextField(label="🌊 Cor da barra (hex)", value=CONFIG["fill_color"],           border_radius=12)
        field_txt   = ft.TextField(label="✏️ Cor do texto (hex)", value=CONFIG["text_color"],           border_radius=12)

        dlg = ft.AlertDialog(
            title=ft.Text("⚙️  Personalizar", weight=ft.FontWeight.BOLD),
            content=ft.Container(
                width=320,
                height=420,
                content=ft.Column(
                    [
                        ft.Text("Tempos", opacity=0.5, size=12),
                        field_pomo, field_short, field_long,
                        ft.Divider(height=16),
                        ft.Text("Cores", opacity=0.5, size=12),
                        field_bg, field_fill, field_txt,
                    ],
                    spacing=10,
                    scroll=ft.ScrollMode.AUTO,
                ),
            ),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: page.close(dlg)),
                ft.FilledButton("Aplicar", on_click=apply),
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
    #
    # Estratégia: um único Stack com 2 camadas
    #   Camada 1 (fundo): Column com fundo colorido + barra subindo
    #   Camada 2 (UI):    Column com topbar + timer centralizado
    #                     A UI NÃO usa expand em containers invisíveis
    #                     para não bloquear cliques

    # Camada 1 — fundo + barra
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

    # Camada 2 — UI interativa
    # Usamos Column com espaçadores para centralizar sem cobrir a tela com containers opacos
    ui = ft.Column(
        [
            # Topbar com botão de config
            ft.Container(
                content=ft.Row(
                    [ft.Container(expand=True), settings_btn],
                ),
                padding=ft.Padding(top=40, right=12, left=12, bottom=0),
            ),
            # Espaço flexível acima do timer
            ft.Container(expand=True),
            # Timer + botões
            ft.Column(
                [label_text, timer_text, ft.Container(height=20), buttons],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=4,
                tight=True,
            ),
            # Espaço flexível abaixo do timer
            ft.Container(expand=True),
            # Margem inferior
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