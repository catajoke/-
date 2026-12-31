import ctypes
import os
import random
import sys
import tkinter as tk
import winreg
from pathlib import Path

import pygame
from PIL import Image, ImageTk

APP_TITLE = "Cat Desktop"
STICKER_COUNT = 28
MIN_SIZE = 95
MAX_SIZE = 185

def resource_path(relative):
    root = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    return root / relative

def get_wallpaper():
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Control Panel\Desktop") as key:
            wallpaper = winreg.QueryValueEx(key, "Wallpaper")[0]
            style = winreg.QueryValueEx(key, "WallpaperStyle")[0]
            tile = winreg.QueryValueEx(key, "TileWallpaper")[0]
        return wallpaper, style, tile
    except OSError:
        return "", "10", "0"

def set_wallpaper(path):
    # Fill the screen with the supplied wallpaper.
    key = winreg.OpenKey(
        winreg.HKEY_CURRENT_USER, r"Control Panel\Desktop", 0,
        winreg.KEY_SET_VALUE
    )
    try:
        winreg.SetValueEx(key, "WallpaperStyle", 0, winreg.REG_SZ, "10")
        winreg.SetValueEx(key, "TileWallpaper", 0, winreg.REG_SZ, "0")
    finally:
        winreg.CloseKey(key)
    SPI_SETDESKWALLPAPER = 20
    SPIF_UPDATEINIFILE = 0x01
    SPIF_SENDCHANGE = 0x02
    ctypes.windll.user32.SystemParametersInfoW(
        SPI_SETDESKWALLPAPER, 0, str(path),
        SPIF_UPDATEINIFILE | SPIF_SENDCHANGE
    )

def restore_wallpaper(previous):
    path, style, tile = previous
    try:
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER, r"Control Panel\Desktop", 0,
            winreg.KEY_SET_VALUE
        )
        try:
            winreg.SetValueEx(key, "WallpaperStyle", 0, winreg.REG_SZ, style)
            winreg.SetValueEx(key, "TileWallpaper", 0, winreg.REG_SZ, tile)
        finally:
            winreg.CloseKey(key)
        SPI_SETDESKWALLPAPER = 20
        ctypes.windll.user32.SystemParametersInfoW(
            SPI_SETDESKWALLPAPER, 0, path,
            0x01 | 0x02
        )
    except Exception:
        pass

class CatDesktop:
    def __init__(self):
        self.asset_dir = resource_path("assets")
        self.wallpaper_path = self.asset_dir / "wallpaper_cat.webp"
        self.music_path = self.asset_dir / "Bangarang.mp3"
        self.sticker_paths = [
            self.asset_dir / "cat_1.webp",
            self.asset_dir / "cat_2.webp",
            self.asset_dir / "dog.webp",
            self.asset_dir / "cat_3.webp",
            self.asset_dir / "cat_4.webp",
            self.asset_dir / "cat_5.webp",
        ]
        self.previous_wallpaper = get_wallpaper()
        self.root = tk.Tk()
        self.root.withdraw()
        self.windows = []
        self.photos = []
        self.closed = False

        set_wallpaper(self.wallpaper_path)

        pygame.mixer.init()
        pygame.mixer.music.load(str(self.music_path))
        pygame.mixer.music.play(-1)

        self.spawn_stickers()
        self.root.bind_all("<Escape>", lambda _event: self.close())
        self.root.bind_all("<Control-Shift-q>", lambda _event: self.close())
        self.root.protocol("WM_DELETE_WINDOW", self.close)

    def spawn_stickers(self):
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()

        for i in range(STICKER_COUNT):
            path = random.choice(self.sticker_paths)
            size = random.randint(MIN_SIZE, MAX_SIZE)
            try:
                image = Image.open(path).convert("RGB")
                image.thumbnail((size, size), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(image)
            except Exception:
                continue

            win = tk.Toplevel(self.root)
            win.overrideredirect(True)
            win.attributes("-topmost", True)
            x = random.randint(0, max(0, screen_w - image.width))
            y = random.randint(0, max(0, screen_h - image.height - 50))
            win.geometry(f"{image.width}x{image.height}+{x}+{y}")
            label = tk.Label(win, image=photo, borderwidth=0, highlightthickness=0)
            label.pack()
            label.image = photo
            label.bind("<Button-3>", lambda _e: self.close())
            win.bind("<Escape>", lambda _e: self.close())
            self.photos.append(photo)
            self.windows.append(win)

    def close(self):
        if self.closed:
            return
        self.closed = True
        try:
            pygame.mixer.music.stop()
            pygame.mixer.quit()
        except Exception:
            pass
        for win in self.windows:
            try:
                win.destroy()
            except Exception:
                pass
        restore_wallpaper(self.previous_wallpaper)
        try:
            self.root.destroy()
        except Exception:
            pass

    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    try:
        CatDesktop().run()
    except Exception as exc:
        try:
            tk.messagebox.showerror(APP_TITLE, f"Не удалось запустить программу:\n{exc}")
        except Exception:
            print(exc)
