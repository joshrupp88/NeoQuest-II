from PIL import Image
import os

folder = "raw_images\\"
output = "ready_for_use_images\\"

os.makedirs(output, exist_ok=True)

for file in os.listdir(folder):
    if file.endswith(".png") or file.endswith(".gif"):
        img = Image.open(os.path.join(folder, file))
        img = img.resize((45, 45), Image.Resampling.LANCZOS) # type: ignore
        img.save(os.path.join(output, file))
