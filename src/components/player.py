"""Lecture screen surface and composed playback panel."""

import asyncio

import theme

import flet as ft
from components.player_controls import SeekControls, TransportControls


@ft.component
def PlayerPanel(state, compact: bool = False):
    if state.fullscreen:
        return ft.Column(
            expand=True,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            controls=[VideoSurface(state, compact)],
        )
    return ft.Column(
        expand=not compact,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        spacing=theme.Space.M,
        controls=[
            PlayerHeader(state, compact),
            VideoSurface(state, compact),
            PlaybackStatus(state),
            TransportControls(state, compact),
        ],
    )


@ft.component
def PlayerHeader(state, compact: bool):
    title = ft.Text(
        state.current_title,
        theme_style=theme.Text.HEADLINE,
        max_lines=2 if compact else 1,
        overflow=ft.TextOverflow.ELLIPSIS,
        expand=True,
    )
    return ft.Container(alignment=ft.Alignment.CENTER_LEFT, content=title)


@ft.component
def VideoSurface(state, compact: bool):
    controls_visible, set_controls_visible = ft.use_state(True)
    pointer_inside = ft.use_ref(False)
    hide_task = ft.use_ref(None)
    page = ft.context.page

    def toggle_fullscreen(e=None):
        entering = not state.fullscreen
        state.set_fullscreen()
        page.window.full_screen = entering   # real window fullscreen on desktop
        page.update()

    def on_hover(event):
        pointer_inside.current = event.data
        if hide_task.current is not None:
            hide_task.current.cancel()
            hide_task.current = None
        if event.data:
            set_controls_visible(True)
        elif not compact:
            async def hide_after_delay():
                await asyncio.sleep(theme.Player.CONTROLS_HIDE_DELAY)
                if not pointer_inside.current and state.playing:
                    set_controls_visible(False)

            hide_task.current = asyncio.create_task(hide_after_delay())

    def cancel_hide_task():
        def cleanup():
            if hide_task.current is not None:
                hide_task.current.cancel()

        return cleanup

    ft.use_effect(cancel_hide_task, [])

    content = (
        ft.Image(
            src=state.screen_image,
            fit=ft.BoxFit.CONTAIN,
            expand=True,
            gapless_playback=True,
            semantics_label="Reconstructed lecture screen",
        )
        if state.screen_image
        else ft.Column(
            tight=True,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=theme.Space.S,
            controls=[
                ft.Icon(
                    ft.Icons.SCREEN_SHARE,
                    size=theme.IconSize.L,
                    color=ft.Colors.PRIMARY,
                ),
                ft.Text("Open a lecture from your library", color=ft.Colors.WHITE),
                ft.Text(
                    "The shared screen will appear here",
                    color=ft.Colors.WHITE_70,
                    theme_style=theme.Text.LABEL,
                ),
            ],
        )
    )
    show_timeline = (state.playing or state.fullscreen) and controls_visible
    timeline_overlay = ft.Container(
        left=theme.Player.CONTROLS_INSET,
        right=theme.Player.CONTROLS_INSET,
        bottom=theme.Player.CONTROLS_INSET,
        opacity=1.0 if show_timeline else 0.0,
        visible=state.playing or state.fullscreen,
        animate_opacity=ft.Animation(
            duration=theme.Player.CONTROLS_FADE_MS,
            curve=ft.AnimationCurve.EASE_OUT,
        ),
        ignore_interactions=not show_timeline,
        content=SeekControls(state),
    )
    
    fullscreen_button = ft.Container(
        top=theme.Player.CONTROLS_INSET,
        right=theme.Player.CONTROLS_INSET,
        opacity=1.0 if controls_visible else 0.0,
        animate_opacity=ft.Animation(
            theme.Player.CONTROLS_FADE_MS, ft.AnimationCurve.EASE_OUT
        ),
        ignore_interactions=not controls_visible,
        content=ft.IconButton(
            ft.Icons.FULLSCREEN_EXIT if state.fullscreen else ft.Icons.FULLSCREEN,
            icon_color=ft.Colors.WHITE,
            bgcolor=ft.Colors.with_opacity(0.45, ft.Colors.BLACK),
            tooltip="Exit full screen" if state.fullscreen else "Full screen",
            on_click=toggle_fullscreen,
        ),
    )
    
    return ft.Container(
        expand=not compact,
        height=theme.Player.MOBILE_SCREEN_HEIGHT if compact else None,
        bgcolor=theme.Media.VIDEO_BACKGROUND,
        border_radius=0,
        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
        on_hover=on_hover,
        content=ft.Stack(
            expand=True,
            controls=[
                ft.Container(
                    expand=True,
                    alignment=ft.Alignment.CENTER,
                    content=content,
                ),
                timeline_overlay,
                fullscreen_button,
            ],
        ),
    )


@ft.component
def PlaybackStatus(state):
    return ft.Column(
        tight=True,
        spacing=theme.Space.XS,
        controls=[
            ft.ProgressBar(visible=state.loading, color=ft.Colors.PRIMARY),
            ft.Text(
                state.status,
                visible=bool(state.status),
                theme_style=theme.Text.LABEL,
                color=ft.Colors.ERROR if state.error else theme.Surface.MUTED,
            ),
            ft.Text(
                state.error,
                visible=bool(state.error),
                color=ft.Colors.ERROR,
                theme_style=theme.Text.LABEL,
                selectable=True,
            ),
        ],
    )
