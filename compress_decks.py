import os
from PIL import Image

def compress_images_in_dir(directory, max_size=(512, 512), quality=70):
    count = 0
    for root, _, files in os.walk(directory):
        if '.compressed' in files:
            continue
        for file in files:
            if file.endswith('.png'):
                filepath = os.path.join(root, file)
                try:
                    img = Image.open(filepath)
                    # Check if resizing is needed
                    if img.width > max_size[0] or img.height > max_size[1]:
                        img.thumbnail(max_size, Image.Resampling.LANCZOS)
                        img.save(filepath, "PNG", optimize=True)
                        count += 1
                        print(f"Compressed {filepath}")
                except Exception as e:
                    print(f"Failed to compress {filepath}: {e}")
        
        # Mark directory as compressed if it has files
        if files and any(f.endswith('.png') for f in files):
            with open(os.path.join(root, '.compressed'), 'w') as f:
                f.write('1')
                
    print(f"Total compressed: {count}")

if __name__ == "__main__":
    designs_dir = "/home/Taro_bot/tma/images/designs"
    compress_images_in_dir(designs_dir)
