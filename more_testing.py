import tkinter as tk
from PIL import Image, ImageTk

root = tk.Tk()
root.geometry("692x425")

bg_img_pil = Image.open("assets\\icons\\combat_images\\battleground.png").resize((692, 425), Image.Resampling.LANCZOS)
bg_img_tk = ImageTk.PhotoImage(bg_img_pil)
bg_label = tk.Label(root, image=bg_img_tk, borderwidth=0)
bg_label.place(x=0, y=0)

width = 150
height = 150
x = 155
y=240

bg_match_pil = bg_img_pil.crop((x, y, x+width, y+height))


rohane_bg_pil = bg_match_pil.copy().convert("RGBA")
rohane_fg_pil = Image.open("assets\\icons\\combat_images\\rohane_combat.png").resize((width, height),
                                                                              Image.Resampling.LANCZOS).convert("RGBA")
rohane_bg_pil.paste(rohane_fg_pil, (0,0), mask=rohane_fg_pil)
rohane_tk = ImageTk.PhotoImage(rohane_bg_pil)

fg_label = tk.Label(root, image=rohane_tk, borderwidth=0)
fg_label.place(x=x, y=y, width=width, height=height)

x += 150
y += 20

bg_match_pil = bg_img_pil.crop((x, y, x+width, y+height))


rohane_hurt_bg_pil = bg_match_pil.copy().convert("RGBA")
rohane_hurt_fg_pil = Image.open("assets\\icons\\combat_images\\rohane_combat_damaged.png").resize((width, height),
                                                                              Image.Resampling.LANCZOS).convert("RGBA")
rohane_hurt_bg_pil.paste(rohane_hurt_fg_pil, (0,0), mask=rohane_hurt_fg_pil)
rohane_hurt_tk = ImageTk.PhotoImage(rohane_hurt_bg_pil)

fg_label_2 = tk.Label(root, image=rohane_hurt_tk, borderwidth=0)
fg_label_2.place(x=x, y=y, width=width, height=height)

root.mainloop()