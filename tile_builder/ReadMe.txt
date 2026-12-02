When preparing new icons and images for map building, follow these steps:

1. Move the raw image files into the raw_images folder.
2. Use the image_resizer.py Python program to resize them. They will be placed in the ready_for_use_images folder.
3. Rename them to fit the standard icon filename format (all lowercase, no spaces, no "icon" suffix).
4. From there, move any images to the base/top folders for layering, and rename them by number pairs.
5. Run the layer_tiles.py Python program to layer them all. They will be placed in the layered_images folder.
6. Rename them to fit the standard icon filename format (all lowercase, no spaces, no "icon" suffix).
7. Add them to the ready_for_use_images folder.

8. Copy all to the appropriate map folder at the path NeoQuest II\tiled_map_builder\maps\<mapname>\map_tiles.
9. Copy all to the appropriate map folder at the path NeoQuest II\assets\icons.

10. Once tile creation is finished for a map, clear all images from all subfolders in the tile_builder folder.