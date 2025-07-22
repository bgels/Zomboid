# gameplay/home_base_scene.py
import os
import tkinter as tk
from pathlib import Path
from PIL import Image, ImageTk


HERE      = Path(__file__).parent            # …/gameplay
GRAPHICS  = HERE / "graphics"                # put all PNGs here


def img(name: str, size: tuple[int, int] | None = None) -> ImageTk.PhotoImage:
    """
    Load graphics/<name> and return an ImageTk.PhotoImage.
    If size=(w,h) is given, the image is resized with LANCZOS first.
    """
    p = GRAPHICS / name
    im = Image.open(p)
    if size:
        im = im.resize(size, Image.LANCZOS)
    return ImageTk.PhotoImage(im)



class all_menu:

    def __init__(self, root: tk.Widget):
        self.root     = root
        self.widgets  = []       # everything we must later destroy
        self._images  = {}       # keep PhotoImage refs
        
        
        bg_pic = img("camp_bg.png", (1280, 800))
        self._images["bg"] = bg_pic
        bg_label = tk.Label(root, image=bg_pic)
        bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        self.widgets.append(bg_label)
        
        def place_entry_png(x, y, png):
            pic = img(png)
            self._images[png] = pic
            canvas.create_image(x, y, image=pic)
        
        def button(x, y, png, cb):
            pic = img(png)
            self._images[png] = pic
            btn = tk.Button(
                root, image=pic, bd=0, highlightthickness=0,
                relief="flat", command=cb
            )
            btn.place(x=x, y=y, width=75, height=75)
            self.widgets.append(btn)

        # ------------------------------------------------------------------
        # canvas = 1280 × 800 white background
        # ------------------------------------------------------------------
        canvas = tk.Canvas(root, width=1280, height=800,
                           bd=0, highlightthickness=0, relief="ridge")
        canvas.place(x=0, y=0)
        self.widgets.append(canvas)
        
        bg_pic = img("camp_bg.png")
        self._images["camp_bg.png"] = bg_pic
        canvas.create_image(0, 0, image=bg_pic, anchor="nw")

        # ------------------------------------------------------------------
        # ENTRY / TEXT widgets + ornamental PNGs
        # ------------------------------------------------------------------

        # decorative entry backgrounds
        place_entry_png(242, 669.5, "entry_1.png")
        place_entry_png(639.5,  38,  "entry_2.png")
        place_entry_png(242, 332,   "entry_3.png")
        place_entry_png(1022, 219.5, "entry_4.png")

        # actual input widgets
        e1 = tk.Text(root, bd=0, bg="#7C7C7C", fg="#000716")
        e1.place(x=17,  y=557, width=450, height=223)
        e2 = tk.Entry(root, bd=0, bg="#D9D9D9", fg="#000716")
        e2.place(x=527, y=0,  width=225, height=74)
        e3 = tk.Text(root, bd=0, bg="#D9D9D9", fg="#000716")
        e3.place(x=42,  y=107, width=400, height=448)
        e4 = tk.Entry(root, bd=0, bg="#D9D9D9", fg="#000716")
        e4.place(x=807, y=107, width=430, height=223)
        self.widgets += [e1, e2, e3, e4]

        # ------------------------------------------------------------------
        # GREY bars behind buttons
        # ------------------------------------------------------------------
        for top in (407, 526, 645):
            canvas.create_rectangle(933, top, 1237, top + 62,
                                    fill="#929292", outline="")

        # ------------------------------------------------------------------
        # image‑buttons  (75×75 each)
        # ------------------------------------------------------------------

        button(807, 638, "button_1.png", lambda: print("button_1 clicked"))
        button(807, 519, "button_2.png", lambda: print("button_2 clicked"))
        button(807, 400, "button_3.png", lambda: print("button_3 clicked"))

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    def destroy(self):
        """Remove every widget and free PhotoImage refs."""
        for w in self.widgets:
            w.destroy()
        self.widgets.clear()
        self._images.clear()
