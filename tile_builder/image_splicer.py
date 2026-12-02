from PIL import Image
import os

# This module uses an image "layering_base_img" and "layering_top_img" folders as left & right, respectively, then
# saves them to the "layered_images" folder.

left_img_name = os.listdir("layering_base_img")[0]
right_img_name = os.listdir("layering_top_img")[0]
file_ext = "." + left_img_name.split(".")[1]

# Open both 45x45 images
left_img = Image.open("layering_base_img\\" + left_img_name)
right_img = Image.open("layering_top_img\\" + right_img_name)

# Split widths (roughly half each)
left_width = 23
right_width = 45 - left_width  # 22

# Crop the **right side** of the left image
left_crop = left_img.crop((45 - left_width, 0, 45, 45))

# Crop the **left side** of the right image
right_crop = right_img.crop((0, 0, right_width, 45))

# Create the final 45x45 image
combined = Image.new("RGBA", (45, 45))

# Paste the cropped halves side by side
combined.paste(left_crop, (0, 0))
combined.paste(right_crop, (left_width, 0))

# Save or show
combined.save(f"layered_images\\spliced{file_ext}")
