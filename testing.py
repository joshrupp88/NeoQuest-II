from PIL import Image, ImageDraw

def make_health_bar(health, max_health, width=80, height=15):
    # Create base image
    img = Image.new("RGB", (width, height), "#0a3")  # dark green background
    draw = ImageDraw.Draw(img)

    # Calculate bar width
    ratio = max(0, min(health / max_health, 1))  # clamp between 0 and 1
    bar_width = int(width * ratio)

    # Draw light green foreground bar
    draw.rectangle([0, 0, bar_width, height], fill="#3f3")

    return img

# Example usage:
img = make_health_bar(37, 100)
img.show()         # display
