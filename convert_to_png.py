from PIL import Image

# Change filename if your image has a different name
img = Image.open("base_image.jpg")
img.save("base_image.png", "PNG")
print("✅ Converted base_image.jpg → base_image.png")