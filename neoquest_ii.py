import tkinter as tk
from tkinter import font, ttk
from PIL import Image, ImageTk
import random
from icons import LoadIcons, CollisionReport, MapDefaultTile, PortalsReport, RenderRohane
import map_generator
import character_data
import combat
import npc_conversations

raw_maps = map_generator.all_maps
map_default_tile:str = "blank_tile_icon"

# Convert the raw dictionary to a readable dictionary with tuples as the coordinate keys
maps = {
    map_name: {
        tuple(map(int, coords.split(","))): tile
        for coords, tile in map_data.items()
    }
    for map_name, map_data in raw_maps.items()
}

current_map_name = "western_meridell"
current_map = maps[current_map_name]
coords = [0, 0]
collision_list: list[str] = []
portals_dict:dict = {}
dest_coords = [0, 0] # These are the coords rohane will go to when enasdftering a new map
facing = "east" # Direction rohane is facing
travel_mode = "normal" # Determines the likelihood of combat encounters
c_data_widgets:dict = {}
npc_was_near = False


def UpdateView(coords, current_map):
    global visible_cells
    
    # Restore UI frames in case combat or NPC interaction lowered them
    for frame in root.place_slaves():
        frame.tkraise(window_bg_label)

    for dy in range(9):
        for dx in range(9):
            current_tile = [coords[0]-4+dx,coords[1]-4+dy] # coordinates based on center tile coords
            try:
                visible_cells[8-dy][dx]['image'] = icon_dict[current_map[tuple(current_tile)]]
            except Exception as e:
                visible_cells[8-dy][dx]['image'] = icon_dict[map_default_tile]
    
    # Update the "rohane_layered_icon" tkinter icon before displaying it
    base_tile = current_map[tuple(coords)] # type: ignore
    RenderRohane(root, base_tile, facing)
    visible_cells[4][4]['image'] = icon_dict["rohane_layered_icon"]

    # As a final action before waiting for the next player input, give focus to the UI frame
    ui_frame.focus_set()


def Move(direction: str):
    global coords
    global facing
    new_coords = coords[:]
    if direction == "n":
        new_coords[1] += 1
    elif direction == "ne":
        new_coords[0] += 1
        new_coords[1] += 1
        facing = "east"
    elif direction == "e":
        new_coords[0] += 1
        facing = "east"
    elif direction == "se":
        new_coords[0] += 1
        new_coords[1] -= 1
        facing = "east"
    elif direction == "s":
        new_coords[1] -= 1
    elif direction == "sw":
        new_coords[0] -= 1
        new_coords[1] -= 1
        facing = "west"
    elif direction == "w":
        new_coords[0] -= 1
        facing = "west"
    elif direction == "nw":
        new_coords[0] -= 1
        new_coords[1] += 1
        facing = "west"

    # Check if destination tile has collision
    try:
        if current_map[tuple(new_coords)] in collision_list:
            UpdateActionLog("You can't walk through solid objects...")
        # Check if moving diagonally would be stepping between two collision tiles
        elif (current_map[(new_coords[0],coords[1])] in collision_list
              and current_map[(coords[0],new_coords[1])] in collision_list):
            UpdateActionLog("You can't slip between solid objects...")
        else:
            coords = new_coords[:]
    except Exception as er:
        UpdateActionLog("You can't go there. It's off-map.")

    # Update the current icon that Rohane occupies (example: "grs_icon")
    current_icon = current_map[tuple(coords)]
    
    # Check if the destination tile is a portal to a new map
    loaded_new_map = False
    if current_icon in portals_dict:
        new_map_name = portals_dict[current_icon][0]
        current_map_formatted = current_map_name.replace("_", " ").title()
        new_map_formatted = new_map_name.replace("_", " ").title()
        UpdateActionLog(f"You left {current_map_formatted} and entered {new_map_formatted}.")
        NewMap(portals_dict[current_icon][0],
               portals_dict[current_icon][1])
        UpdateUI()
        loaded_new_map = True

    UpdateView(coords, current_map)
    
    # Check if any surrounding tiles have conversational NPCs
    surrounding_tiles:list[str] = []
    for dx in range(-1, 2):
        for dy in range(-1, 2):
            try:
                surrounding_tiles.append(current_map[tuple([coords[0]+dx, coords[1]+dy])])
            except:
                pass
    global npc_was_near
    nearby_npc = []
    for tile in surrounding_tiles:
        if tile in map_generator.all_maps_conversations[current_map_name]:
            nearby_npc.append(tile.split("_")[0])
    if nearby_npc:
        UpdateUI(nearby_npc)
        npc_was_near = True
    elif npc_was_near:
        UpdateUI()
        npc_was_near = False
    else:
        npc_was_near = False

    
    # If you just entered a new map, skip checking for combat immediately. This prevents errors as checking
    # for combat would use the portal tile which has no possible encounters
    if loaded_new_map:
        return

    # Check if an encounter occurs and initiate combat if so. Initiate an encounter immediately
    # no matter what if the tile is a "bossfight" tile.
    danger_level = map_generator.map_danger_levels[current_map_name]
    if "bossfight" in current_icon:
        danger_level = -1
        encounter_chance = -1
        UpdateActionLog("You entered a boss fight!")
        for frame in root.place_slaves():
            frame.lower()
        combat.InitiateCombat(root, character_data.current_party, danger_level,
                              map_generator.all_maps_encounters[current_map_name][current_icon])
        UpdateCharacterDataFrame()
    elif travel_mode == "normal":
        encounter_chance = danger_level/100
    elif map_generator.map_danger_levels[current_map_name] < 25:
        encounter_chance = danger_level*4/100
    else:
        encounter_chance = 1
    if random.random() <= encounter_chance:
        UpdateActionLog("You encountered a monster!")
        for frame in root.place_slaves():
            frame.lower()
        combat.InitiateCombat(root, character_data.current_party, danger_level,
                              map_generator.all_maps_encounters[current_map_name][current_icon])
        UpdateActionLog(combat.combat_result.get()) # type: ignore
        try:
            UpdateCharacterDataFrame()
        except Exception as e:
            print(e)


def NewMap(map_name: str, dest_coords: list):
    global current_map
    global coords
    global collision_list
    global icon_dict
    global map_default_tile
    global portals_dict
    global current_map_name
    current_map_name = map_name
    current_map = maps[map_name]
    coords = dest_coords[:]
    icon_dict = LoadIcons(root, map_name)
    collision_list = CollisionReport()
    collision_list.append("blank_tile_icon")
    map_default_tile = MapDefaultTile()
    portals_dict = PortalsReport()
    UpdateUI()
    UpdateView(coords, current_map)


def UpdateUI(nearby_npc=None):
    # Destroy all existing buttons in the grid region
    for widget in ui_frame.grid_slaves():
        widget.destroy()

    # Destroy NPC conversation buttons if they exist
    global npc_buttons
    try:
        for button in npc_buttons:
            button.destroy()
    except:
        pass

    # Create UI buttons
    n_button = tk.Button(ui_frame, image=icon_dict["nav_n_icon"], borderwidth=0,
                         highlightthickness=0, command=lambda: Move("n"))
    ne_button = tk.Button(ui_frame, image=icon_dict["nav_ne_icon"], borderwidth=0,
                         highlightthickness=0, command=lambda: Move("ne"))
    e_button = tk.Button(ui_frame, image=icon_dict["nav_e_icon"], borderwidth=0,
                         highlightthickness=0, command=lambda: Move("e"))
    se_button = tk.Button(ui_frame, image=icon_dict["nav_se_icon"], borderwidth=0,
                         highlightthickness=0, command=lambda: Move("se"))
    s_button = tk.Button(ui_frame, image=icon_dict["nav_s_icon"], borderwidth=0,
                         highlightthickness=0, command=lambda: Move("s"))
    sw_button = tk.Button(ui_frame, image=icon_dict["nav_sw_icon"], borderwidth=0,
                         highlightthickness=0, command=lambda: Move("sw"))
    w_button = tk.Button(ui_frame, image=icon_dict["nav_w_icon"], borderwidth=0,
                         highlightthickness=0, command=lambda: Move("w"))
    nw_button = tk.Button(ui_frame, image=icon_dict["nav_nw_icon"], borderwidth=0,
                         highlightthickness=0, command=lambda: Move("nw"))

    # Place UI buttons on grid
    x = 40
    y = 100
    n_button.place(x=x+45, y=y)
    ne_button.place(x=x+90, y=y)
    e_button.place(x=x+90, y=y+45)
    se_button.place(x=x+90, y=y+90)
    s_button.place(x=x+45, y=y+90)
    sw_button.place(x=x, y=y+90)
    w_button.place(x=x, y=y+45)
    nw_button.place(x=x, y=y)

    # Bind the arrow keys to the NSEW buttons and QWAS keys to diagonals
    ui_frame.bind("<Up>", lambda event: n_button.invoke())
    ui_frame.bind("<Down>", lambda event: s_button.invoke())
    ui_frame.bind("<Right>", lambda event: e_button.invoke())
    ui_frame.bind("<Left>", lambda event: w_button.invoke())
    ui_frame.bind("<q>", lambda event: nw_button.invoke())
    ui_frame.bind("<w>", lambda event: ne_button.invoke())
    ui_frame.bind("<a>", lambda event: sw_button.invoke())
    ui_frame.bind("<s>", lambda event: se_button.invoke())

    # Create nav label behind compass buttons
    nav_img = Image.open("assets\\nav.gif").resize((135, 135), Image.Resampling.LANCZOS)
    nav_icon = ImageTk.PhotoImage(nav_img)
    nav_icon_label = tk.Label(ui_frame, image=nav_icon, width=135, height=135)
    nav_icon_label.image = nav_icon # type: ignore # prevents tkinter from garbage collecting
    nav_icon_label.place(x=x, y=y)
    ui_bg_label.lower()
    nav_icon_label.tkraise(ui_bg_label)

    # Create location disclaimer label and travel mode buttons
    x = 82
    global normal_mode_button
    global hunting_mode_button
    formatted_name = current_map_name.replace("_", " ").title()
    location_label = tk.Label(ui_frame, image=bg_image, text=f"You are in {formatted_name}.",
                              font=("Batang", 10, "bold"), anchor="center", fg="white", compound="center")
    location_label.place(relx=.5, y=57, relwidth = .95, height=20, anchor="center")
    travel_mode_label = tk.Label(ui_frame, image=bg_image, text="Travel:", fg="white",
                                 anchor="center", font=("Batang", 10, "bold"), compound="center")
    travel_mode_label.place(x=x, y=82, width=50, height=20, anchor="e")
    normal_mode_button = tk.Button(ui_frame, image=bg_image, text="Normal", anchor="center",
                                   font=("Batang", 10, "bold"), fg="#a6a6a6", state="normal",
                                   compound="center", command=lambda: SetTravelMode("normal"),
                                   relief="flat")
    normal_mode_button.place(x=x-2, y=82, width=52, height=20, anchor="w")
    hunting_mode_button = tk.Button(ui_frame, image=bg_image, text="Hunting", anchor="center",
                                   font=("Batang", 10, "bold"), fg="#0f8dd6", state="normal",
                                   compound="center", command=lambda: SetTravelMode("hunting"),
                                   relief="flat")
    hunting_mode_button.place(x=x+52, y=82, width=52, height=20, anchor="w")

    # If there is one or more NPCs in an adjacent tile, create a button to allow conversation with each
    if nearby_npc:
        npc_buttons = []
        dy = 0
        for npc in nearby_npc:
            label_font = font.Font(family="Batang", size=10, weight="bold")
            text = f"Talk to {npc.title()}"
            text_width = label_font.measure(text)
            button = tk.Button(ui_frame, image=bg_image, text=text, anchor="center",
                               font=("Batang", 10, "bold"), fg="#0f8dd6", state="normal",
                                compound="center", relief="flat", padx=0,
                                command=lambda npc_id=npc: StartNPCConversation(root, npc_id))
            button.place(relx=0.5, y=260 + dy, height=20, width=text_width + 10, anchor="center")
            npc_buttons.append(button)
            dy += 25
    

def SetTravelMode(mode:str):
    global travel_mode
    global normal_mode_button
    global hunting_mode_button
    travel_mode = mode
    if mode == "normal":
        if normal_mode_button.cget("fg") == "#a6a6a6": # type: ignore
            UpdateActionLog("Travel mode already set to \"Normal\".")
        else:
            UpdateActionLog("Set travel mode to \"Normal\".")
        normal_mode_button.config(fg="#a6a6a6") # type: ignore
        hunting_mode_button.config(fg="#0f8dd6") # type: ignore
    elif mode == "hunting":
        if hunting_mode_button.cget("fg") == "#a6a6a6": # type: ignore
            UpdateActionLog("Travel mode already set to \"Hunting\".")
        else:
            UpdateActionLog("Set travel mode to \"Hunting\".")
        normal_mode_button.config(fg="#0f8dd6") # type: ignore
        hunting_mode_button.config(fg="#a6a6a6") # type: ignore


def UpdateActionLog(event: str):
    global log_event_1
    global log_event_2
    global log_event_3
    global log_event_4
    log_event_4.set(log_event_3.get())
    log_event_3.set(log_event_2.get())
    log_event_2.set(log_event_1.get())
    log_event_1.set(event)


def UpdateCharacterDataFrame():
    # Destroy all current character data widgets
    global c_data_widgets
    for widget in c_data_frame.winfo_children():
        if str(widget) not in [".c_data_frame.c_data_bg_l", ".c_data_frame.c_data_bg_r"]:
            widget.destroy()
    for widget in c_data_widgets.values():
        widget.destroy()

    # Create and place new widgets for each character in the current party
    c_data_widgets["name_header"] = tk.Label(c_data_frame, anchor="center", image=bg_image, text="Name",
                                           font=("Batang", 12, "bold"), fg="white", compound="center")
    c_data_widgets["lvl_header"] = tk.Label(c_data_frame, anchor="center", image=bg_image, text="Level",
                                           font=("Batang", 12, "bold"), fg="white", compound="center")
    c_data_widgets["health_header"] = tk.Label(c_data_frame, anchor="center", image=bg_image, text="Health",
                                           font=("Batang", 12, "bold"), fg="white", compound="center")
    c_data_widgets["exp_header"] = tk.Label(c_data_frame, anchor="center", image=bg_image, text="Experience",
                                           font=("Batang", 12, "bold"), fg="white", compound="center")
    
    # Measure the width of the text, then size the label accordingly
    x_pos = 70
    label_font = font.Font(family="Batang", size=12, weight="bold")
    label_text = "Name"
    width = label_font.measure(label_text)
    c_data_widgets["name_header"].place(x=x_pos, y=5, width=width, height=20)
    label_text = "Level"
    width = label_font.measure(label_text)
    c_data_widgets["lvl_header"].place(x=x_pos+90, y=5, width=width, height=20)
    label_text = "Health"
    width = label_font.measure(label_text)
    c_data_widgets["health_header"].place(x=x_pos+210, y=5, width=width, height=20)
    label_text = "Experience"
    width = label_font.measure(label_text)
    c_data_widgets["exp_header"].place(x=x_pos+400, y=5, width=width, height=20)

    # Establish the style for the health and exp progress bars
    hp_bar_style = ttk.Style(c_data_frame)
    hp_bar_style.theme_use("default")
    hp_bar_style.configure(
        "Green.Horizontal.TProgressbar",
        troughcolor="#6db06f",
        background="#00ad05",
        bordercolor="#6db06f",
        lightcolor="#00ad05",
        darkcolor="#00ad05"
    )
    exp_bar_style = ttk.Style(c_data_frame)
    exp_bar_style.theme_use("default")
    exp_bar_style.configure(
        "Yellow.Horizontal.TProgressbar",
        troughcolor="#968629",
        background="#f5d000",
        bordercolor="#968629",
        lightcolor="#f5d000",
        darkcolor="#f5d000"
    )

    dy = -20
    for i, character in enumerate(character_data.current_party):
        dy += 20
        c_data_widgets[f"c_{i+1}_name"] = tk.Label(c_data_frame, anchor="center", image=bg_image, fg="white",
                                                 font=("Batang", 10, "normal"), compound="center",
                                                 text=character.name)
        c_data_widgets[f"c_{i+1}_lvl"] = tk.Label(c_data_frame, anchor="center", image=bg_image, fg="white",
                                                 font=("Batang", 10, "normal"), compound="center",
                                                 text=character.level)
        c_data_widgets[f"c_{i+1}_health"] = tk.Label(c_data_frame, anchor="center", image=bg_image, fg="white",
                                                 font=("Batang", 10, "normal"), compound="center",
                                                 text=f"{character.health}/{character.max_health}")
        c_data_widgets[f"c_{i+1}_exp"] = tk.Label(c_data_frame, anchor="center", image=bg_image, fg="white",
                                                 font=("Batang", 10, "normal"), compound="center",
                                                 text=f"{character.exp}/{character.exp_max}")
        
        # Measure the width of the text, then size the label accordingly
        label_font = font.Font(family="Batang", size=10, weight="normal")
        label_text = character.name
        width = label_font.measure(label_text)
        c_data_widgets[f"c_{i+1}_name"].place(x=x_pos, y=28+dy, width=width, height=20)
        # No need for level, as levels are centered not aligned left
        c_data_widgets[f"c_{i+1}_lvl"].place(x=x_pos+90, y=28+dy, width=36, height=20)
        label_text = f"{character.health}/{character.max_health}"
        width = label_font.measure(label_text)
        c_data_widgets[f"c_{i+1}_health"].place(x=x_pos+170, y=28+dy, width=width, height=20)
        label_text = f"{character.exp}/{character.exp_max}"
        width = label_font.measure(label_text)
        c_data_widgets[f"c_{i+1}_exp"].place(x=x_pos+370, y=28+dy, width=width, height=20)

        # Create hp and exp progress bars
        c_data_widgets[f"c_{i+1}_hp_bar"] = ttk.Progressbar(c_data_frame, orient="horizontal",
                                                            length=100, mode="determinate",
                                                            style="Green.Horizontal.TProgressbar")
        c_data_widgets[f"c_{i+1}_exp_bar"] = ttk.Progressbar(c_data_frame, orient="horizontal",
                                                            length=100, mode="determinate",
                                                            style="Yellow.Horizontal.TProgressbar")
        c_data_widgets[f"c_{i+1}_hp_bar"]["value"] = character.health/character.max_health*100
        c_data_widgets[f"c_{i+1}_exp_bar"]["value"] = character.exp/character.exp_max*100
        c_data_widgets[f"c_{i+1}_hp_bar"].place(x=x_pos+220, y=32+dy, height=12)
        c_data_widgets[f"c_{i+1}_exp_bar"].place(x=x_pos+390+width, y=32+dy, height=12)


def StartNPCConversation(root, npc_id:str):
    npc_conversations.Initiate(root, npc_id)
    # Pause main program execution until the NPC conversation is ended
    root.wait_variable(npc_conversations.conversation_active) # type: ignore
    UpdateCharacterDataFrame()
    ui_frame.focus_set()

def SafeClose():
    try:
        combat.on_close(root)
    except Exception as e:
        root.destroy()


root = tk.Tk()
root.title("NeoQuest II")
root.geometry("850x750+200+40")
root.resizable(False, False)
window_image = Image.open("assets\\rohane.gif").resize((16,16), Image.Resampling.LANCZOS)
window_icon = ImageTk.PhotoImage(window_image)
root.iconphoto(True, window_icon) # type: ignore
root.protocol("WM_DELETE_WINDOW", SafeClose)

# Establish window background image
root.grid_rowconfigure(0, weight=1)
root.grid_columnconfigure(0, weight=1)
path = "assets\\window_background.gif"
window_bg_raw = Image.open(path).resize((1000, 750), Image.Resampling.LANCZOS)
window_bg = ImageTk.PhotoImage(window_bg_raw)
window_bg_label = tk.Label(root, image=window_bg)
window_bg_label.grid(row=0, column=0, sticky="nsew")
window_bg_label.lower()

# Create outer frame for grid tiles
frame_size:int = 425
grid_map_outer_frame = tk.Frame(root, highlightbackground="#ccb414",
                                highlightthickness=3, name="map_frame")
grid_map_outer_frame.place(relx=.1, rely=.23, width=frame_size, height=frame_size)

path = "assets\\textured_black_bg.png"
bg_image_raw = Image.open(path).resize((frame_size, frame_size), Image.Resampling.LANCZOS)
bg_image = ImageTk.PhotoImage(bg_image_raw)
grid_map_bg_label = tk.Label(grid_map_outer_frame, image=bg_image)
grid_map_bg_label.place(x=0, y=0, relwidth=1, relheight=1)
grid_map_bg_label.lower()

# Create inner frame for grid tiles
grid_map_inner_frame = tk.Frame(grid_map_outer_frame, highlightthickness=0,
                                width=frame_size-20, height=frame_size-20)
grid_map_inner_frame.place(relx=.5, rely=.5, anchor="center")

# Create UI frame
ui_frame = tk.Frame(root, highlightbackground="#ccb414", highlightcolor="#ccb414",
                          highlightthickness=3, name="ui_frame")
ui_frame.place(relx=.65, rely=.23, width=225, height=frame_size)
ui_bg_label = tk.Label(ui_frame, image=bg_image)
ui_bg_label.place(x=0, y=0, relwidth=1, relheight=1)

# Create action log frame
log_frame = tk.Frame(root, highlightbackground="#ccb414", highlightcolor="#ccb414",
                           highlightthickness=3, name="log_frame")
log_frame.place(relx=.1, rely=.83, width=692, height=100)
log_bg_label_l = tk.Label(log_frame, image=bg_image, bd=0)
log_bg_label_r = tk.Label(log_frame, image=bg_image, bd=0)
log_bg_label_l.place(x=0, y=0, relheight=1)
log_bg_label_r.place(x=261, y=0, relheight=1)

# Create action log lines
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

# Create character data frame
c_data_frame = tk.Frame(root, highlightbackground="#ccb414", highlightcolor="#ccb414",
                        highlightthickness=3, name="c_data_frame")
c_data_frame.place(relx=.1, rely=.04, width=692, height=120)
c_data_bg_r = tk.Label(c_data_frame, image=bg_image, bd=0, name="c_data_bg_r")
c_data_bg_l = tk.Label(c_data_frame, image=bg_image, bd=0, name="c_data_bg_l")
c_data_bg_l.place(x=0, y=0, relheight=1)
c_data_bg_r.place(x=261, y=0, relheight=1)

# Load the tkinter icon image dict AFTER root is established
icon_dict = LoadIcons(root, "western_meridell")

# Define all of the labels and buttons needed for the standard map and UI view
visible_cells = [[tk.Label(grid_map_inner_frame, image=icon_dict["blank_tile_icon"],
                           borderwidth=0) for x in range(9)] for y in range(9)]
ui_cells = [[tk.Label(ui_frame, image=icon_dict["blank_tile_icon"],
                      borderwidth=1) for x in range(5)] for y in range(9)]

for y in range(9):
    for x in range(9):
        visible_cells[y][x].grid(row=y, column=x)

UpdateUI()

Rohane = character_data.Character(character_data.rohane, False)
Mipsy = character_data.Character(character_data.mipsy, Rohane.level)
# Talinia = character_data.Character(character_data.talinia, Rohane.level)
# Velm = character_data.Character(character_data.velm, Rohane.level)

UpdateCharacterDataFrame()

NewMap("western_meridell", [1, -2])

# Add startup greeting to action log
UpdateActionLog("of the map, or by using the arrow keys as well as the QWAS keys for diagonal movement.")
UpdateActionLog("Welcome to NeoQuest II, adventurer! You can move around either by clicking the nav icons" \
" to the right")

root.mainloop()
