import os
from PIL import Image

def compress_image(filepath):
    if not os.path.exists(filepath):
        print(f"File {filepath} does not exist.")
        return
        
    orig_size = os.path.getsize(filepath)
    print(f"Original size of {filepath}: {orig_size / (1024*1024):.2f} MB")
    
    # Open image
    img = Image.open(filepath)
    
    # Convert to RGB if needed
    if img.mode in ('RGBA', 'LA') or (img.mode == 'P' and 'transparency' in img.info):
        # Create a white background
        background = Image.new('RGB', img.size, (255, 255, 255))
        # Paste the image using alpha channel as mask
        background.paste(img, mask=img.split()[3] if img.mode == 'RGBA' else img.split()[1])
        img = background
    elif img.mode != 'RGB':
        img = img.convert('RGB')
        
    # Save as compressed PNG or JPEG
    # Since it's a diagram, PNG with compression level 9 is good, but if it's still large, JPEG with quality 85 is much smaller.
    new_filepath = filepath # overwrite original
    img.save(new_filepath, 'JPEG', quality=85, optimize=True)
    
    new_size = os.path.getsize(new_filepath)
    print(f"Compressed size of {filepath}: {new_size / 1024:.2f} KB ({orig_size / new_size:.1f}x compression)")

if __name__ == '__main__':
    compress_image('output_tcc/ignorability.png')
