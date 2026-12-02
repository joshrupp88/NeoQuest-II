import xml.etree.ElementTree as ET

""" NOTE: BE SURE TO CHANGE THIS VARIABLE TO THE MAP YOU ARE WORKING ON!!!"""
map_tileset_to_update: str = "western_meridell"
tileset_path = f"maps\\{map_tileset_to_update}\\tiles.tsx"

# Load your XML file
tree = ET.parse(tileset_path)
root = tree.getroot()

# Iterate over all <tile> elements
for tile in root.findall("tile"):
    # Check if <properties> already exists
    properties = tile.find("properties")
    if properties is None:
        # Create <properties> element
        properties = ET.Element("properties")

        ET.SubElement(properties, "property", {
            "name": "Collision",
            "type": "bool",
            "value": "false"
        })

        ET.SubElement(properties, "property", {
            "name": "Portal",
            "type": "string",
            "value": ""
        })

        ET.SubElement(properties, "property", {
            "name": "Target Coords",
            "type": "string",
            "value": "0, 0"
        })

        ET.SubElement(properties, "property", {
            "name": "Possible Encounters",
            "type": "string",
            "value": ""
        })
        # Insert <properties> as the first child of <tile>
        tile.insert(0, properties)

    # If the properties element already exists, check if the Collision,
    # Portal, Target Coords, and Possible Encounters properties exist
    else:
        portal_prop = None # type: ignore
        for prop in properties.findall("property"):
            if prop.get("name") == "Portal":
                portal_prop = prop
                break
        
        if portal_prop == None:
            portal_prop = ET.SubElement(properties, "property")
            portal_prop.set("name", "Portal")
            portal_prop.set("value", "")

        collision_prop = None # type: ignore
        for prop in properties.findall("property"):
            if prop.get("name") == "Collision":
                collision_prop = prop
                break
        
        if collision_prop == None:
            collision_prop = ET.SubElement(properties, "property")
            collision_prop.set("name", "Collision")
            collision_prop.set("type", "bool")
            collision_prop.set("value", "false")

        target_coords_prop = None # type: ignore
        for prop in properties.findall("property"):
            if prop.get("name") == "Target Coords":
                target_coords_prop = prop
                break
        
        if target_coords_prop == None:
            target_coords_prop = ET.SubElement(properties, "property")
            target_coords_prop.set("name", "Target Coords")
            target_coords_prop.set("type", "string")
            target_coords_prop.set("value", "0, 0")
        
        possible_encounters_prop = None # type: ignore
        for prop in properties.findall("property"):
            if prop.get("name") == "Possible Encounters":
                possible_encounters_prop = prop
                break
        
        if possible_encounters_prop == None:
            possible_encounters_prop = ET.SubElement(properties, "property")
            possible_encounters_prop.set("name", "Possible Encounters")
            possible_encounters_prop.set("type", "string")
            possible_encounters_prop.set("value", "")

# Save the modified XML and overwrite the existing file
tree.write(f"maps\\{map_tileset_to_update}\\tiles.tsx", encoding="UTF-8", xml_declaration=True)
