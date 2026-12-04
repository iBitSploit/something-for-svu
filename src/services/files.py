"""Native file and folder selection for lecture recordings."""

import os

import flet as ft


class LectureFiles:
    def __init__(self):
        self.picker = ft.FilePicker()
        self.paths = ft.StoragePaths()
        self.web = ft.context.page.web

    async def choose_folder(self, initial_directory: str | None = None) -> str | None:
        if self.web:
            return None
        return await self.picker.get_directory_path(
            dialog_title="Choose a folder with .lrec recordings",
            initial_directory=initial_directory,
        )

    async def choose_recordings(self) -> list[str]:
        if self.web:
            return []
        files = await self.picker.pick_files(
            dialog_title="Import lecture recordings",
            allowed_extensions=["lrec"],
            allow_multiple=True,
            with_data=True,
        )
        result = []
        for item in files:
            path = item.path
            if path and os.path.isfile(path):
                result.append(path)
                continue
            if item.bytes:
                folder = os.path.join(
                    await self.paths.get_application_documents_directory(), "recordings"
                )
                os.makedirs(folder, exist_ok=True)
                path = os.path.join(folder, os.path.basename(item.name))
                with open(path, "wb") as stream:
                    stream.write(item.bytes)
                result.append(path)
        return result

    @staticmethod
    def existing(paths: list[str]) -> list[str]:
        return [p for p in paths if os.path.isfile(p)]
