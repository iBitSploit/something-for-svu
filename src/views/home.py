"""Responsive three-pane library and lecture-player screen."""

import flet as ft

import theme
from components.library import LibraryPane
from components.chat import ChatPane
from components.player import PlayerPanel
from components.screen import Screen
from components.screen import CompactContext
from state import StateContext


@ft.component
def HomeScreen():
    compact = ft.use_context(CompactContext)
    state = ft.use_context(StateContext)
    
    if state.fullscreen:
        return Screen(PlayerPanel(state, compact), tab="/")

    if compact:
        body = ft.Column(
            expand=True,
            scroll=ft.ScrollMode.ADAPTIVE,
            spacing=theme.Space.M,
            controls=[
                LibraryPane(state, compact=True),
                PlayerPanel(state, compact=True),
                ChatPane(state, compact=True) if state.show_chat else ft.Container(),
            ],
        )
    else:
        body = ft.Row(
            expand=True,
            spacing=theme.Space.M,
            vertical_alignment=ft.CrossAxisAlignment.STRETCH,
            controls=[
                LibraryPane(state),
                PlayerPanel(state),
                ChatPane(state) if state.show_chat else ft.Container(),
            ],
        )
    return Screen(body, tab="/")
