"""Timeline and playback controls for the lecture surface."""

import theme

import flet as ft
from lrec.library import fmt_clock


@ft.component
def SeekControls(state):
    duration = max(1, state.duration_ms)

    async def seek_to(e):
        await state.seek(int(e.control.value))

    return ft.Row(
        spacing=theme.Space.S,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
        controls=[
            ft.Text(fmt_clock(state.position_ms), style=theme.Text.MONO),
            ft.Slider(
                expand=True,
                min=0,
                max=duration,
                value=min(state.position_ms, duration),
                label="{value}",
                on_change_end=seek_to,
                active_color=theme.ACCENT,
                inactive_color=theme.Surface.BORDER,
                disabled=state.current_path is None,
            ),
            ft.Text(
                fmt_clock(state.duration_ms),
                style=theme.Text.MONO,
                color=theme.Surface.MUTED,
            ),
        ],
    )


@ft.component
def TransportControls(state, compact: bool = False):
    async def play_toggle():
        await state.toggle_play()

    async def skip(delta: int):
        await state.seek(state.position_ms + delta)

    playback_buttons = ft.Row(
        spacing=theme.Space.S,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
        controls=[
            ft.IconButton(
                ft.Icons.REPLAY_10,
                icon_size=theme.Player.CONTROL_ICON_SIZE,
                tooltip="Back 10 seconds",
                on_click=lambda: skip(-10000),
                disabled=state.current_path is None,
            ),
            ft.FilledButton(
                content=ft.Icon(
                    ft.Icons.PAUSE if state.playing else ft.Icons.PLAY_ARROW,
                    size=theme.Player.CONTROL_ICON_SIZE,
                ),
                width=theme.Player.PLAY_BUTTON_SIZE,
                height=theme.Player.PLAY_BUTTON_SIZE,
                style=ft.ButtonStyle(
                    shape=ft.CircleBorder(),
                    padding=ft.Padding.all(0),
                ),
                on_click=play_toggle,
                disabled=state.current_path is None or state.loading,
                tooltip="Pause" if state.playing else "Play",
            ),
            ft.IconButton(
                ft.Icons.FORWARD_10,
                icon_size=theme.Player.CONTROL_ICON_SIZE,
                tooltip="Forward 10 seconds",
                on_click=lambda: skip(10000),
                disabled=state.current_path is None,
            ),
        ],
    )
    volume_controls = ft.Row(
        spacing=theme.Space.XS,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
        controls=[
            ft.IconButton(
                ft.Icons.VOLUME_UP if state.volume else ft.Icons.VOLUME_OFF,
                icon_size=theme.Player.CONTROL_ICON_SIZE,
                icon_color=theme.Surface.MUTED,
                tooltip="Mute" if state.volume else "Unmute",
                on_click=state.toggle_mute,
            ),
            ft.Slider(
                min=0,
                max=100,
                value=state.volume,
                width=(
                    theme.Player.COMPACT_VOLUME_WIDTH
                    if compact
                    else theme.Player.VOLUME_WIDTH
                ),
                on_change_end=lambda e: state.set_volume(e.control.value),
                active_color=theme.ACCENT,
                inactive_color=theme.Surface.BORDER,
            ),
            ft.Text(
                f"{state.volume}%",
                visible=not compact,
                width=theme.Player.VOLUME_LABEL_WIDTH,
                color=theme.Surface.MUTED,
            ),
        ],
    )
    chat_toggle = ft.IconButton(
        ft.Icons.QUESTION_ANSWER,
        icon_size=theme.Player.CONTROL_ICON_SIZE,
        icon_color=theme.ACCENT if state.show_chat else theme.Surface.MUTED,
        tooltip="Hide chat" if state.show_chat else "Show chat",
        on_click=lambda: state.toggle_chat(),
    )
    return ft.Row(
        height=theme.Player.CONTROLS_HEIGHT,
        spacing=0,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
        controls=[
            ft.Container(
                expand=False,
                alignment=ft.Alignment.CENTER_LEFT,
                content=playback_buttons,
            ),
            ft.Container(
                expand=True,
                alignment=ft.Alignment.CENTER_LEFT,
                content=volume_controls,
            ),
            ft.Container(
                expand=False,
                alignment=ft.Alignment.CENTER_RIGHT,
                content=chat_toggle,
            ),
        ],
    )
