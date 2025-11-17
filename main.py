# -*- coding: utf-8 -*-
import tkinter as tk
from tkinter import filedialog, messagebox
import subprocess, sys, os, json
from urllib.request import urlopen, Request
from urllib.error import URLError, HTTPError

DEFAULT_CONFIG = {
    "app_name": "Ahmed Video Tool",
    "codes_url": "https://example.com/codes.txt",
    "fps": 30
}

def resource_path(rel_path: str) -> str:
    """Get absolute path to resource, works for dev and for PyInstaller bundle."""
    try:
        base_path = sys._MEIPASS  # type: ignore
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, rel_path)

def load_config():
    cfg_path = os.path.join(os.path.dirname(sys.argv[0]), "config.json")
    if os.path.exists(cfg_path):
        try:
            with open(cfg_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                out = DEFAULT_CONFIG.copy()
                out.update(data or {})
                return out
        except Exception:
            pass
    return DEFAULT_CONFIG

CONFIG = load_config()

def get_ffmpeg_path():
    # Prefer bundled ffmpeg in bin/
    exe_name = "ffmpeg.exe" if os.name == "nt" else "ffmpeg"
    local = os.path.join(os.path.dirname(sys.argv[0]), "bin", exe_name)
    if os.path.isfile(local):
        return local
    # Fallback to PATH
    return exe_name

def try_download(url: str) -> str:
    req = Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urlopen(req, timeout=10) as resp:
        if resp.status != 200:
            raise HTTPError(url, resp.status, "Bad status", hdrs=resp.headers, fp=None)
        return resp.read().decode("utf-8", errors="ignore")

def validate_code_online(code: str, url: str) -> bool:
    text = try_download(url).splitlines()
    # Basic formats supported:
    # 1) Plain code per line:  ABC123
    # 2) code:expiryISO      ABC123:2025-12-31
    # 3) # comments allowed
    for line in text:
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split(":", 1)]
        if len(parts) == 1:
            if code == parts[0]:
                return True
        else:
            c, expiry = parts
            if code == c:
                # Optional: check expiry (YYYY-MM-DD)
                try:
                    from datetime import datetime
                    if datetime.utcnow().date() <= datetime.strptime(expiry, "%Y-%m-%d").date():
                        return True
                except Exception:
                    # If expiry parse fails, accept the code match
                    return True
    return False

class App:
    def __init__(self):
        self.ffmpeg_path = get_ffmpeg_path()
        self.root = None

    def start(self):
        self.show_activation()

    def show_activation(self):
        win = tk.Tk()
        win.title(f"🔑 تفعيل - {CONFIG['app_name']}")
        win.geometry("340x170")
        win.resizable(False, False)

        tk.Label(win, text="ادخل كود التفعيل:", font=("Arial", 12)).pack(pady=10)
        entry = tk.Entry(win, show="*", font=("Arial", 12), width=24)
        entry.pack(pady=5)
        entry.focus_set()

        def on_submit():
            code = entry.get().strip()
            if not code:
                messagebox.showerror("خطأ", "من فضلك أدخل كود التفعيل.")
                return
            try:
                ok = validate_code_online(code, CONFIG["codes_url"])
                if ok:
                    messagebox.showinfo("تم", "✅ كود التفعيل صحيح.")
                    win.destroy()
                    self.show_main()
                else:
                    messagebox.showerror("خطأ", "❌ كود التفعيل غير صحيح.")
            except (URLError, HTTPError) as e:
                messagebox.showerror("اتصال", f"تعذر الاتصال بالسيرفر.\nتأكد من الإنترنت ثم أعد المحاولة.\n\n{e}")
            except Exception as e:
                messagebox.showerror("خطأ", f"حدث خطأ غير متوقع:\n{e}")

        tk.Button(win, text="دخول", command=on_submit, font=("Arial", 12)).pack(pady=10)
        win.mainloop()

    def show_main(self):
        self.root = tk.Tk()
        self.root.title(f"🎬 {CONFIG['app_name']}")
        self.root.geometry("480x260")
        self.root.resizable(False, False)

        lbl = tk.Label(self.root, text=f"حوّل الفيديو إلى {CONFIG['fps']} FPS", font=("Arial", 13))
        lbl.pack(pady=15)

        self.status = tk.Label(self.root, text="", font=("Arial", 11))
        self.status.pack(pady=5)

        btn_pick = tk.Button(self.root, text="📂 اختر فيديو", command=self.convert_video, font=("Arial", 14), width=20)
        btn_pick.pack(pady=25)

        info = tk.Label(self.root, text="يدعم: MP4 / MOV / MKV\nيتم حفظ الناتج بجانب الملف باسم *_30fps.mp4", font=("Arial", 10))
        info.pack(pady=10)

        self.root.mainloop()

    def convert_video(self):
        types = [("Video files", "*.mp4;*.mov;*.mkv;*.avi"), ("All files", "*.*")]
        path = filedialog.askopenfilename(filetypes=types)
        if not path:
            return
        if not os.path.isfile(self.ffmpeg_path):
            messagebox.showerror("FFmpeg", "لم يتم العثور على ffmpeg.\nضع ffmpeg.exe داخل مجلد bin بجوار البرنامج.")
            return

        out_path = os.path.join(os.path.dirname(path),
                                os.path.splitext(os.path.basename(path))[0] + "_30fps.mp4")

        self.status.config(text="جارٍ التحويل... الرجاء الانتظار.")
        self.root.update_idletasks()

        # Build the ffmpeg command
        cmd = [
            self.ffmpeg_path, "-y", "-i", path,
            "-r", str(int(CONFIG["fps"])),
            "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-crf", "21", "-preset", "veryfast",
            "-movflags", "+faststart",
            "-c:a", "aac", "-b:a", "192k",
            out_path
        ]

        try:
            # Run without showing console when packaged
            creationflags = 0
            if os.name == "nt":
                creationflags = 0x08000000  # CREATE_NO_WINDOW
            proc = subprocess.run(cmd, creationflags=creationflags)
            if proc.returncode == 0 and os.path.exists(out_path):
                messagebox.showinfo("تم", f"✅ تم التحويل بنجاح!\nالملف:\n{out_path}")
                self.status.config(text="تم التحويل.")
            else:
                messagebox.showerror("خطأ", "فشل التحويل. تحقق من الملف أو الكوديك.")
                self.status.config(text="فشل التحويل.")
        except Exception as e:
            messagebox.showerror("خطأ", f"حدث خطأ أثناء التحويل:\n{e}")
            self.status.config(text="خطأ أثناء التحويل.")

if __name__ == "__main__":
    App().start()
