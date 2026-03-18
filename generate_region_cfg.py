#!/usr/bin/env python3
"""
Automatic Region CFG Generator for TWCore MapRegions
Analyzes a map image and generates a .cfg file with all unique RGB colors found.
-KrynetiX (01/31/2026)
"""

from PIL import Image
import sys
import os
from collections import Counter

def analyze_map_image(image_path):
    """
    Analyzes a map image and extracts all unique RGB colors.
    Returns a list of (count, (r, g, b)) tuples sorted by frequency.
    """
    try:
        img = Image.open(image_path)
        img = img.convert('RGB')  # Ensure RGB mode
        
        # Get all pixels
        pixels = list(img.getdata())
        
        # Count unique colors
        color_counts = Counter(pixels)
        
        # Sort by frequency (most common first)
        sorted_colors = sorted(color_counts.items(), key=lambda x: x[1], reverse=True)
        
        return sorted_colors, img.size
    
    except Exception as e:
        print(f"Error reading image: {e}")
        sys.exit(1)

def generate_cfg(colors, output_path, image_name, image_size):
    """
    Generates a .cfg file with region definitions based on unique colors.
    """
    with open(output_path, 'w') as f:
        f.write(f"# Auto-generated region config for {image_name}\n")
        f.write(f"# Map size: {image_size[0]}x{image_size[1]} pixels\n")
        f.write(f"# Total unique colors: {len(colors)}\n")
        f.write("#\n")
        f.write("# Regions ordered by frequency (most common first)\n")
        f.write("#########\n")
        f.write("#Regions#\n")
        f.write("#########\n\n")
        
        for i, (color, count) in enumerate(colors):
            r, g, b = color
            pixel_percentage = (count / sum(c[1] for c in colors)) * 100
            f.write(f"# Region {i}: {count} pixels ({pixel_percentage:.2f}%) - RGB({r},{g},{b})\n")
            f.write(f"Region{i}={r},{g},{b}\n\n")
        
        f.write("\n")
        f.write("#######################\n")
        f.write("#Observation Positions#\n")
        f.write("#######################\n\n")
        f.write("# Add observation positions here\n")
        f.write("# Position0=512,280\n\n")
        
        f.write("#######\n")
        f.write("#Warps#\n")
        f.write("#######\n\n")
        f.write("# Add warp definitions here\n")
        f.write("# Warp0=1\n")

def main():
    if len(sys.argv) < 2:
        print("Usage: python generate_region_cfg.py <map_image.png> [output.cfg]")
        print("\nExample: python generate_region_cfg.py pub.png pub.cfg")
        sys.exit(1)
    
    image_path = sys.argv[1]
    
    # Generate output filename if not provided
    if len(sys.argv) >= 3:
        output_path = sys.argv[2]
    else:
        base_name = os.path.splitext(os.path.basename(image_path))[0]
        output_path = f"{base_name}.cfg"
    
    if not os.path.exists(image_path):
        print(f"Error: Image file '{image_path}' not found")
        sys.exit(1)
    
    print(f"Analyzing map image: {image_path}")
    colors, image_size = analyze_map_image(image_path)
    
    print(f"Found {len(colors)} unique colors in {image_size[0]}x{image_size[1]} map")
    print("\nColor breakdown:")
    for i, (color, count) in enumerate(colors[:10]):  # Show top 10
        r, g, b = color
        percentage = (count / sum(c[1] for c in colors)) * 100
        print(f"  Region {i}: RGB({r:3},{g:3},{b:3}) - {count:6} pixels ({percentage:5.2f}%)")
    
    if len(colors) > 10:
        print(f"  ... and {len(colors) - 10} more colors")
    
    print(f"\nGenerating config file: {output_path}")
    generate_cfg(colors, output_path, os.path.basename(image_path), image_size)
    
    print(f"✓ Successfully generated {output_path}")
    print(f"\nRegions defined: 0-{len(colors)-1}")

if __name__ == "__main__":
    main()
