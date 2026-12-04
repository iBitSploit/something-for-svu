"""Shared Lecture Room shell with a persistent activity rail."""

from dataclasses import dataclass

import theme

import flet as ft

from state import StateContext

CompactContext = ft.create_context(True)


@dataclass(frozen=True)
class Tab:
    path: str
    label: str
    icon: ft.IconData
    selected_icon: ft.IconData


TABS = [
    Tab("/", "Lectures", ft.Icons.MENU_BOOK_OUTLINED, ft.Icons.MENU_BOOK),
    Tab("/classes", "Classes", ft.Icons.SCHOOL_OUTLINED, ft.Icons.SCHOOL),
    Tab("/exams", "Exams", ft.Icons.FACT_CHECK_OUTLINED, ft.Icons.FACT_CHECK),
    Tab("/settings", "Settings", ft.Icons.SETTINGS_OUTLINED, ft.Icons.SETTINGS),
    Tab("/profile", "Profile", ft.Icons.PERSON_OUTLINED, ft.Icons.PERSON),
]


def _rail_item(page, tab: Tab, selected: bool, compact: bool):
    return ft.Container(
        height=theme.Rail.MOBILE_WIDTH if compact else theme.Rail.WIDTH,
        alignment=ft.Alignment.CENTER,
        border=ft.Border.only(
            left=ft.BorderSide(3, ft.Colors.with_opacity(0.5, theme.ACCENT))
        ) if selected else None,
        bgcolor=theme.Rail.ACTIVE if selected else None,
        ink=True,
        tooltip=tab.label,
        on_click=lambda e, path=tab.path: page.navigate(path),
        content=ft.Icon(
            tab.selected_icon if selected else tab.icon,
            size=theme.Rail.ICON_SIZE,
            color=theme.Rail.TEXT_ACTIVE if selected else theme.Rail.TEXT,
        ),
    )


@ft.component
def Screen(body: ft.Control, *, tab: str = "/"):
    return body


@ft.component
def AppShell():
    state = ft.use_context(StateContext)
    compact = ft.use_context(CompactContext)
    page = ft.context.page
    outlet = ft.use_route_outlet()

    if state.fullscreen:
        return ft.View(
            route="/",
            can_pop=False,
            padding=0,
            spacing=0,
            bgcolor=theme.Media.VIDEO_BACKGROUND,
            controls=[ft.Container(expand=True, content=outlet)],
        )
    
    selected = next(
        (item for item in TABS
         if ft.is_route_active(item.path, exact=True)),
        TABS[0],
    )

    rail = ft.Container(
        width=theme.Rail.MOBILE_WIDTH if compact else theme.Rail.WIDTH,
        padding=0,
        bgcolor=theme.Rail.BACKGROUND,
        content=ft.Column(
            expand=True,
            spacing=0,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            controls=[
                ft.Container(
                    height=theme.Rail.MOBILE_WIDTH if compact else theme.Rail.WIDTH,
                    alignment=ft.Alignment.CENTER,
                    content=ft.Icon(
                        ft.Icons.SCHOOL_OUTLINED,
                        size=theme.Rail.BRAND_ICON_SIZE,
                        color=theme.Rail.TEXT_ACTIVE,
                    ),
                ),
                *[
                    _rail_item(
                        page,
                        item,
                        item == selected,
                        compact,
                    )
                    for item in TABS[:-1]
                ],
                ft.Container(expand=True),
                _rail_item(
                    page,
                    TABS[-1],
                    TABS[-1] == selected,
                    compact,
                ),
            ],
        ),
    )

    workspace = ft.Container(
        expand=True,
        alignment=ft.Alignment.TOP_CENTER,
        padding=(
            0 if selected.path == "/"
            else ft.Padding.only(
                left=0,
                top=theme.Space.L,
                right=theme.Space.L,
                bottom=theme.Space.L,
            )
        ),
        content=ft.Container(
            expand=True,
            max_width=theme.MAX_CONTENT_WIDTH,
            content=outlet,
        ),
    )

    return ft.View(
        route="/",
        can_pop=False,
        padding=0,
        spacing=0,
        bgcolor=theme.Surface.CANVAS,
        controls=[
            ft.SafeArea(
                expand=True,
                content=ft.Row(
                    expand=True,
                    spacing=0,
                    vertical_alignment=ft.CrossAxisAlignment.STRETCH,
                    controls=[
                        rail,
                        ft.VerticalDivider(
                            width=1,
                            color=theme.Surface.BORDER,
                        ),
                        workspace,
                    ],
                ),
            )
        ],
    )