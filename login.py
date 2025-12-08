import tkinter as tk
from tkinter import messagebox
import subprocess
import sys
import os
from PIL import Image, ImageTk

# -------- CONFIG: change these credentials before use --------
VALID_USERNAME = "admin"
VALID_PASSWORD = "password123"   # change this to a stronger password
APP_FILENAME = "fallwithui.py"   # change to the filename of your existing script
# Path to the decorative image (provided in your environment)
IMAGE_PATH = "\monis\Downloads\dadi.jpeg"   # <-- updated to use your uploaded image
# ------------------------------------------------------------

def run_app():
    """Run the existing app as a separate process and close the login window."""
    python_exe = sys.executable  # uses current Python interpreter
    app_path = os.path.abspath(APP_FILENAME)
    if not os.path.exists(app_path):
        messagebox.showerror("Error", f"Cannot find {APP_FILENAME} at:\n{app_path}")
        return

    try:
        # Launch the app in a new process (non-blocking)
        subprocess.Popen([python_exe, app_path])
        root.destroy()
    except Exception as e:
        messagebox.showerror("Error", f"Failed to start app:\n{e}")

def on_login():
    user = entry_user.get().strip()
    pwd = entry_pwd.get().strip()
    if user == VALID_USERNAME and pwd == VALID_PASSWORD:
        run_app()
    else:
        messagebox.showwarning("Login failed", "Invalid username or password")

def on_quit():
    root.destroy()

# -------------------- Stylish centered UI with left illustration --------------------

root = tk.Tk()
root.title("Login - Fall Detection")
root.geometry("900x560")  # wider to accommodate illustration + form
root.resizable(False, False)
root.configure(bg="#f0f0f0")

# Monochromatic blue-grey palette (minimal)
TOP_COLOR = "#E8EEF5"
BOTTOM_COLOR = "#D4DEE9"
CARD_BG = "#FFFFFF"
ACCENT = "#0B3D91"
SUBTEXT = "#4A5A6A"

# Create a canvas for a vertical gradient background
canvas = tk.Canvas(root, highlightthickness=0)
canvas.place(relwidth=1, relheight=1)

def draw_vertical_gradient(c, color1, color2):
    c.delete("gradient")
    width = c.winfo_width()
    height = c.winfo_height()
    if width <= 1 or height <= 1:
        return
    r1, g1, b1 = root.winfo_rgb(color1)
    r2, g2, b2 = root.winfo_rgb(color2)
    r1, g1, b1 = r1/256, g1/256, b1/256
    r2, g2, b2 = r2/256, g2/256, b2/256
    steps = max(height, 2)
    for i in range(steps):
        r = int(r1 + (r2 - r1) * (i/steps))
        g = int(g1 + (g2 - g1) * (i/steps))
        b = int(b1 + (b2 - b1) * (i/steps))
        color = f"#{r:02x}{g:02x}{b:02x}"
        c.create_line(0, i, width, i, fill=color, tags=("gradient",))

def _on_resize(event):
    draw_vertical_gradient(canvas, TOP_COLOR, BOTTOM_COLOR)
canvas.bind("<Configure>", _on_resize)

# Card dimensions and placement (centered)
card_width = 760
card_height = 420
card_x = (900 - card_width) // 2
card_y = (560 - card_height) // 2

# Shadow and card background
shadow_offset = 8
canvas.create_rectangle(card_x + shadow_offset, card_y + shadow_offset,
                        card_x + card_width + shadow_offset, card_y + card_height + shadow_offset,
                        fill="#dfe7ee", outline="", tags=("cardshadow",))
canvas.create_rectangle(card_x, card_y, card_x + card_width, card_y + card_height,
                        fill=CARD_BG, outline="", tags=("card",))

# Create a Frame on top of the card rectangle for widgets
frm = tk.Frame(root, bg=CARD_BG)
frm.place(x=card_x, y=card_y, width=card_width, height=card_height)

# Left illustration area (approx half)
left_width = int(card_width * 0.48)
right_width = card_width - left_width

illustration_frame = tk.Frame(frm, bg=CARD_BG, width=left_width, height=card_height)
illustration_frame.pack(side="left", fill="both")
illustration_frame.pack_propagate(False)

# Attempt to load image; if fails, draw a simple placeholder
img_label = tk.Label(illustration_frame, bg=CARD_BG)
img_label.pack(expand=True)

def load_and_place_image(path, target_label, max_w, max_h):
    try:
        img = Image.open(path)
        # keep aspect ratio
        img_ratio = img.width / img.height
        box_ratio = max_w / max_h
        if img_ratio > box_ratio:
            new_w = max_w
            new_h = int(max_w / img_ratio)
        else:
            new_h = max_h
            new_w = int(max_h * img_ratio)
        img = img.resize((new_w, new_h), Image.Resampling.LANCZOS)
        tk_img = ImageTk.PhotoImage(img)
        target_label.configure(image=tk_img)
        target_label.image = tk_img
    except Exception:
        # placeholder simple drawing using tkinter canvas
        placeholder = tk.Canvas(illustration_frame, width=max_w, height=max_h, bg="#f8f8f8", highlightthickness=0)
        placeholder.create_oval(20, 20, max_w-20, max_h-20, outline="#e6e9ef", width=2)
        placeholder.create_text(max_w//2, max_h//2, text="Illustration", fill="#b0b8c6", font=("Helvetica", 18))
        target_label.pack_forget()
        placeholder.pack(expand=True)

# Provide the path you uploaded in your environment
load_and_place_image(IMAGE_PATH, img_label, left_width - 40, card_height - 40)

# Right form area
form_frame = tk.Frame(frm, bg=CARD_BG, width=right_width, height=card_height)
form_frame.pack(side="left", fill="both")
form_frame.pack_propagate(False)
form_pad_x = 28

# Header area inside form
header_frame = tk.Frame(form_frame, bg=CARD_BG)
header_frame.pack(fill="x", pady=(26, 6), padx=form_pad_x)

lbl_title = tk.Label(header_frame, text="Login", font=("Helvetica", 24, "bold"),
                     bg=CARD_BG, fg=ACCENT)
lbl_title.pack(anchor="w")

lbl_sub = tk.Label(form_frame, text="Sign in to continue to Fall Detection", font=("Helvetica", 10),
                   bg=CARD_BG, fg=SUBTEXT)
lbl_sub.pack(fill="x", padx=form_pad_x)

# Input area centered vertically
input_holder = tk.Frame(form_frame, bg=CARD_BG)
input_holder.pack(expand=True)

lbl_user = tk.Label(input_holder, text="Email or Username", font=("Helvetica", 10),
                    bg=CARD_BG, fg=SUBTEXT, anchor="w")
lbl_user.grid(row=0, column=0, sticky="w", pady=(6,2))
entry_user = tk.Entry(input_holder, font=("Helvetica", 12), bd=0, relief="flat", highlightthickness=1)
entry_user.grid(row=1, column=0, ipadx=32, ipady=8, pady=(0,10), sticky="we")

lbl_pwd = tk.Label(input_holder, text="Password", font=("Helvetica", 10),
                   bg=CARD_BG, fg=SUBTEXT, anchor="w")
lbl_pwd.grid(row=2, column=0, sticky="w", pady=(4,2))
entry_pwd = tk.Entry(input_holder, show="*", font=("Helvetica", 12), bd=0, relief="flat", highlightthickness=1)
entry_pwd.grid(row=3, column=0, ipadx=32, ipady=8, pady=(0,12), sticky="we")

# Buttons row (centered)
btn_frame = tk.Frame(input_holder, bg=CARD_BG)
btn_frame.grid(row=4, column=0, pady=(6,4))

login_btn = tk.Button(btn_frame, text="Sign in", width=16, height=1, bg=ACCENT, fg="white",
                      font=("Helvetica", 11, "bold"), bd=0, activebackground="#0a2f6b", command=on_login)
login_btn.pack(padx=(0,12), side="left")

quit_btn = tk.Button(btn_frame, text="Quit", width=10, height=1, bg="#efefef", fg="#333",
                     font=("Helvetica", 10), bd=0, command=on_quit)
quit_btn.pack(side="left")

# "Forgot password?" style link text
forgot = tk.Label(form_frame, text="Forgot password?", font=("Helvetica", 9), bg=CARD_BG, fg=SUBTEXT, cursor="hand2")
forgot.pack(pady=(0,18))
# (You can bind a callback to 'forgot' if needed)

# Footer small hint
footer = tk.Label(form_frame, text="Use your credentials to access the fall detection app", font=("Helvetica", 8),
                  bg=CARD_BG, fg="#9aa0a6")
footer.pack(side="bottom", pady=(0,12))

# Bind Enter to login
root.bind("<Return>", lambda event: on_login())
entry_user.focus_set()

# draw initial gradient
root.update_idletasks()
draw_vertical_gradient(canvas, TOP_COLOR, BOTTOM_COLOR)

root.mainloop()
