"""Application router, shared state, and responsive width context."""

import flet as ft
import theme
from components.screen import AppShell, CompactContext
from state import AppState, StateContext
from views.home import HomeScreen
from views.sections import ClassesScreen, ExamsScreen, ProfileScreen, SettingsScreen

ROUTES = [
    ft.Route(
        component=AppShell,
        outlet=True,
        children=[
            ft.Route(index=True, component=HomeScreen),
            ft.Route(path="classes", component=ClassesScreen),
            ft.Route(path="exams", component=ExamsScreen),
            ft.Route(path="settings", component=SettingsScreen),
            ft.Route(path="profile", component=ProfileScreen),
        ],
    ),
]


def is_compact(width) -> bool:
    return not width or width < theme.COMPACT_BREAKPOINT


@ft.component
def App():
    page = ft.context.page
    compact, set_compact = ft.use_state(lambda: is_compact(page.width))
    state, _ = ft.use_state(lambda: AppState())

    def watch_width():
        def on_resize(e):
            set_compact(is_compact(e.width))

        page.on_resize = on_resize
        return lambda: setattr(page, "on_resize", None)


    def watch_escape():
        def on_key(e: ft.KeyboardEvent):
            if e.key == "Escape" and state.fullscreen:
                state.set_fullscreen()
                page.window.full_screen = False
                page.update()

        page.on_keyboard_event = on_key
        return lambda: setattr(page, "on_keyboard_event", None)
    
    def sync_theme_mode():
        page.theme_mode = {
            "system": ft.ThemeMode.SYSTEM,
            "light": ft.ThemeMode.LIGHT,
            "dark": ft.ThemeMode.DARK,
        }[state.theme_mode]

    ft.use_effect(watch_width, [])
    ft.use_effect(watch_escape, [])
    ft.use_effect(sync_theme_mode, [state.theme_mode])
    ft.use_effect(state.initialize, [])

    return StateContext(
        state,
        lambda: CompactContext(compact, lambda: ft.Router(ROUTES, manage_views=True)),
    )
