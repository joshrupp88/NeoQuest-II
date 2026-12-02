import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk, ImageDraw
import random
import math
import json

combat_result = None # type: ignore
hp_toggled = True
statuses_toggled = False


# Define what happens when an encounter is first generated
def InitiateCombat(parent, current_party, danger_level, monster_list):
    # PROGRESS UPDATE: I am now successfully passing the tkinter parent root, the list of current
    # party members as class objects, the name of the current map, and a list of all possible monsters
    # that could be encounter on the current tile. I might not even need the map name to be passed.

    # Initiate a dictionary containing all monster and boss data
    with open("assets\\monster_lib.json") as lib:
        monster_lib = json.load(lib)

    # Determine how many monsters will be encountered and which ones (check for bossfight first)
    enemies = []
    if danger_level == -1: # danger level (encounter chance) is set to -1 if landed on bossfight tile
        enemies.append(monster_list[0])
    else:
        if danger_level <= 40:
            max_enemies = math.ceil(danger_level/10)
        else:
            max_enemies = 4
        number_of_enemies = 1
        for _ in range(3):
            if random.random()*100 <= danger_level*2:
                number_of_enemies += 1
        if number_of_enemies > max_enemies:
            number_of_enemies = max_enemies
        for i in range(number_of_enemies):
            enemies.append(random.choice(monster_list))
    for i, enemy in enumerate(enemies):
        enemies[i] = monster_lib[enemy].copy()

    # Create a string of the names of enemies encountered
    enemy_names = []
    for enemy in enemies:
        if enemy["name"][0] in ["A", "E", "I", "O", "U"]:
            enemy_names.append(f"an {enemy["name"]}")
        else:
            enemy_names.append(f"a {enemy["name"]}")
    enemies_str = "You ecountered"
    for i, enemy in enumerate(enemy_names):
        if len(enemy_names) == 1:
            enemies_str += f" {enemy}!"
        elif i + 1 == len(enemy_names):
            enemies_str += f" and {enemy}!"
        elif len(enemy_names) != 2:
            enemies_str += f" {enemy},"
        else:
            enemies_str += f" {enemy}"
    # Number the enemies in case of duplicate monsters
    for i, enemy in enumerate(enemies):
        enemy["name"] = f"{enemy["name"]} {i + 1}"

    # Establish global variables
    global combat_result
    global turn_timers
    global player_action
    global monster_action
    turn_timers = []
    player_action = tk.StringVar()
    monster_action = tk.StringVar()
    for char in current_party:
        turn_timers.append([char.speed, char.name])
    for i, enemy in enumerate(enemies):
        turn_timers.append([enemy["speed"], enemy["name"]])
    combat_result = tk.StringVar()
    global bg_image
    path = "assets\\textured_black_bg.png"
    bg_image_raw = Image.open(path).resize((425, 425), Image.Resampling.LANCZOS)
    bg_image = ImageTk.PhotoImage(bg_image_raw)
    BuildCombatUI(parent, current_party, enemies)
    UpdateLog(enemies_str)
    TurnOrder(parent, current_party, enemies, turn_timers)


def BuildCombatUI(parent, current_party, enemies):
    global combat_frame
    global log_frame
    global ui_frame
    
    # Create the combat display frame
    combat_frame = tk.Frame(parent, highlightbackground="#7d1f1f",
                                    highlightcolor="#7d1f1f", highlightthickness=3)
    combat_frame.place(relx=.5, rely=.54, width=692, height=425, anchor="center")
    combat_bg_label_l = tk.Label(combat_frame, image=bg_image, bd=0)
    combat_bg_label_r = tk.Label(combat_frame, image=bg_image, bd=0)
    combat_bg_label_l.place(x=0, y=0, relheight=1)
    combat_bg_label_r.place(x=261, y=0, relheight=1)

    global bg_img_pil
    global bg_img_tk
    path = "assets\\icons\\combat_images\\battleground.png"
    bg_img_pil = Image.open(path).resize((686, 419), Image.Resampling.LANCZOS)
    bg_img_tk = ImageTk.PhotoImage(bg_img_pil)
    bg_label = tk.Label(combat_frame, image=bg_img_tk, borderwidth=0)
    bg_label.place(x=0, y=0)

    # Create turn announcement header label
    global turn_banner_text
    global turn_banner
    turn_banner_text = tk.StringVar()
    turn_banner_text.set(" ")
    turn_banner = tk.Label(combat_frame, image=bg_image, highlightbackground="#7d1f1f",
                           highlightthickness=2, textvariable=turn_banner_text, fg="white",
                           font=("Dreaming Outloud Pro", 14, "bold"), compound="center")
    turn_banner.place(relx=.5, y=30, width=200, height=40, anchor="center")

    # Create party member images on matched backgrounds, HP bars, and status effect labels
    global hp_bg_imgs
    hp_bg_imgs = {}
    style = ttk.Style()
    x = 155
    y = 220
    size = 150
    global length
    length = 80
    x_shift = size / 2 - length / 2
    global hp_bars
    hp_bars = {}
    global status_labels
    status_labels = {}
    global status_effects
    status_effects = {}

    
    bg_match_pil = bg_img_pil.crop((x, y, x+size, y+size)).convert("RGBA")
    char_1_bg = bg_match_pil.copy()
    char_1_fg = Image.open(f"assets\\icons\\combat_images\\{current_party[0].combat_icon}")
    char_1_fg = char_1_fg.resize((size, size), Image.Resampling.LANCZOS).convert("RGBA")
    char_1_bg.paste(char_1_fg, (0,0), mask=char_1_fg)
    global char_1_tk
    char_1_tk = ImageTk.PhotoImage(char_1_bg)
    char_1_lb = tk.Label(combat_frame, image=char_1_tk, borderwidth=0)
    char_1_lb.place(x=x, y=y, width=size, height=size)
    hero = current_party[0]
    hp_bg_imgs["p1"] = ImageTk.PhotoImage(HealthBar(hero.health, hero.max_health, length))
    hp = f"{hero.health}/{hero.max_health}"
    hp_bars["p1_hp"] = tk.Label(combat_frame, image=hp_bg_imgs["p1"], text=hp, compound="center",
                                highlightbackground="black", highlightthickness=1, bd=0, padx=0, pady=0)
    hp_bars["p1_hp"].place(x=x+x_shift, y=y+size+2)
    string_var = ""
    if hero.status_effects:
        for effect in hero.status_effects:
            string_var += f"{effect[0].replace("_", " ").title()}: {effect[1]}\n"
        string_var = string_var[:-1]
    else:
        string_var = "None"
    status_effects[hero.name] = tk.StringVar()
    status_effects[hero.name].set(string_var)
    status_labels["p1_fx"] = tk.Label(combat_frame, image=bg_image, highlightbackground="#7d1f1f",
                                    highlightthickness=2, textvariable=status_effects[hero.name],
                                    font=("Dreaming Outloud Pro", 8, "normal"), fg="white",
                                    compound="center")
    status_labels["p1_fx"].place(x=x+x_shift, y=y+70, width=length+2, height=length)
    if len(current_party) > 1:
        x = 305
        y = y + 20
        bg_match_pil = bg_img_pil.crop((x, y, x+size, y+size)).convert("RGBA")
        char_2_bg = bg_match_pil.copy()
        char_2_fg = Image.open(f"assets\\icons\\combat_images\\{current_party[1].combat_icon}")
        char_2_fg = char_2_fg.resize((size, size), Image.Resampling.LANCZOS).convert("RGBA")
        char_2_bg.paste(char_2_fg, (0,0), mask=char_2_fg)
        global char_2_tk
        char_2_tk = ImageTk.PhotoImage(char_2_bg)
        char_2_lb = tk.Label(combat_frame, image=char_2_tk, borderwidth=0)
        char_2_lb.place(x=x, y=y, width=size, height=size)
        hero = current_party[1]
        hp_bg_imgs["p2"] = ImageTk.PhotoImage(HealthBar(hero.health, hero.max_health))
        hp = f"{hero.health}/{hero.max_health}"
        hp_bars["p2_hp"] = tk.Label(combat_frame, image=hp_bg_imgs["p2"], text=hp, compound="center",
                                    highlightbackground="black", highlightthickness=1, bd=0, padx=0, pady=0)
        hp_bars["p2_hp"].place(x=x+x_shift, y=y+size+2)
        string_var = ""
        if hero.status_effects:
            for effect in hero.status_effects:
                string_var += f"{effect[0].replace("_", " ").title()}: {effect[1]}\n"
            string_var = string_var[:-1]
        else:
            string_var = "None"
        status_effects[hero.name] = tk.StringVar()
        status_effects[hero.name].set(string_var)
        status_labels["p2_fx"] = tk.Label(combat_frame, image=bg_image, highlightbackground="#7d1f1f",
                                        highlightthickness=2, textvariable=status_effects[hero.name],
                                        font=("Dreaming Outloud Pro", 8, "normal"), fg="white",
                                        compound="center")
        status_labels["p2_fx"].place(x=x+x_shift, y=y+70, width=length+2, height=length)
        if len(current_party) > 2:
            x = 5
            y = y - 50
            bg_match_pil = bg_img_pil.crop((x, y, x+size, y+size)).convert("RGBA")
            char_3_bg = bg_match_pil.copy()
            char_3_fg = Image.open(f"assets\\icons\\combat_images\\{current_party[2].combat_icon}")
            char_3_fg = char_3_fg.resize((size, size), Image.Resampling.LANCZOS).convert("RGBA")
            char_3_bg.paste(char_3_fg, (0,0), mask=char_3_fg)
            global char_3_tk
            char_3_tk = ImageTk.PhotoImage(char_3_bg)
            char_3_lb = tk.Label(combat_frame, image=char_3_tk, borderwidth=0)
            char_3_lb.place(x=x, y=y, width=size, height=size)
            hero = current_party[2]
            hp_bg_imgs["p3"] = ImageTk.PhotoImage(HealthBar(hero.health, hero.max_health))
            hp = f"{hero.health}/{hero.max_health}"
            hp_bars["p3_hp"] = tk.Label(combat_frame, image=hp_bg_imgs["p3"], text=hp, compound="center",
                                        highlightbackground="black", highlightthickness=1, bd=0, padx=0, pady=0)
            hp_bars["p3_hp"].place(x=x+x_shift, y=y+size+2)
            string_var = ""
            if hero.status_effects:
                for effect in hero.status_effects:
                    string_var += f"{effect[0].replace("_", " ").title()}: {effect[1]}\n"
                string_var = string_var[:-1]
            else:
                string_var = "None"
            status_effects[hero.name] = tk.StringVar()
            status_effects[hero.name].set(string_var)
            status_labels["p3_fx"] = tk.Label(combat_frame, image=bg_image, highlightbackground="#7d1f1f",
                                            highlightthickness=2, textvariable=status_effects[hero.name],
                                            font=("Dreaming Outloud Pro", 8, "normal"), fg="white",
                                            compound="center")
            status_labels["p3_fx"].place(x=x+x_shift, y=y+70, width=length+2, height=length)
            if len(current_party) > 3:
                x = 455
                y = y + 60
                bg_match_pil = bg_img_pil.crop((x, y, x+size, y+size)).convert("RGBA")
                char_4_bg = bg_match_pil.copy()
                char_4_fg = Image.open(f"assets\\icons\\combat_images\\{current_party[3].combat_icon}")
                char_4_fg = char_4_fg.resize((size, size), Image.Resampling.LANCZOS).convert("RGBA")
                char_4_bg.paste(char_4_fg, (0,0), mask=char_4_fg)
                global char_4_tk
                char_4_tk = ImageTk.PhotoImage(char_4_bg)
                char_4_lb = tk.Label(combat_frame, image=char_4_tk, borderwidth=0)
                char_4_lb.place(x=x, y=y, width=size, height=size)
                hero = current_party[3]
                hp_bg_imgs["p4"] = ImageTk.PhotoImage(HealthBar(hero.health, hero.max_health))
                hp = f"{hero.health}/{hero.max_health}"
                hp_bars["p4_hp"] = tk.Label(combat_frame, image=hp_bg_imgs["p4"], text=hp, compound="center",
                                            highlightbackground="black", highlightthickness=1, bd=0, padx=0, pady=0)
                hp_bars["p4_hp"].place(x=x+x_shift, y=y+size-1)
                string_var = ""
                if hero.status_effects:
                    for effect in hero.status_effects:
                        string_var += f"{effect[0].replace("_", " ").title()}: {effect[1]}\n"
                    string_var = string_var[:-1]
                else:
                    string_var = "None"
                status_effects[hero.name] = tk.StringVar()
                status_effects[hero.name].set(string_var)
                status_labels["p4_fx"] = tk.Label(combat_frame, image=bg_image, highlightbackground="#7d1f1f",
                                                highlightthickness=2, textvariable=status_effects[hero.name],
                                                font=("Dreaming Outloud Pro", 8, "normal"), fg="white",
                                                compound="center")
                status_labels["p4_fx"].place(x=x+x_shift, y=y+67, width=length+2, height=length)

    # Create enemy images on matched backgrounds, HP bars, and status effect labels
    x = 240
    y = 50
    size = 150
    global enemy_hp_bars
    enemy_hp_bars = {}
    global enemy_status_labels
    enemy_status_labels = {}
    global enemy_status_effects
    enemy_status_effects = {}

    bg_match_pil = bg_img_pil.crop((x, y, x+size, y+size)).convert("RGBA")
    enemy_1_bg = bg_match_pil.copy()
    enemy_1_fg = Image.open(f"assets\\icons\\combat_images\\{enemies[0]["image"]}")
    enemy_1_fg = enemy_1_fg.resize((size, size), Image.Resampling.LANCZOS).convert("RGBA")
    enemy_1_bg.paste(enemy_1_fg, (0,0), mask=enemy_1_fg)
    global enemy_1_tk
    enemy_1_tk = ImageTk.PhotoImage(enemy_1_bg)
    enemy_1_lb = tk.Label(combat_frame, image=enemy_1_tk, borderwidth=0)
    enemy_1_lb.place(x=x, y=y, width=size, height=size)
    enemy = enemies[0]
    hp_bg_imgs["e1"] = ImageTk.PhotoImage(HealthBar(enemy["health"], enemy["max_health"], length))
    hp = f"{enemy["health"]}/{enemy["max_health"]}"
    enemy_hp_bars["e1_hp"] = tk.Label(combat_frame, image=hp_bg_imgs["e1"], text=hp, compound="center",
                                highlightbackground="black", highlightthickness=1, bd=0, padx=0, pady=0)
    enemy_hp_bars["e1_hp"].place(x=x+x_shift, y=y+size+2)
    string_var = ""
    if enemy["status_effects"]:
        for effect in enemy["status_effects"]:
            string_var += f"{effect[0].replace("_", " ").title()}: {effect[1]}\n"
        string_var = string_var[:-1]
    else:
        string_var = "None"
    enemy_status_effects[enemy["name"]] = tk.StringVar()
    enemy_status_effects[enemy["name"]].set(string_var)
    enemy_status_labels["p1_fx"] = tk.Label(combat_frame, image=bg_image, highlightbackground="#7d1f1f",
                                    highlightthickness=2, textvariable=enemy_status_effects[enemy["name"]],
                                    font=("Dreaming Outloud Pro", 8, "normal"), fg="white",
                                    compound="center")
    enemy_status_labels["p1_fx"].place(x=x+x_shift, y=y+70, width=length+2, height=length)
    if len(enemies) > 1:
        x = 390
        y = 60
        bg_match_pil = bg_img_pil.crop((x, y, x+size, y+size)).convert("RGBA")
        enemy_2_bg = bg_match_pil.copy()
        enemy_2_fg = Image.open(f"assets\\icons\\combat_images\\{enemies[1]["image"]}")
        enemy_2_fg = enemy_2_fg.resize((size, size), Image.Resampling.LANCZOS).convert("RGBA")
        enemy_2_bg.paste(enemy_2_fg, (0,0), mask=enemy_2_fg)
        global enemy_2_tk
        enemy_2_tk = ImageTk.PhotoImage(enemy_2_bg)
        enemy_2_lb = tk.Label(combat_frame, image=enemy_2_tk, borderwidth=0)
        enemy_2_lb.place(x=x, y=y, width=size, height=size)
        enemy = enemies[1]
        hp_bg_imgs["e2"] = ImageTk.PhotoImage(HealthBar(enemy["health"], enemy["max_health"], length))
        hp = f"{enemy["health"]}/{enemy["max_health"]}"
        enemy_hp_bars["e2_hp"] = tk.Label(combat_frame, image=hp_bg_imgs["e2"], text=hp, compound="center",
                                    highlightbackground="black", highlightthickness=1, bd=0, padx=0, pady=0)
        enemy_hp_bars["e2_hp"].place(x=x+x_shift, y=y+size+2)
        string_var = ""
        if enemy["status_effects"]:
            for effect in enemy["status_effects"]:
                string_var += f"{effect[0].replace("_", " ").title()}: {effect[1]}\n"
            string_var = string_var[:-1]
        else:
            string_var = "None"
        enemy_status_effects[enemy["name"]] = tk.StringVar()
        enemy_status_effects[enemy["name"]].set(string_var)
        enemy_status_labels["p2_fx"] = tk.Label(combat_frame, image=bg_image, highlightbackground="#7d1f1f",
                                        highlightthickness=2, textvariable=enemy_status_effects[enemy["name"]],
                                        font=("Dreaming Outloud Pro", 8, "normal"), fg="white",
                                        compound="center")
        enemy_status_labels["p2_fx"].place(x=x+x_shift, y=y+70, width=length+2, height=length)
        if len(enemies) > 2:
            x = 90
            y = 40
            bg_match_pil = bg_img_pil.crop((x, y, x+size, y+size)).convert("RGBA")
            enemy_3_bg = bg_match_pil.copy()
            enemy_3_fg = Image.open(f"assets\\icons\\combat_images\\{enemies[2]["image"]}")
            enemy_3_fg = enemy_3_fg.resize((size, size), Image.Resampling.LANCZOS).convert("RGBA")
            enemy_3_bg.paste(enemy_3_fg, (0,0), mask=enemy_3_fg)
            global enemy_3_tk
            enemy_3_tk = ImageTk.PhotoImage(enemy_3_bg)
            enemy_3_lb = tk.Label(combat_frame, image=enemy_3_tk, borderwidth=0)
            enemy_3_lb.place(x=x, y=y, width=size, height=size)
            enemy = enemies[2]
            hp_bg_imgs["e3"] = ImageTk.PhotoImage(HealthBar(enemy["health"], enemy["max_health"], length))
            hp = f"{enemy["health"]}/{enemy["max_health"]}"
            enemy_hp_bars["e3_hp"] = tk.Label(combat_frame, image=hp_bg_imgs["e3"], text=hp, compound="center",
                                        highlightbackground="black", highlightthickness=1, bd=0, padx=0, pady=0)
            enemy_hp_bars["e3_hp"].place(x=x+x_shift, y=y+size+2)
            string_var = ""
            if enemy["status_effects"]:
                for effect in enemy["status_effects"]:
                    string_var += f"{effect[0].replace("_", " ").title()}: {effect[1]}\n"
                string_var = string_var[:-1]
            else:
                string_var = "None"
            enemy_status_effects[enemy["name"]] = tk.StringVar()
            enemy_status_effects[enemy["name"]].set(string_var)
            enemy_status_labels["p3_fx"] = tk.Label(combat_frame, image=bg_image, highlightbackground="#7d1f1f",
                                            highlightthickness=2, textvariable=enemy_status_effects[enemy["name"]],
                                            font=("Dreaming Outloud Pro", 8, "normal"), fg="white",
                                            compound="center")
            enemy_status_labels["p3_fx"].place(x=x+x_shift, y=y+70, width=length+2, height=length)
            if len(enemies) > 3:
                x = 540
                y = 80
                bg_match_pil = bg_img_pil.crop((x, y, x+size, y+size)).convert("RGBA")
                enemy_4_bg = bg_match_pil.copy()
                enemy_4_fg = Image.open(f"assets\\icons\\combat_images\\{enemies[3]["image"]}")
                enemy_4_fg = enemy_4_fg.resize((size, size), Image.Resampling.LANCZOS).convert("RGBA")
                enemy_4_bg.paste(enemy_4_fg, (0,0), mask=enemy_4_fg)
                global enemy_4_tk
                enemy_4_tk = ImageTk.PhotoImage(enemy_4_bg)
                enemy_4_lb = tk.Label(combat_frame, image=enemy_4_tk, borderwidth=0)
                enemy_4_lb.place(x=x, y=y, width=size, height=size)
                enemy = enemies[3]
                hp_bg_imgs["e4"] = ImageTk.PhotoImage(HealthBar(enemy["health"], enemy["max_health"], length))
                hp = f"{enemy["health"]}/{enemy["max_health"]}"
                enemy_hp_bars["e4_hp"] = tk.Label(combat_frame, image=hp_bg_imgs["e4"], text=hp, compound="center",
                                            highlightbackground="black", highlightthickness=1, bd=0, padx=0, pady=0)
                enemy_hp_bars["e4_hp"].place(x=x+x_shift, y=y+size+2)
                string_var = ""
                if enemy["status_effects"]:
                    for effect in enemy["status_effects"]:
                        string_var += f"{effect[0].replace("_", " ").title()}: {effect[1]}\n"
                    string_var = string_var[:-1]
                else:
                    string_var = "None"
                enemy_status_effects[enemy["name"]] = tk.StringVar()
                enemy_status_effects[enemy["name"]].set(string_var)
                enemy_status_labels["p4_fx"] = tk.Label(combat_frame, image=bg_image, highlightbackground="#7d1f1f",
                                                highlightthickness=2, textvariable=enemy_status_effects[enemy["name"]],
                                                font=("Dreaming Outloud Pro", 8, "normal"), fg="white",
                                                compound="center")
                enemy_status_labels["p4_fx"].place(x=x+x_shift, y=y+70, width=length+2, height=length)

    # Hide all status effects windows
    for label in status_labels.values():
        label.lower()
    for label in enemy_status_labels.values():
        label.lower()

    # Create character/enemy HP bar and status effects toggle button
    hp_toggle = tk.Button(combat_frame, bg="#004BA8", activebackground="#003B84",
                          font=("Dreaming Outloud Pro", 8, "normal"), text="HP Bars",
                          command=ToggleHPBars)
    status_toggle = tk.Button(combat_frame, bg="#00A0A8", activebackground="#007C82",
                          font=("Dreaming Outloud Pro", 8, "normal"), text="Status Effects",
                          command=ToggleStatuses)
    hp_toggle.place(x=10, y= 40, width=55, height=20)
    status_toggle.place(x=10, y=10, width=80, height=20)

    # Create the action log frame
    log_frame = tk.Frame(parent, highlightbackground="#7d1f1f", highlightcolor="#7d1f1f",
                           highlightthickness=3)
    log_frame.place(relx=.5, rely=.91, width=692, height=100, anchor="center")
    log_bg_label_l = tk.Label(log_frame, image=bg_image, bd=0)
    log_bg_label_r = tk.Label(log_frame, image=bg_image, bd=0)
    log_bg_label_l.place(x=0, y=0, relheight=1)
    log_bg_label_r.place(x=261, y=0, relheight=1)

    global log_event_1
    global log_event_2
    global log_event_3
    global log_event_4
    log_event_1 = tk.StringVar()
    log_event_2 = tk.StringVar()
    log_event_3 = tk.StringVar()
    log_event_4 = tk.StringVar()

    log_line_1 = tk.Label(log_frame, anchor="w", fg="white", bg="#3b3b3b",
                        highlightthickness=1, highlightbackground="black",
                        font=("Batang", 10, "bold"), textvariable=log_event_1)
    log_line_2 = tk.Label(log_frame, anchor="w", fg="white", bg="#3b3b3b",
                        highlightthickness=1, highlightbackground="black",
                        font=("Batang", 10, "bold"), textvariable=log_event_2)
    log_line_3 = tk.Label(log_frame, anchor="w", fg="white", bg="#3b3b3b",
                        highlightthickness=1, highlightbackground="black",
                        font=("Batang", 10, "bold"), textvariable=log_event_3)
    log_line_4 = tk.Label(log_frame, anchor="w", fg="white", bg="#3b3b3b",
                        highlightthickness=1, highlightbackground="black",
                        font=("Batang", 10, "bold"), textvariable=log_event_4)

    log_line_1.place(x=9, y=7, width=668, height=20)
    log_line_2.place(x=9, y=27, width=668, height=20)
    log_line_3.place(x=9, y=47, width=668, height=20)
    log_line_4.place(x=9, y=67, width=668, height=20)

    # Create UI frame
    ui_frame = tk.Frame(parent, highlightbackground="#7d1f1f", highlightcolor="#7d1f1f",
                           highlightthickness=3)
    ui_frame.place(relx=.5, rely=.13, width=692, height=150, anchor="center")
    global ui_bg_label_l
    global ui_bg_label_r
    ui_bg_label_l = tk.Label(ui_frame, image=bg_image, bd=0)
    ui_bg_label_r = tk.Label(ui_frame, image=bg_image, bd=0)
    ui_bg_label_l.place(x=0, y=0, relheight=1)
    ui_bg_label_r.place(x=261, y=0, relheight=1)

    # Establish UI ui_notebook style
    style.theme_use("default")
    style.configure(
        "TNotebook",
        tabposition="wn",
        background="#7d1f1f",
        borderwidth=1,
    )

    # Establish UI ui_notebook tab style
    style.configure(
        "TNotebook.Tab",
        width=13,
        padding=[5, 24],
        background="#454545",
        foreground="black",
        font=("Batang", 10, "bold italic")
    )
    style.map(
        "TNotebook.Tab",
        background=[
            ("selected", "#5c5c5c"),
            ("active", "#5c5c5c")
        ]
    )

    # Remove the focus element from the tab layout
    style.layout("TNotebook.Tab", [
        ('Notebook.tab', {'sticky': 'nswe', 'children': [
            ('Notebook.padding', {'side': 'top', 'sticky': 'nswe', 'children': [
                ('Notebook.label', {'side': 'top', 'sticky': 'nswe'})
            ]})
        ]})
    ])

    # Establish UI notebook frames style
    style.configure(
    "TFrame",
    background="#454545",
    borderwidth=3,
    relief="groove"
)

    # Create UI notebook
    ui_notebook = ttk.Notebook(ui_frame, takefocus=False)
    ui_notebook.place(relx=.5, rely=.5, anchor="center", relwidth=.97, relheight=.9)

    # Create frames for each tab
    actions_frame = ttk.Frame(ui_notebook, style="TFrame")
    items_frame = ttk.Frame(ui_notebook, style="TFrame")

    # Add tabs
    ui_notebook.add(actions_frame, text="    Actions")
    ui_notebook.add(items_frame, text="       Items")

    # Give focus to active UI notebook frame automatically
    def on_tab_changed(event):
        notebook = event.widget
        selected_tab = notebook.select()
        frame = notebook.nametowidget(selected_tab)
        frame.focus_set()  # or focus a specific widget inside it


    ui_notebook.bind("<<NotebookTabChanged>>", on_tab_changed)

    # Create basic actions buttons for Actions frame
    basic_label = tk.Label(actions_frame, bg="#454545", text="Basic", anchor="e",
                           font=("Dreaming Outloud Pro", 12, "italic"))
    actions_label = tk.Label(actions_frame, bg="#454545", text="Actions", anchor="e",
                           font=("Dreaming Outloud Pro", 12, "italic"))
    actions_divider = tk.Label(actions_frame, bg="#1F1F1F")
    attack_button = tk.Button(actions_frame, bg="#870000", activebackground="#760000",
                              font=("Dreaming Outloud Pro", 12, "bold"), text="Attack",
                              command=lambda: player_action.set("attack"))
    flee_button = tk.Button(actions_frame, bg="#877000", activebackground="#756100",
                              font=("Dreaming Outloud Pro", 12, "bold"), text="Flee",
                              command=lambda: player_action.set("flee"))
    do_nothing_label = tk.Label(actions_frame, bg="#898989", text="Do nothing for:",
                                font=("Dreaming Outloud Pro", 12, "bold"), bd=2,
                                relief="raised")
    do_nothing_1s = tk.Button(actions_frame, bg="#898989", activebackground="#A5A5A5",
                              text="1s", font=("Dreaming Outloud Pro", 12, "bold"),
                              command=lambda: player_action.set("dn1s"))
    do_nothing_3s = tk.Button(actions_frame, bg="#898989", activebackground="#A5A5A5",
                              text="3s", font=("Dreaming Outloud Pro", 12, "bold"),
                              command=lambda: player_action.set("dn3s"))
    do_nothing_5s = tk.Button(actions_frame, bg="#898989", activebackground="#A5A5A5",
                              text="5s", font=("Dreaming Outloud Pro", 12, "bold"),
                              command=lambda: player_action.set("dn5s"))

    basic_label.place(x=20, y=42, width=60, height=20)
    actions_label.place(x=20, y=62, width=60, height=20)
    actions_divider.place(x=85, y=16, width=2, height=97)
    attack_button.place(x=95, y=12, width=70, height=50)
    flee_button.place(x=169, y=12, width=70, height=50)
    do_nothing_label.place(x=95, y=67, width=144, height=25)
    do_nothing_1s.place(x=95, y=92, width=48, height=25)
    do_nothing_3s.place(x=143, y=92, width=48, height=25)
    do_nothing_5s.place(x=191, y=92, width=48, height=25)

    # Create abilities buttons for Actions frame
    abilities_label = tk.Label(actions_frame, bg="#454545", text="Abilities", anchor="e",
                           font=("Dreaming Outloud Pro", 12, "italic"))
    actions_divider = tk.Label(actions_frame, bg="#1F1F1F")

    abilities_label.place(x=270, y=52, width=60, height=20)
    actions_divider.place(x=335, y=16, width=2, height=97)

    if False: # Checks if the character whose turn it is has anya abilites
        print("Need to loop through abilities and create buttons here...")
    else:
        no_abilities_label_1 = tk.Label(actions_frame, bg="#454545", text="This character",
                                      anchor="w", font=("Dreaming Outloud Pro", 12, "italic"))
        no_abilities_label_2 = tk.Label(actions_frame, bg="#454545", text="has no abilities...",
                                      anchor="w", font=("Dreaming Outloud Pro", 12, "italic"))
        no_abilities_label_1.place(x=345, y=42, width=200, height=20)
        no_abilities_label_2.place(x=345, y=62, width=200, height=20)

    # Create buttons for Items frame


    # Create buttons for Abilities frame


def TurnOrder(parent, current_party, enemies, turn_timers):
    turn_timers = turn_timers
    global combat_active
    combat_active = True
    global turn_banner_text
    party_names = []
    for char in current_party:
        party_names.append(char.name)

    # As long as the combat is active, iterate through turns. This will be where the code execution
    # lives until the end of the combat.
    while combat_active:
        turn_timers.sort(key=lambda x: x[0])
        # Until the next turn timer hits zero seconds, decrement each turn timer by 0.1 sec
        while turn_timers[0][0] > 0:
            for turn in turn_timers:
                turn[0] = round(turn[0] * 10) / 10 - 0.1 # rounds to nearest 0.1 decimal then subtracts 0.1
        name = "".join(c for c in turn_timers[0][1] if not c.isdigit()).rstrip().title()
        turn_banner_text.set(f"It is {name}'s turn")
        turn_banner.place_configure(width=150 + (len(name) * 9))
        # Check if the next turn is a party member or a monster
        if turn_timers[0][1] in party_names:
            for i, char in enumerate(current_party):
                if char.name == turn_timers[0][1]:
                    active_char = i
            action_info = PlayerTurn(parent, active_char, current_party, enemies) # type: ignore
            player_turn = True
        else:
            for i, monster in enumerate(enemies):
                if monster["name"] == turn_timers[0][1]:
                    active_monster = i
            action_info = EnemyTurn(parent, active_monster, current_party, enemies) # type: ignore
            player_turn = False

        # Check if combat has ended due to premature window close
        if not combat_active:
            return
        # Check if the combat has ended due to the player fleeing
        elif player_action.get() == "flee":
            combat_active = False # type: ignore
            UpdateLog("You have fled combat.")
            EndCombat(parent, "You fled combat.")
        # If combat is active, players/monsters are still alive, and the player did not flee,
        # execute the character's next action
        else:
            PerformTurnActions(parent, current_party, enemies, action_info, player_turn)
            # Check if the combat ended due to all monsters being dead
            if all(monster["health"] <= 0 for monster in enemies):
                combat_active = False
                UpdateLog("You have defeated all enemies!") # need to create an ending screen to exit combat
                EndCombat(parent, "You have defeated all enemies!")
            # Check if the combat ended due to all characters being dead
            elif all(char.health <= 0 for char in current_party):
                combat_active = False
                UpdateLog("You have been defeated!") # need to create an ending screen to exit combat
                EndCombat(parent, "You have been defeated!")


# active_char is the index of the active character in the current party
def PlayerTurn(parent, active_char, current_party, enemies):
    parent.wait_variable(player_action) # waits for the player to click a button
    # Check if the game has been closed afer the wait is released
    if not combat_active:
        return {}
    
    action_info = {
            "actor": current_party[active_char].name,
            "target": enemies[0]["name"],
            "action": player_action.get()
        }
    
    return action_info



# active_monster is the index of the active moster in the current enemies list
def EnemyTurn(parent, active_monster, current_party, enemies):
    # Hide the UI notebook and create a new button to execute the monster's turn
    ui_bg_label_l.lift()
    ui_bg_label_r.lift()
    monster_action.set("waiting")
    if "pass_turn_btn" not in globals():
        pass_turn_btn = tk.Button(ui_frame, bg="#00873D", activebackground="#006B30",
                                  font=("Dreaming Outloud Pro", 12, "bold"), text="Enemy Action",
                                  command=lambda: monster_action.set("taken"))
        pass_turn_btn.place(relx=.5, rely=.5, anchor="center")
    else:
        pass_turn_btn.place(relx=.5, rely=.5, anchor="center") # type: ignore
    
    # Wait for the player's input to execute the monster's action
    parent.wait_variable(monster_action)
    # Check if the game has been closed afer the wait is released
    if not combat_active:
        return {}
    
    # Randomly select an action for the monster to take, as well as a target
    action_options = [skill for skill in enemies[active_monster]["skills"]]
    action_options.append("attack")
    action = random.choice(action_options)
    target = random.choice(current_party).name
    actor = enemies[active_monster]["name"]
    action_info = {
        "actor": actor,
        "target": target,
        "action": action
    }

    # Remove the pass turn button and redisplay the standard UI
    pass_turn_btn.place_forget() # type: ignore
    ui_bg_label_l.lower()
    ui_bg_label_r.lower()

    return action_info


# Perform actual calculations for the effects of the action taken
def PerformTurnActions(parent, current_party, enemies, action_info, player_turn):
    # Check if the game has been closed afer the wait is released
    if not combat_active:
        return
    
    global image
    
    # Check if it is the player's turn
    if player_turn:
        # Set active hero via its index
        actor = current_party[0]
        for i, hero in enumerate(current_party):
            if hero.name == action_info["actor"]:
                actor = current_party[i]
        # Set the target via its index
        target = enemies[0]
        target_i = 0
        for i, enemy in enumerate(enemies):
            if enemy["name"] == action_info["target"]:
                target = enemies[i]
                target_i = i + 1
        # Set the action being performed
        action = action_info["action"]

        # Perform the chosen action
        if action == "dn1s":
            turn_timers[0][0] += 1
            UpdateLog(f"{actor.name} did nothing for 1 second.")
        elif action == "dn3s":
            turn_timers[0][0] += 3
            UpdateLog(f"{actor.name} did nothing for 3 seconds.")
        elif action == "dn5s":
            turn_timers[0][0] += 5
            UpdateLog(f"{actor.name} did nothing for 5 seconds.")
        elif action == "attack":
            hit_chance = actor.accuracy * (100 - target["phys_res"]) /10000
            if random.random() <= hit_chance:
                damage_raw = random.randint(math.ceil(actor.damage / 10), actor.damage)
                damage = math.ceil(damage_raw * (1 - target["phys_res"] / 100))
                target["health"] -= damage
                hp_bg_imgs[f"e{target_i}"] = ImageTk.PhotoImage(HealthBar(target["health"],
                                                                          target["max_health"], length))
                text = f"{target["health"]}/{target["max_health"]}"
                enemy_hp_bars[f"e{target_i}_hp"].config(image=hp_bg_imgs[f"e{target_i}"], text=text)
                UpdateLog(f"{actor.name} hit {target["name"]} for {damage} damage!")
            else:
                UpdateLog(f"{actor.name} tried to hit {target["name"]}, but missed.")
            turn_timers[0][0] += actor.speed

    # Otherwise it must be an enemy's turn
    else:
        # Set the active enemy via its index
        actor = {}
        for i, enemy in enumerate(enemies):
            if enemy["name"] == action_info["actor"]:
                actor = enemies[i]
        # Set the target via its index
        target = current_party[0]
        target_i = 0
        for i, hero in enumerate(current_party):
            if hero.name == action_info["target"]:
                target = current_party[i]
                target_i = i + 1
        # Set the action being performed
        action = action_info["action"]

        # Perform the chosen action
        if action == "attack":
            hit_chance = actor["accuracy"] * (100 - target.phys_res) / 10000
            if random.random() <= hit_chance:
                damage_raw = random.randint(math.ceil(actor["max_damage"] / 10), actor["max_damage"])
                damage = math.ceil(damage_raw * (1 - target.phys_res / 100))
                target.health -= damage
                hp_bg_imgs[f"p{target_i}"] = ImageTk.PhotoImage(HealthBar(target.health, target.max_health, length))
                text = f"{target.health}/{target.max_health}"
                hp_bars[f"p{target_i}_hp"].config(image=hp_bg_imgs[f"p{target_i}"], text=text)
                UpdateLog(f"{actor["name"]} hit {target.name} for {damage} damage!")
            else:
                UpdateLog(f"{actor["name"]} tried to hit {target.name}, but missed.")
            turn_timers[0][0] += actor["speed"]


def UpdateLog(event: str):
    global log_event_1
    global log_event_2
    global log_event_3
    global log_event_4
    log_event_4.set(log_event_3.get()) # type: ignore
    log_event_3.set(log_event_2.get()) # type: ignore
    log_event_2.set(log_event_1.get()) # type: ignore
    log_event_1.set(event) # type: ignore


def ToggleHPBars():
    global hp_toggled
    if hp_toggled: # type: ignore
        for label in hp_bars.values():
            label.lower()
        for label in enemy_hp_bars.values():
            label.lower()
        hp_toggled = False
    else: # if they are already toggled off, do this:
        for label in hp_bars.values():
            label.lift()
        for label in enemy_hp_bars.values():
            label.lift()
        hp_toggled = True


def ToggleStatuses():
    global statuses_toggled
    if statuses_toggled: # type: ignore
        for label in status_labels.values():
            label.lower()
        for label in enemy_status_labels.values():
            label.lower()
        statuses_toggled = False
    else: # if they are already toggled off, do this:
        for label in status_labels.values():
            label.lift()
        for label in enemy_status_labels.values():
            label.lift()
        statuses_toggled = True


def HealthBar(health, max_health, width=80, height=15):
    # Create base image
    img = Image.new("RGB", (width, height), "#358A38")  # dark green background
    draw = ImageDraw.Draw(img)

    # Calculate bar width
    ratio = max(0, min(health / max_health, 1))  # clamp between 0 and 1
    bar_width = int(width * ratio)

    # Draw light green foreground bar
    draw.rectangle([0, 0, bar_width, height], fill="#03c409") # light green fg

    return img


# Need to pass the result of the combat to this function so that it can determine the outcome and either deduct
# gold for a loss or assign rewards for a victory, then destroy the combat widgets and return to main UI
def EndCombat(parent, result):
    combat_frame.destroy()
    ui_frame.destroy()
    log_frame.destroy()
    for frame in parent.place_slaves():
        frame.lift()
        if frame.winfo_name() == "ui_frame":
            frame.focus_set()
    global combat_result
    combat_result.set(result) # type: ignore

# This is a condition to break the tkinter pause if the window is closed during combat
def on_close(parent):
    global combat_active
    combat_active = False
    player_action.set("closed")  # type: ignore # release wait_variable
    monster_action.set("closed")  # type: ignore # release wait_variable
    parent.destroy()

