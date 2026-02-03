#!/usr/bin/env python3
"""
Web-based image slideshow application.
This version uses Flask to create a web interface that works on any system.
"""

import os
import sys
from pathlib import Path
from flask import Flask, jsonify, request, send_from_directory
import base64
import json

app = Flask(__name__)

# Configuration
IMAGE_EXTENSIONS = ('.jpg', '.jpeg', '.png', '.gif', '.bmp')
app.images = []
app.favorites = set()
app.current_folder = None

def find_images(folder):
    """Recursively find all image files in a folder."""
    images = []
    try:
        for root_dir, _, files in os.walk(folder):
            for file in files:
                if file.lower().endswith(IMAGE_EXTENSIONS):
                    images.append(os.path.join(root_dir, file))
        images.sort()
    except Exception as e:
        print(f"Error scanning folder: {e}")
    return images

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Image Slideshow</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: #000;
            width: 100vw;
            height: 100vh;
            overflow: hidden;
            display: flex;
            align-items: center;
            justify-content: center;
        }
        
        .container {
            width: 99vw;
            height: 99vh;
            background: #000;
            position: relative;
            display: flex;
            flex-direction: column;
        }
        
        #imageDisplay {
            width: 100%;
            height: 100%;
            object-fit: contain;
            background: #000;
            position: absolute;
            top: 0;
            left: 0;
            pointer-events: none;
        }
        
        .image-info {
            position: absolute;
            top: 20px;
            left: 20px;
            color: white;
            background: rgba(0, 0, 0, 0.5);
            padding: 15px;
            border-radius: 8px;
            font-size: 14px;
            backdrop-filter: blur(10px);
            max-width: 400px;
        }
        
        .image-title {
            font-size: 16px;
            font-weight: 600;
            word-break: break-word;
            margin-bottom: 8px;
        }
        
        .controls {
            position: absolute;
            bottom: 20px;
            right: 20px;
            display: flex;
            gap: 8px;
            flex-wrap: wrap;
            justify-content: flex-end;
        }
        
        .favorite-indicator {
            position: absolute;
            top: 20px;
            right: 20px;
            font-size: 60px;
            cursor: pointer;
            transition: all 0.2s ease;
            filter: drop-shadow(0 2px 8px rgba(0, 0, 0, 0.7));
            z-index: 30;
            user-select: none;
            text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.8);
        }
        
        .favorite-indicator:hover {
            transform: scale(1.2);
            filter: drop-shadow(0 4px 12px rgba(255, 215, 0, 0.8));
        }
        
        .favorite-indicator.inactive {
            opacity: 0.25;
            color: white;
        }
        
        .favorite-indicator.active {
            opacity: 1;
            color: #FFD700;
            animation: pulse 0.5s ease;
            font-weight: bold;
        }
        
        @keyframes pulse {
            0% { transform: scale(1); }
            50% { transform: scale(1.3); }
            100% { transform: scale(1); }
        }
        
        .speed-control {
            position: absolute;
            bottom: 80px;
            right: 20px;
            background: rgba(0, 0, 0, 0.8);
            padding: 12px 15px;
            border-radius: 8px;
            color: white;
            font-size: 14px;
            display: flex;
            gap: 10px;
            align-items: center;
            backdrop-filter: blur(10px);
            z-index: 25;
        }
        
        .speed-control label {
            font-weight: bold;
            min-width: 45px;
            white-space: nowrap;
        }
        
        .speed-control input[type="range"] {
            width: 120px;
            height: 5px;
            cursor: pointer;
        }
        
        .speed-value {
            min-width: 40px;
            text-align: right;
            font-weight: bold;
            color: #FFD700;
            white-space: nowrap;
        }
        
        button {
            padding: 8px 12px;
            border: none;
            border-radius: 4px;
            font-size: 12px;
            font-weight: 500;
            cursor: pointer;
            transition: all 0.2s ease;
            background: rgba(102, 126, 234, 0.7);
            color: white;
            backdrop-filter: blur(10px);
            min-width: 60px;
        }
        
        button:hover {
            background: rgba(102, 126, 234, 0.9);
            transform: scale(1.05);
        }
        
        button:disabled {
            background: rgba(200, 200, 200, 0.5);
            cursor: not-allowed;
            transform: none;
        }
        
        .btn-favorite {
            background: rgba(255, 107, 107, 0.7);
        }
        
        .btn-favorite:hover {
            background: rgba(255, 107, 107, 0.9);
        }
        
        .btn-favorite.active {
            background: rgba(255, 180, 100, 0.9);
        }
        
        .btn-favorite.inactive {
            background: rgba(255, 107, 107, 0.7);
        }
        
        .btn-export {
            background: rgba(81, 207, 102, 0.7);
        }
        
        .btn-export:hover {
            background: rgba(81, 207, 102, 0.9);
        }
        
        .slider-container {
            position: absolute;
            bottom: 70px;
            left: 20px;
            right: 20px;
            width: calc(100% - 40px);
            z-index: 10;
        }
        
        input[type="range"] {
            width: 100%;
            height: 4px;
            border-radius: 2px;
            background: rgba(200, 200, 200, 0.5);
            outline: none;
            appearance: none;
            -webkit-appearance: none;
        }
        
        input[type="range"]::-webkit-slider-thumb {
            -webkit-appearance: none;
            appearance: none;
            width: 16px;
            height: 16px;
            border-radius: 50%;
            background: #667eea;
            cursor: pointer;
            transition: all 0.2s ease;
        }
        
        input[type="range"]::-webkit-slider-thumb:hover {
            background: #5568d3;
            transform: scale(1.2);
        }
        
        input[type="range"]::-moz-range-thumb {
            width: 16px;
            height: 16px;
            border-radius: 50%;
            background: #667eea;
            cursor: pointer;
            border: none;
            transition: all 0.2s ease;
        }
        
        input[type="range"]::-moz-range-thumb:hover {
            background: #5568d3;
            transform: scale(1.2);
        }
        
        .message {
            position: fixed;
            top: 20px;
            right: 20px;
            padding: 15px 20px;
            border-radius: 8px;
            background: rgba(0, 0, 0, 0.8);
            color: white;
            backdrop-filter: blur(10px);
            z-index: 100;
            animation: slideIn 0.3s ease;
        }
        
        @keyframes slideIn {
            from {
                transform: translateX(400px);
                opacity: 0;
            }
            to {
                transform: translateX(0);
                opacity: 1;
            }
        }
        
        .message.error {
            background: rgba(200, 50, 50, 0.8);
        }
        
        .message.success {
            background: rgba(50, 200, 50, 0.8);
        }
    </style>
</head>
<body>
    <div class="container">
        <img id="imageDisplay" src="" alt="Image">
        
        <div class="favorite-indicator inactive" id="favoriteIndicator" onclick="toggleFavorite()">★</div>
        
        <div class="image-info">
            <div class="image-title" id="imageTitle">Loading...</div>
            <div id="imageIndex">Image 0/0</div>
        </div>
        
        <div class="speed-control" id="speedControl" style="display: none;">
            <label>Speed:</label>
            <input type="range" id="speedSlider" min="1" max="10" value="3" onchange="updateSpeed()">
            <span class="speed-value"><span id="speedValue">3</span>s</span>
        </div>
        
        <div class="slider-container">
            <input type="range" id="imageSlider" min="0" max="0" value="0" onchange="sliderChanged()">
        </div>
        
        <div class="controls">
            <button id="slideshowBtn" onclick="toggleSlideshow()" title="Start Slideshow (S)">▶ Play</button>
            <button onclick="previousImage()" title="Previous (←)">← Prev</button>
            <button class="btn-favorite" id="favButton" onclick="toggleFavorite()" title="Mark Favorite (Enter)">★</button>
            <button onclick="nextImage()" title="Next (→)">Next →</button>
            <button class="btn-export" onclick="exportFavorites()" title="Export Favorites">💾</button>
        </div>
    </div>
    
    <script>
        let currentIndex = 0;
        let totalImages = 0;
        let favorites = new Set();
        let isLoading = false;
        let isPlayingSlideshow = false;
        let slideshowInterval = null;
        let slideshowSpeed = 3000; // in milliseconds, changeable by user
        
        function showMessage(message, type = 'error') {
            const div = document.createElement('div');
            div.className = `message ${type}`;
            div.textContent = message;
            document.body.appendChild(div);
            setTimeout(() => {
                div.remove();
            }, 3000);
        }
        
        async function loadImage(index) {
            if (isLoading) return;
            
            isLoading = true;
            try {
                const response = await fetch(`/api/image/${index}`);
                const data = await response.json();
                
                if (!data.success) {
                    showMessage(`Error: ${data.error}`, 'error');
                    return;
                }
                
                currentIndex = data.index;
                totalImages = data.total;
                
                // Display image
                document.getElementById('imageDisplay').src = `data:image/jpg;base64,${data.data}`;
                document.getElementById('imageTitle').textContent = data.filename;
                document.getElementById('imageIndex').textContent = `Image ${currentIndex + 1}/${totalImages}`;
                
                // Update slider
                document.getElementById('imageSlider').max = totalImages - 1;
                document.getElementById('imageSlider').value = currentIndex;
                
                // Update favorite button and indicator
                const favButton = document.getElementById('favButton');
                const indicator = document.getElementById('favoriteIndicator');
                if (data.is_favorite) {
                    favButton.classList.add('active');
                    favButton.classList.remove('inactive');
                    indicator.classList.add('active');
                    indicator.classList.remove('inactive');
                } else {
                    favButton.classList.remove('active');
                    favButton.classList.add('inactive');
                    indicator.classList.remove('active');
                    indicator.classList.add('inactive');
                }
                
            } catch (error) {
                showMessage(`Error loading image: ${error}`, 'error');
            } finally {
                isLoading = false;
            }
        }
        
        function nextImage() {
            if (currentIndex < totalImages - 1) {
                loadImage(currentIndex + 1);
            } else if (isPlayingSlideshow) {
                // Loop back to start if in slideshow mode
                loadImage(0);
            }
        }
        
        function previousImage() {
            if (currentIndex > 0) {
                loadImage(currentIndex - 1);
            }
        }
        
        function sliderChanged() {
            const slider = document.getElementById('imageSlider');
            loadImage(parseInt(slider.value));
        }
        
        async function toggleFavorite() {
            if (totalImages === 0) return;
            
            try {
                // Use the full path from the API response, not just filename
                const response = await fetch(`/api/toggle-favorite`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({ index: currentIndex })
                });
                
                const data = await response.json();
                if (data.success) {
                    // Update the indicator immediately
                    const indicator = document.getElementById('favoriteIndicator');
                    const favButton = document.getElementById('favButton');
                    if (data.is_favorite) {
                        indicator.classList.add('active');
                        indicator.classList.remove('inactive');
                        favButton.classList.add('active');
                        showMessage('✓ Added to favorites!', 'success');
                    } else {
                        indicator.classList.remove('active');
                        indicator.classList.add('inactive');
                        favButton.classList.remove('active');
                        showMessage('✓ Removed from favorites', 'success');
                    }
                }
            } catch (error) {
                showMessage(`Error: ${error}`, 'error');
            }
        }
        
        function toggleSlideshow() {
            if (totalImages === 0) {
                showMessage('No images loaded', 'error');
                return;
            }
            
            isPlayingSlideshow = !isPlayingSlideshow;
            const btn = document.getElementById('slideshowBtn');
            
            if (isPlayingSlideshow) {
                btn.textContent = '⏸ Pause';
                btn.style.background = 'rgba(255, 107, 107, 0.7)';
                showMessage('Slideshow started', 'success');
                document.getElementById('speedControl').style.display = 'flex';
                
                // Start slideshow
                slideshowInterval = setInterval(() => {
                    nextImage();
                }, slideshowSpeed);
            } else {
                btn.textContent = '▶ Play';
                btn.style.background = 'rgba(102, 126, 234, 0.7)';
                showMessage('Slideshow paused', 'success');
                document.getElementById('speedControl').style.display = 'none';
                
                // Stop slideshow
                if (slideshowInterval) {
                    clearInterval(slideshowInterval);
                    slideshowInterval = null;
                }
            }
        }
        
        function updateSpeed() {
            const speedSlider = document.getElementById('speedSlider');
            const speedValue = document.getElementById('speedValue');
            const newSpeed = parseInt(speedSlider.value);
            
            slideshowSpeed = newSpeed * 1000; // Convert seconds to milliseconds
            speedValue.textContent = newSpeed;
            
            // If slideshow is running, restart it with new speed
            if (isPlayingSlideshow) {
                clearInterval(slideshowInterval);
                slideshowInterval = setInterval(() => {
                    nextImage();
                }, slideshowSpeed);
                showMessage(`Speed changed to ${newSpeed}s`, 'success');
            }
        }
        
        async function exportFavorites() {
            try {
                const response = await fetch('/api/export-favorites');
                const data = await response.json();
                
                if (data.favorites.length === 0) {
                    showMessage('No favorites to export', 'error');
                    return;
                }
                
                // Create downloadable file
                const text = data.favorites.join('\\n');
                const blob = new Blob([text], { type: 'text/plain' });
                const url = window.URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = 'favorites.txt';
                document.body.appendChild(a);
                a.click();
                window.URL.revokeObjectURL(url);
                document.body.removeChild(a);
                
                showMessage('✓ Favorites exported!', 'success');
            } catch (error) {
                showMessage(`Error: ${error}`, 'error');
            }
        }
        
        // Keyboard navigation
        document.addEventListener('keydown', (e) => {
            if (e.key === 'ArrowLeft') previousImage();
            if (e.key === 'ArrowRight') nextImage();
            if (e.key === 'Enter') {
                e.preventDefault();
                toggleFavorite();
            }
            if (e.key === 's' || e.key === 'S') {
                e.preventDefault();
                toggleSlideshow();
            }
        });
        
        // Load first image on startup
        window.addEventListener('load', () => {
            loadImage(0);
        });
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    """Main page with folder selector if no images loaded yet."""
    if not app.images:
        # Show folder selection HTML
        return """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Select Folder - Image Slideshow</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
        }
        
        .container {
            background: white;
            border-radius: 12px;
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
            max-width: 600px;
            width: 100%;
            padding: 40px;
            text-align: center;
        }
        
        h1 {
            color: #333;
            margin-bottom: 20px;
            font-size: 28px;
        }
        
        p {
            color: #666;
            margin-bottom: 30px;
            line-height: 1.6;
        }
        
        .button-group {
            display: flex;
            gap: 15px;
            flex-direction: column;
        }
        
        button {
            padding: 15px 30px;
            border: none;
            border-radius: 8px;
            font-size: 16px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
        }
        
        .btn-primary {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
        }
        
        .btn-primary:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 20px rgba(102, 126, 234, 0.3);
        }
        
        .btn-secondary {
            background: #f0f0f0;
            color: #333;
        }
        
        .btn-secondary:hover {
            background: #e0e0e0;
        }
        
        .info {
            background: #e3f2fd;
            border-left: 4px solid #2196f3;
            padding: 15px;
            border-radius: 4px;
            text-align: left;
            margin: 20px 0;
            color: #1976d2;
            font-size: 14px;
        }
        
        input[type="text"] {
            width: 100%;
            padding: 12px;
            border: 2px solid #ddd;
            border-radius: 8px;
            font-size: 14px;
            margin-bottom: 15px;
            box-sizing: border-box;
        }
        
        input[type="text"]:focus {
            outline: none;
            border-color: #667eea;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🖼️ Image Slideshow</h1>
        <p>Select a folder to browse your photos</p>
        
        <div class="info">
            <strong>📁 How to select a folder:</strong><br>
            1. Enter the folder path below or<br>
            2. Use "Browse Folder" to navigate
        </div>
        
        <input type="text" id="folderPath" placeholder="/path/to/your/photos" value="">
        
        <div class="button-group">
            <button class="btn-primary" onclick="loadFolder()">📂 Browse Folder</button>
            <button class="btn-secondary" onclick="useCurrentFolder()">Use Current Folder</button>
        </div>
    </div>
    
    <script>
        function loadFolder() {
            const path = prompt('Enter folder path:', '');
            if (path) {
                document.getElementById('folderPath').value = path;
                loadFolderImages(path);
            }
        }
        
        function useCurrentFolder() {
            loadFolderImages('/Users/izenish');
        }
        
        async function loadFolderImages(folderPath) {
            try {
                const response = await fetch('/api/load-folder', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({ folder: folderPath })
                });
                
                const data = await response.json();
                if (data.success) {
                    alert(`Found ${data.count} images in ${folderPath}`);
                    window.location.reload();
                } else {
                    alert('Error: ' + data.error);
                }
            } catch (error) {
                alert('Error: ' + error);
            }
        }
        
        // Allow Enter key to load folder
        document.getElementById('folderPath').addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                loadFolderImages(document.getElementById('folderPath').value);
            }
        });
    </script>
</body>
</html>
"""
    
    # Show slideshow HTML
    return HTML_TEMPLATE

@app.route('/api/image/<int:index>')
def get_image(index):
    """Get image data for a specific index."""
    if 0 <= index < len(app.images):
        try:
            image_path = app.images[index]
            with open(image_path, 'rb') as f:
                image_data = base64.b64encode(f.read()).decode()
            return jsonify({
                'success': True,
                'index': index,
                'path': image_path,
                'filename': os.path.basename(image_path),
                'total': len(app.images),
                'data': image_data,
                'is_favorite': image_path in app.favorites
            })
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)})
    return jsonify({'success': False, 'error': 'Invalid index'})

@app.route('/api/toggle-favorite', methods=['POST'])
def toggle_favorite():
    """Toggle favorite status for an image by index."""
    data = request.json
    index = data.get('index', -1)
    
    if index < 0 or index >= len(app.images):
        return jsonify({'success': False, 'error': 'Invalid image index'})
    
    full_path = app.images[index]
    
    if full_path in app.favorites:
        app.favorites.discard(full_path)
        is_favorite = False
    else:
        app.favorites.add(full_path)
        is_favorite = True
    
    return jsonify({'success': True, 'is_favorite': is_favorite})

@app.route('/api/load-folder', methods=['POST'])
def load_folder():
    """Load images from a specific folder."""
    data = request.json
    folder = data.get('folder', '')
    
    if not folder or not os.path.isdir(folder):
        return jsonify({'success': False, 'error': f'Invalid folder: {folder}'})
    
    print(f"Loading images from: {folder}")
    app.images = find_images(folder)
    app.current_folder = folder
    app.favorites = set()  # Reset favorites when changing folder
    
    if not app.images:
        return jsonify({'success': False, 'error': f'No images found in {folder}'})
    
    return jsonify({'success': True, 'count': len(app.images), 'folder': folder})

@app.route('/api/export-favorites')
def export_favorites():
    """Export favorites as text."""
    return jsonify({
        'success': True,
        'favorites': sorted(list(app.favorites))
    })

@app.route('/api/save-favorites', methods=['POST'])
def save_favorites():
    """Save favorites to a file."""
    data = request.json
    filename = data.get('filename', 'favorites.txt')
    
    try:
        with open(filename, 'w') as f:
            for fav in sorted(app.favorites):
                f.write(fav + '\n')
        return jsonify({'success': True, 'message': f'Saved to {filename}'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

def main():
    """Main function to start the application."""
    import webbrowser
    
    # Don't auto-load images - let user select folder
    if len(sys.argv) > 1:
        folder = sys.argv[1]
        if os.path.isdir(folder):
            print(f"Scanning {folder} for images...")
            app.images = find_images(folder)
            app.current_folder = folder
            
            if app.images:
                print(f"Found {len(app.images)} image(s)")
            else:
                print(f"No images found in {folder}")
    
    print(f"Starting web server on http://localhost:8000")
    print("Press Ctrl+C to stop the server")
    
    try:
        # Try to open browser automatically
        webbrowser.open('http://localhost:8000')
    except:
        pass
    
    # Run the Flask app
    app.run(debug=False, port=8000, host='127.0.0.1', use_reloader=False)

if __name__ == '__main__':
    main()
