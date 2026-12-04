"""Styled route surfaces for sections not backed by recording data yet."""

import flet as ft

import theme
from components.screen import Screen
from components.states import EmptyState
from state import StateContext


@ft.component
def _PageHeading(eyebrow: str, title: str, subtitle: str):
    return ft.Column(
        tight=True,
        spacing=theme.Space.XS,
        controls=[
            ft.Text(
                eyebrow.upper(),
                style=theme.Text.EYEBROW,
                color=theme.Surface.MUTED,
            ),
            ft.Text(title, style=theme.Text.PAGE_TITLE),
            ft.Text(subtitle, theme_style=theme.Text.BODY, color=theme.Surface.MUTED),
        ],
    )


def _surface_card(content: ft.Control):
    return ft.Container(
        padding=theme.Space.XL,
        bgcolor=theme.Surface.PANEL,
        border=ft.Border.all(1, theme.Surface.BORDER),
        border_radius=theme.Radius.L,
        content=content,
    )


@ft.component
def ClassesScreen():
    body = ft.Column(
        expand=True,
        scroll=ft.ScrollMode.ADAPTIVE,
        spacing=theme.Space.L,
        controls=[
            _PageHeading("Learning space", "Classes", "Your course spaces will appear here."),
            _surface_card(
                EmptyState(
                    ft.Icons.SCHOOL_OUTLINED,
                    "No classes available",
                    "Class information is not connected to this recording library yet.",
                )
            ),
        ],
    )
    return Screen(body, tab="/classes")


@ft.component
def ExamsScreen():
    body = ft.Column(
        expand=True,
        scroll=ft.ScrollMode.ADAPTIVE,
        spacing=theme.Space.L,
        controls=[
            _PageHeading("Learning space", "Exams", "Assessment information will appear here when available."),
            _surface_card(
                EmptyState(
                    ft.Icons.FACT_CHECK_OUTLINED,
                    "No exam schedule available",
                    "Exam dates are not connected to this recording library yet.",
                )
            ),
        ],
    )
    return Screen(body, tab="/exams")


@ft.component
def SettingsScreen():
    state = ft.use_context(StateContext)

    def volume_changed(e):
        state.set_volume(int(e.control.value))

    async def theme_changed(e):
        await state.set_theme_mode(e.control.value)

    preferences = ft.Column(
        spacing=theme.Space.M,
        controls=[
            ft.Row(
                spacing=theme.Space.M,
                controls=[
                    ft.Container(
                        width=38,
                        height=38,
                        alignment=ft.Alignment.CENTER,
                        border_radius=theme.Radius.S,
                        bgcolor=ft.Colors.PRIMARY_CONTAINER,
                        content=ft.Icon(ft.Icons.VOLUME_UP, color=ft.Colors.PRIMARY),
                    ),
                    ft.Column(
                        expand=True,
                        tight=True,
                        spacing=theme.Space.XS,
                        controls=[
                            ft.Text("Playback", style=theme.Text.SECTION_TITLE),
                            ft.Text("Adjust sound and the lecture chat panel.", style=theme.Text.CAPTION, color=theme.Surface.MUTED),
                        ],
                    ),
                ],
            ),
            ft.Divider(color=theme.Surface.BORDER, thickness=1),
            ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Column(
                        expand=True,
                        tight=True,
                        spacing=theme.Space.XS,
                        controls=[
                            ft.Text("Appearance", weight=ft.FontWeight.W_600),
                            ft.Text(
                                "Use your system setting or choose a theme.",
                                style=theme.Text.CAPTION,
                                color=theme.Surface.MUTED,
                            ),
                        ],
                    ),
                    ft.Dropdown(
                        value=state.theme_mode,
                        width=theme.Settings.THEME_SELECTOR_WIDTH,
                        options=[
                            ft.DropdownOption(key="system", text="System"),
                            ft.DropdownOption(key="light", text="Light"),
                            ft.DropdownOption(key="dark", text="Dark"),
                        ],
                        on_select=theme_changed,
                    ),
                ],
            ),
            ft.Divider(color=theme.Surface.BORDER, thickness=1),
            ft.Column(
                tight=True,
                spacing=theme.Space.XS,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Text("Volume", weight=ft.FontWeight.W_600),
                            ft.Text(f"{state.volume}%", color=theme.Surface.MUTED),
                        ],
                    ),
                    ft.Slider(
                        min=0,
                        max=100,
                        value=state.volume,
                        active_color=ft.Colors.PRIMARY,
                        inactive_color=theme.Surface.BORDER,
                        on_change_end=volume_changed,
                    ),
                ],
            ),
            ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Column(
                        expand=True,
                        tight=True,
                        spacing=theme.Space.XS,
                        controls=[
                            ft.Text("Show chat panel", weight=ft.FontWeight.W_600),
                            ft.Text("Keep the recording messages alongside the player.", style=theme.Text.CAPTION, color=theme.Surface.MUTED),
                        ],
                    ),
                    ft.Switch(
                        value=state.show_chat,
                        active_color=ft.Colors.PRIMARY,
                        on_change=lambda e: state.toggle_chat(),
                    ),
                ],
            ),
        ],
    )
    body = ft.Column(
        expand=True,
        scroll=ft.ScrollMode.ADAPTIVE,
        spacing=theme.Space.L,
        controls=[
            _PageHeading("Preferences", "Settings", "Control the appearance and playback options in this workspace."),
            _surface_card(preferences),
        ],
    )
    return Screen(body, tab="/settings")


@ft.component
def ProfileScreen():
    body = ft.Column(
        expand=True,
        scroll=ft.ScrollMode.ADAPTIVE,
        spacing=theme.Space.L,
        controls=[
            _PageHeading("Account", "Profile", "Profile details are not available in this workspace."),
            _surface_card(
                EmptyState(
                    ft.Icons.PERSON_OUTLINED,
                    "No profile details",
                    "This recording app does not currently include an account profile.",
                )
            ),
        ],
    )
    return Screen(body, tab="/profile")
