"""User-initiated Windows screen capture. Images stay in memory until saved."""
import ctypes as c
from ctypes import wintypes as w
from datetime import datetime
from math import ceil
import struct
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

NAME = "Screenshot"
SPEC = ("",)


def capture(master, region=None):
    user = c.WinDLL("user32", use_last_error=True)
    gdi = c.WinDLL("gdi32", use_last_error=True)

    def bind(lib, name, result, *args):
        fn = getattr(lib, name)
        fn.argtypes, fn.restype = args, result
        return fn

    H, I, P = w.HANDLE, c.c_int, c.c_void_p
    get_dc = bind(user, "GetDC", H, H)
    release = bind(user, "ReleaseDC", I, H, H)
    create_dc = bind(gdi, "CreateCompatibleDC", H, H)
    delete_dc = bind(gdi, "DeleteDC", I, H)
    create = bind(gdi, "CreateDIBSection", H, H, P, I, P, H, w.DWORD)
    select = bind(gdi, "SelectObject", H, H, H)
    delete = bind(gdi, "DeleteObject", I, H)
    blit = bind(gdi, "BitBlt", I, H, I, I, I, I, H, I, I, w.DWORD)
    screen = get_dc(None)
    if not screen:
        raise c.WinError(c.get_last_error())
    mem = bmp = old = None
    try:
        # DESKTOPHORZRES and DESKTOPVERTRES give physical pixels at high DPI.
        caps = bind(gdi, "GetDeviceCaps", I, H, I)
        x, y, width, height = region or (0, 0, caps(screen, 118), caps(screen, 117))
        mem = create_dc(screen)
        if not mem:
            raise c.WinError(c.get_last_error())
        info = struct.pack("<IiiHHIIiiII", 40, width, -height, 1, 32, 0, 0, 0, 0, 0, 0)
        pixels = P()
        bmp = create(screen, info, 0, c.byref(pixels), None, 0)
        if not bmp:
            raise c.WinError(c.get_last_error())
        old = select(mem, bmp)
        if not old or not blit(mem, 0, 0, width, height, screen, x, y, 0x40CC0020):
            raise c.WinError(c.get_last_error())
        gdi.GdiFlush()
        raw = c.string_at(pixels, width * height * 4)
    finally:
        if old:
            select(mem, old)
        if bmp:
            delete(bmp)
        if mem:
            delete_dc(mem)
        release(None, screen)

    rgb = bytearray(width * height * 3)
    for channel in range(3):
        rgb[channel::3] = raw[2-channel::4]
    header = f"P6\n{width} {height}\n255\n".encode()
    return tk.PhotoImage(master=master, data=header + rgb, format="PPM")


def crop(image, bounds):
    result = tk.PhotoImage(master=image.tk)
    image.tk.call(result, "copy", image, "-from", *bounds)
    return result


def select_area(root, image):
    """Keep the original frame frozen while drawing the selection."""
    width, height = image.width(), image.height()
    window = tk.Toplevel(root)
    start = bounds = None
    try:
        window.overrideredirect(True)
        window.geometry(f"{width}x{height}+0+0")
        window.attributes("-topmost", True)
        canvas = tk.Canvas(window, cursor="crosshair", highlightthickness=0, bd=0)
        canvas.pack(fill="both", expand=True)
        canvas.create_image(0, 0, image=image, anchor="nw")
        shades = [canvas.create_rectangle(0, 0, width, height, fill="black",
                                          stipple="gray50", outline="") for _ in range(4)]
        hint = canvas.create_text(width//2, 50, text="Drag to snip     •     Esc to cancel",
                                  font=("Segoe UI", 12), fill="white")
        x, y, right, bottom = canvas.bbox(hint)
        bg = canvas.create_rectangle(x-16, y-9, right+16, bottom+9, fill="#182435", outline="")
        canvas.tag_raise(hint)
        outline = canvas.create_rectangle(0, 0, 0, 0, outline="#42b4ff", width=2)

        def press(event):
            nonlocal start
            start = event.x, event.y
            canvas.delete(hint, bg)

        def drag(event):
            if start is None:
                return
            l, r = sorted((start[0], min(width, max(0, event.x))))
            t, b = sorted((start[1], min(height, max(0, event.y))))
            for item, rect in zip(shades, [(0,0,width,t), (0,b,width,height),
                                           (0,t,l,b), (r,t,width,b)]):
                canvas.coords(item, *rect)
            canvas.coords(outline, l, t, r, b)
            return l, t, r, b

        def release(event):
            nonlocal bounds, start
            if start is not None:
                l, t, r, b = drag(event)
                start = None
                if l < r and t < b:
                    bounds = l, t, r, b
                    window.destroy()

        canvas.bind("<ButtonPress-1>", press)
        canvas.bind("<B1-Motion>", drag)
        canvas.bind("<ButtonRelease-1>", release)
        window.bind("<Escape>", lambda e: window.destroy())
        window.bind("<Button-3>", lambda e: window.destroy())
        window.wait_visibility()
        canvas.focus_force()
        root.wait_window(window)
    finally:
        if window.winfo_exists():
            window.destroy()
    return crop(image, bounds) if bounds else None


def dib(image):
    # Tk emits raw P6 RGB. Windows CF_DIB expects a header and BGRX pixels.
    data = image.tk.call(image, "data", "-format", "ppm")
    width, height = image.width(), image.height()
    rgb = data[-width*height*3:]
    pixels = bytearray(width*height*4)
    for i in range(3):
        pixels[i::4] = rgb[2-i::3]
    return struct.pack("<IiiHHIIiiII", 40, width, -height, 1, 32, 0, 0, 0, 0, 0, 0) + pixels


def copy_image(root, image):
    data = dib(image)
    kernel, user = c.windll.kernel32, c.windll.user32
    kernel.GlobalAlloc.restype = kernel.GlobalLock.restype = w.HANDLE
    user.SetClipboardData.restype = w.HANDLE
    handle = w.HANDLE(kernel.GlobalAlloc(2, c.c_size_t(len(data))))
    if not handle:
        raise c.WinError()
    try:
        ptr = kernel.GlobalLock(handle)
        if not ptr:
            raise c.WinError()
        try:
            c.memmove(ptr, data, len(data))
        finally:
            kernel.GlobalUnlock(handle)
        if not user.OpenClipboard(w.HWND(root.winfo_id())):
            raise c.WinError()
        try:
            if not user.EmptyClipboard() or not user.SetClipboardData(8, handle):
                raise c.WinError()
            handle = None  # Windows owns the memory after SetClipboardData.
        finally:
            user.CloseClipboard()
    finally:
        if handle:
            kernel.GlobalFree(handle)


class Screen:
    def __init__(self):
        self.image = None
        self.mode = "Rectangle"
        self.pending = False

    def show(self, app, action):
        self.root = app.root
        top = tk.Frame(app.main, bg=app.bg)
        top.pack(fill="x", pady=(0, 12))
        app.label(top, NAME, 17, "bold").pack(side="left")
        action(top, "New snip", self.run).pack(side="right")
        self.choice = ttk.Combobox(top, values=("Rectangle", "Full screen"), width=12, state="readonly")
        self.choice.set(self.mode)
        self.choice.pack(side="right", padx=8)
        self.choice.bind("<<ComboboxSelected>>", lambda e: setattr(self, "mode", self.choice.get()))
        tools = tk.Frame(app.main, bg=app.bg)
        tools.pack(fill="x", pady=(0, 8))
        self.copy_button = ttk.Button(tools, text="Copy image", command=self.copy)
        self.copy_button.pack(side="right")
        self.save_button = ttk.Button(tools, text="Save PNG…", command=self.save)
        self.save_button.pack(side="right", padx=8)
        ttk.Button(tools, text="Clear", command=self.clear).pack(side="right")
        app.label(app.main, "Drag on your primary display to snip. Press Esc to cancel.",
                  color=app.muted).pack(anchor="w", pady=(0, 12))
        self.status = app.label(app.main, "", 9, color=app.muted)
        self.status.pack(side="bottom", anchor="w", pady=(10, 0))
        self.preview = tk.Label(app.main, bg=app.card, fg=app.muted, font=("Segoe UI", 12),
                                highlightbackground=app.edge, highlightthickness=1)
        self.preview.pack(fill="both", expand=True)
        self.preview.bind("<Configure>", self.render)
        self.scale = None
        self.render()

    def render(self, event=None):
        self.copy_button.config(state="normal" if self.image else "disabled")
        if self.image is None:
            self.thumbnail = self.scale = None
            self.preview.config(image="", text="Your screenshot will appear here")
            self.status.config(text="Ctrl + Enter   ·   New snip")
            self.save_button.config(state="disabled")
            return
        width, height = self.image.width(), self.image.height()
        scale = max(1, ceil(width / max(1, self.preview.winfo_width()-6)),
                    ceil(height / max(1, self.preview.winfo_height()-6)))
        if scale != self.scale:
            self.scale = scale
            self.thumbnail = self.image.subsample(scale)
            self.preview.config(image=self.thumbnail, text="")
            self.status.config(text=f"{width} × {height} pixels   ·   Full resolution PNG")
            self.save_button.config(state="normal")

    def run(self):
        if self.pending:
            return
        self.pending = True
        self.state = self.root.state()
        self.root.withdraw()
        self.root.after(500, self.finish)

    def finish(self):
        try:
            image = capture(self.root)
            if self.choice.get() == "Rectangle":
                image = select_area(self.root, image)
            if image is not None:
                self.image = image
                self.scale = None
                self.render()
        except Exception as exc:
            error = str(exc)
            self.root.after_idle(lambda: messagebox.showerror("Capture failed", error, parent=self.root))
        finally:
            self.pending = False
            self.root.deiconify()
            if self.state == "zoomed":
                self.root.state("zoomed")
            self.root.lift()

    def copy(self):
        try:
            copy_image(self.root, self.image)
            self.status.config(text="Image copied")
        except (OSError, tk.TclError) as exc:
            messagebox.showerror("Copy failed", str(exc), parent=self.root)

    def clear(self):
        self.image = None
        self.render()

    def save(self):
        path = filedialog.asksaveasfilename(
            parent=self.root, defaultextension=".png", filetypes=[("PNG image", "*.png")],
            initialfile=datetime.now().strftime("Screenshot-%Y%m%d-%H%M%S.png"))
        if path:
            try:
                self.image.write(path, format="png")
                self.status.config(text="Screenshot saved")
            except (OSError, tk.TclError) as exc:
                messagebox.showerror("Save failed", str(exc), parent=self.root)

