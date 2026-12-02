from PIL import Image
from pathlib import Path
import os

top_images: list = []

base_folder = Path(r"C:\\Users\\joshr\\OneDrive\\Documents\\Python Projects\\NeoQuest II\\tile_builder\\layering_base_img")
top_folder = Path(r"C:\\Users\\joshr\\OneDrive\\Documents\\Python Projects\\NeoQuest II\\tile_builder\\layering_top_img")

#create lists containing every image file in each folder
base_images = [f for f in base_folder.iterdir()]
top_images = [f for f in top_folder.iterdir()]

# Sort numerically based on the filename (without extension)
base_images.sort(key=lambda f: int(f.stem))
top_images.sort(key=lambda f: int(f.stem))

# Remove the full path from each list item
for i, item in enumerate(base_images):
    base_images[i] = os.path.basename(str(item)) # type: ignore
for i, item in enumerate(top_images):
    top_images[i] = os.path.basename(str(item)) # type: ignore

# Iterate through both lists together
for i in range(len(base_images)):
    base_img = Image.open("layering_base_img\\" + base_images[i]).convert("RGBA") # type: ignore
    top_img = Image.open("layering_top_img\\" + top_images[i]).convert("RGBA") # type: ignore
    
    # Get the file extension
    ext = Path(base_images[i]).suffix # type: ignore

    # Paste top_img onto base_img and save as new combined image
    base_img.paste(top_img, (0, 0), top_img)
    base_img.save(f"layered_images\\{i}_combined{ext}")
