
from svglib.svglib import svg2rlg
from reportlab.graphics import renderPM
import os
from PIL import Image

svg_path = 'assets/w_pawn.svg'
png_path = 'assets/icon.png'
ico_path = 'assets/icon.ico'

if os.path.exists(svg_path):
    # Convert SVG to Drawing
    drawing = svg2rlg(svg_path)
    
    # Save as PNG
    renderPM.drawToFile(drawing, png_path, fmt="PNG")
    
    # Convert PNG to ICO using PIL
    img = Image.open(png_path)
    img.save(ico_path)
    
    print("Icon created.")
else:
    print("Source SVG not found.")
