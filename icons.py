import os
import json
from PIL import Image, ImageTk, ImageOps

# Set static paths to designed maps and icons
png_path = "assets\\icons\\"
designed_maps_path = "tiled_map_builder\\maps\\"

# Initialize empty dictionaries
icon_files_univ: dict = {}
icon_files_map: dict = {}
all_images: dict = {}
all_icons: dict = {}

# Initialize global collision_list variable for checking map collisions, map default tile,
# and portals dictionary for moving between maps
collision_list: list[str] = []
portals_dict:dict = {}
map_default_tile:str = ""

def PassImage(image_file: str, size: tuple):
    """Load an image file, resize it, and return a PhotoImage tied to `master`."""
    raw_image = Image.open(image_file)
    image = raw_image.resize(size, Image.Resampling.LANCZOS)  # type: ignore
    return image

def LoadIcons(master, map_name: str):
    """Return a dictionary of PhotoImage objects tied to the given Tk root."""
    global icon_files_map
    global collision_list
    global map_default_tile
    global portals_dict
    global all_images
    global all_icons
    tile_data_path = designed_maps_path + map_name + "\\tiles.json"
    with open(tile_data_path) as f:
        tile_data = json.load(f)
    
    # Set map default tile for off-map tiles
    first_tile = tile_data["tiles"][0]["image"]
    if first_tile.endswith(".png"):
        map_default_tile = os.path.basename(first_tile).lower().replace(".png", "_icon")
    elif first_tile.endswith(".gif"):
        map_default_tile = os.path.basename(first_tile).lower().replace(".gif", "_icon")
    else:
        print("Couldn't update map default tile...")

    # Clear collision list, then check for collision tiles and add them to the collision_list variable
    collision_list = []
    for tile in tile_data["tiles"]:
        for prop in tile["properties"]:
            if prop["name"] == "Collision" and prop["value"]:
                if tile["image"].endswith(".png"):
                    collision_list.append(os.path.basename(tile["image"]).lower().replace(".png", "_icon"))
                elif tile["image"].endswith(".gif"):
                    collision_list.append(os.path.basename(tile["image"]).lower().replace(".gif", "_icon"))

    # Clear portal dictionary, then check for portal tiles on this map and add them to the dictionary
    portals_dict = {}
    for tile in tile_data["tiles"]:
        for prop in tile["properties"]:
            if prop["name"] == "Portal" and prop["value"]:
                portal_icon = os.path.basename(tile["image"]).lower()
                portal_dest_coords_str = next(
                    p["value"] for p in tile["properties"] if p["name"] == "Target Coords")
                portal_dest_coords = [int(x.strip()) for x in portal_dest_coords_str.split(",")]
                if tile["image"].endswith(".png"):
                    portal_key = os.path.basename(tile["image"]).lower().replace(".png", "_icon")
                    portal_value = [prop["value"], portal_dest_coords]
                    portals_dict[portal_key] = portal_value
                elif tile["image"].endswith(".gif"):
                    portal_key = os.path.basename(tile["image"]).lower().replace(".gif", "_icon")
                    portal_value = [prop["value"], portal_dest_coords]
                    portals_dict[portal_key] = portal_value

    # Set the tile size in pixels based on this map file's tile size
    tile_size = (tile_data["tileheight"], tile_data["tileheight"])
    
    # Reset the map-specific icon dictionary
    icon_files_map = {}

    # Create a dictionary entry for each PNG or GIF file in the map assets
    map_icon_path = png_path + map_name
    for file in os.listdir(map_icon_path):
        if file.endswith(".png"):
            icon_files_map[file.replace(".png", "_icon")] = (f"{map_icon_path}\\{file}", tile_size)
        elif file.endswith(".gif"):
            icon_files_map[file.replace(".gif", "_icon")] = (f"{map_icon_path}\\{file}", tile_size)
    
    # Create a dictionary entry for each PNG or GIF file in the universal icons folder if needed
    if not icon_files_univ:
        univ_icon_path = png_path + "universal\\"
        for file in os.listdir(univ_icon_path):
            if file.endswith(".png"):
                icon_files_univ[file.replace(".png", "_icon")] = (f"{univ_icon_path}\\{file}", tile_size)
            elif file.endswith(".gif"):
                icon_files_univ[file.replace(".gif", "_icon")] = (f"{univ_icon_path}\\{file}", tile_size)

    all_images = {
        name: PassImage(path, size).convert("RGBA")
        for d in (icon_files_univ, icon_files_map)
        for name, (path, size) in d.items()
        }

    # Convert all images to tkinter icons before passing them back to the main program
    all_icons = {}
    for icon_name, img in all_images.items():
        all_icons[icon_name] = ImageTk.PhotoImage(img, master=master)
    # print(icon_files_map)
    return all_icons

def CollisionReport():
    return collision_list

def MapDefaultTile():
    return map_default_tile

def PortalsReport():
    return portals_dict

def RenderRohane(master, base_tile, facing):
    global all_icons
    rohane_layered = all_images[base_tile].copy()
    if facing == "east":
        top_image = all_images["rohane_map_icon"]
        rohane_layered.paste(top_image, (0, 0), top_image)
        all_icons["rohane_layered_icon"] = ImageTk.PhotoImage(rohane_layered, master=master)
    else:
        top_image = ImageOps.mirror(all_images["rohane_map_icon"])
        rohane_layered.paste(top_image, (0, 0), top_image)
        all_icons["rohane_layered_icon"] = ImageTk.PhotoImage(rohane_layered, master=master)
    return
