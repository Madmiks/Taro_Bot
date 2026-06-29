import os
from PIL import Image

zodiac_dir = "/home/Taro_bot/tma/images/zodiac/"
max_size = (150, 150)

for file in os.listdir(zodiac_dir):
    if file.endswith('.png'):
        filepath = os.path.join(zodiac_dir, file)
        try:
            img = Image.open(filepath)
            if img.width > max_size[0] or img.height > max_size[1]:
                img.thumbnail(max_size, Image.Resampling.LANCZOS)
                # Convert to RGB to reduce size if no transparency is needed (saves more space)
                img = img.convert("RGB")
                img.save(filepath, "JPEG", quality=80)
                print(f"Compressed {filepath}")
        except Exception as e:
            print(f"Failed to compress {filepath}: {e}")
