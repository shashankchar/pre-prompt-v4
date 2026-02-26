import logging
import os
import threading
from typing import Callable

import pystray
from PIL import Image, ImageDraw

from prompt_manager import PromptManagerWindow
from prompt_loader import PromptLoader


class TrayApp:
    def __init__(self, prompt_loader: PromptLoader, on_exit: Callable[[], None]):
        self.prompt_loader = prompt_loader
        self.on_exit = on_exit
        self.logger = logging.getLogger("tray_app")
        self._manager_lock = threading.Lock()
        self._manager_open = False
        self.icon = pystray.Icon(
            "TextAutomationTool",
            icon=self._create_icon(),
            title="Text Automation Tool",
            menu=pystray.Menu(
                pystray.MenuItem("Manage Prompts", self._open_prompt_manager),
                pystray.MenuItem("Reload Prompts", self._reload_prompts),
                pystray.MenuItem("Open Prompts File", self._open_prompts_file),
                pystray.MenuItem("Exit", self._exit),
            ),
        )

    def run(self) -> None:
        self.logger.info("Tray app started")
        self.icon.run()

    def stop(self) -> None:
        self.icon.stop()

    def _reload_prompts(self, icon: pystray.Icon, item: pystray.MenuItem) -> None:
        changed = self.prompt_loader.reload(force=True)
        if changed:
            self._notify("Prompts reloaded")
        else:
            self._notify("Prompts unchanged")

    def _open_prompt_manager(self, icon: pystray.Icon, item: pystray.MenuItem) -> None:
        with self._manager_lock:
            if self._manager_open:
                self._notify("Prompt manager is already open")
                return
            self._manager_open = True

        def run_manager() -> None:
            try:
                manager = PromptManagerWindow(
                    prompts_path=self.prompt_loader.prompts_path,
                    prompts=self.prompt_loader.get_prompts(),
                    on_saved=lambda: self.prompt_loader.reload(force=True),
                )
                manager.run()
            except Exception as exc:
                self.logger.exception("Prompt manager failed: %s", exc)
                self._notify("Could not open prompt manager")
            finally:
                with self._manager_lock:
                    self._manager_open = False

        threading.Thread(target=run_manager, daemon=True).start()

    def _open_prompts_file(self, icon: pystray.Icon, item: pystray.MenuItem) -> None:
        try:
            os.startfile(self.prompt_loader.prompts_path)
        except Exception as exc:
            self.logger.error("Failed to open prompts file: %s", exc)

    def _exit(self, icon: pystray.Icon, item: pystray.MenuItem) -> None:
        self.on_exit()
        self.icon.stop()

    def _notify(self, message: str) -> None:
        try:
            self.icon.notify(message, title="Text Automation Tool")
        except Exception:
            self.logger.info(message)

    @staticmethod
    def _create_icon() -> Image.Image:
        size = 64
        image = Image.new("RGB", (size, size), color=(30, 30, 30))
        draw = ImageDraw.Draw(image)
        draw.rectangle((8, 8, 56, 56), outline=(0, 200, 255), width=4)
        draw.text((18, 20), "T", fill=(0, 200, 255))
        return image
