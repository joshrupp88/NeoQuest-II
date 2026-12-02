import os
import json
import math

# Initialize global dictionary to contain all map data from all maps and a list for map danger
all_maps: dict = {}
designed_maps_path: str = "tiled_map_builder\\maps"
map_danger_levels:dict = {}
all_maps_encounters:dict = {}
all_maps_conversations:dict = {}

for folder in os.listdir(designed_maps_path):
    # Import data from tiles.json and map.json
    with open(designed_maps_path + "\\" + folder + "\\tiles.json") as f:
        tile_data = json.load(f)
    with open(designed_maps_path + "\\" + folder + "\\map.json") as f:
        map_data = json.load(f)

    # Add the danger level of this map to the map_danger_levels dictionary
    map_danger_levels[folder] = map_data["properties"][0]["value"]

    # Add this map to the all_maps_encounters folder
    all_maps_encounters[folder] = {}

    # Add this map to the all_maps_conversations folder
    all_maps_conversations[folder] = {}

    # Begin a new dictionary to match IDs to tile names and document encounters and conversations for this map
    tile_key: dict = {}
    for tile in tile_data["tiles"]:
        tile_id = tile["id"] + 1
        if tile["image"].endswith(".png"):
            tile_name = os.path.basename(tile["image"]).lower().replace(".png", "_icon")
        elif tile["image"].endswith(".gif"):
            tile_name = os.path.basename(tile["image"]).lower().replace(".gif", "_icon")
        else:
            tile_name = ""
        tile_key[tile_id] = tile_name

        for prop in tile["properties"]:
            if prop["name"] == "Possible Encounters":
                monster_list = prop["value"].split(",")
                all_maps_encounters[folder][tile_key[tile_id]] = monster_list
            if prop["name"] == "Conversation":
                all_maps_conversations[folder][tile_key[tile_id]] = prop["value"]

    # Pull map size data and initiate map-specific dictionary
    map_height = map_data["height"]
    map_width = map_data["width"]
    all_maps[folder] = {}

    # Determine x and y ranges centered on 0
    if map_width % 2 == 0:
        x_range = list(range(-map_width//2, map_width//2))
    else:
        x_range = list(range(-(map_width//2), map_width//2 + 1))

    if map_height % 2 == 0:
        y_range = list(range(map_height//2, -map_height//2, -1))
    else:
        y_range = list(range(map_height//2, -map_height//2 - 1, -1))

    cols = len(x_range)
    rows = len(y_range)

    for idx, value in enumerate(map_data["layers"][0]["data"]):
        x_idx = idx % cols
        y_idx = idx // cols
        if y_idx >= rows:
            break  # Stop if the data_list is longer than the grid
        x = x_range[x_idx]
        y = y_range[y_idx]
        all_maps[folder][f"{x},{y}"] = tile_key[value]

# print(all_maps_encounters)
# print(all_maps_conversations)