# 🖼️ Image Slideshow Web App

A modern, web-based image slideshow viewer built with Flask. Browse, favorite, and organize your photos with an intuitive interface and keyboard shortcuts.

## Features

✨ **Modern Web Interface**
- Full-screen image display with responsive design
- Beautiful dark theme with smooth animations
- Real-time favorite indicators

🎯 **Image Navigation**
- Arrow keys or buttons to navigate images
- Image slider for quick jumping
- Support for JPG, JPEG, PNG, GIF, and BMP formats
- Recursive folder scanning to find all images

⭐ **Favorites System**
- Mark/unmark images as favorites with a single click
- Visual star indicator (gold when favorited)
- Export favorites to a text file
- Per-image favorite tracking

🎬 **Slideshow Mode**
- Auto-play slideshow with adjustable speed (1-10 seconds)
- Play/Pause controls
- Real-time speed adjustment while slideshow is running
- Automatic looping

⌨️ **Keyboard Shortcuts**
- `←` (Left Arrow) - Previous image
- `→` (Right Arrow) - Next image
- `Enter` - Mark/unmark as favorite
- `S` - Start/stop slideshow

## Installation

### Prerequisites
- Python 3.7+
- pip (Python package manager)

### Setup

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd image-slideshow
   ```

2. **Install dependencies**
   ```bash
   pip install flask pillow
   ```

3. **Run the application**
   ```bash
   python3 imp_web.py
   ```

4. **Access the app**
   - The application will automatically open in your browser at `http://localhost:8000`
   - If not, manually navigate to `http://127.0.0.1:8000`

## Usage

### Starting the App

```bash
python3 imp_web.py
```

### Selecting a Folder

1. When you first launch the app, you'll see a folder selection screen
2. Click **"Browse Folder"** to enter a folder path manually
3. Or click **"Use Current Folder"** to load from the default location
4. The app will scan and load all images from that folder and its subfolders

### Browsing Images

**Using the UI:**
- Click **"← Prev"** or **"Next →"** buttons to navigate
- Use the image slider at the bottom to jump to any image
- Click the **star (★)** button or top-right star to mark as favorite

**Using Keyboard:**
- Press `←` to go to previous image
- Press `→` to go to next image
- Press `Enter` to toggle favorite
- Press `S` to start/stop slideshow

### Using Slideshow

1. Press `S` or click the **"▶ Play"** button
2. The slideshow will start with 3-second intervals by default
3. Adjust the speed slider (bottom-right) to change playback speed (1-10 seconds)
4. Press `S` again or click **"⏸ Pause"** to stop

### Exporting Favorites

1. Click the **"💾"** (Save) button
2. A file called `favorites.txt` will be downloaded
3. The file contains the full paths of all favorited images, one per line

## File Structure

```
image-slideshow/
├── imp_web.py          # Main application file
├── README.md           # This file
└── .gitignore          # Git ignore file
```

## Requirements

- Flask 2.0+
- Pillow 8.4.0+
- Python 3.7+

Install all requirements with:
```bash
pip install -r requirements.txt
```

## Configuration

All configuration is done within `imp_web.py`. You can modify:

- **Supported image formats**: Edit `IMAGE_EXTENSIONS` variable
- **Server port**: Change `port=8000` in the `app.run()` call
- **Server host**: Change `host='127.0.0.1'` in the `app.run()` call
- **Default slideshow speed**: Modify the initial `slideshowSpeed` value in JavaScript

## API Endpoints

The app provides these REST API endpoints:

- `GET /` - Main application page
- `GET /api/image/<index>` - Get image data at index
- `POST /api/toggle-favorite` - Toggle favorite status
- `POST /api/load-folder` - Load images from a folder
- `GET /api/export-favorites` - Get list of favorite images
- `POST /api/save-favorites` - Save favorites to file

## Troubleshooting

### Port already in use
If port 8000 is already in use, modify the port number in `imp_web.py`:
```python
app.run(debug=False, port=8001, host='127.0.0.1', use_reloader=False)
```

### Images not loading
- Ensure the folder path is correct and contains images
- Check that image file extensions are supported (.jpg, .jpeg, .png, .gif, .bmp)
- Verify the app has read permissions for the folder

### Localhost not working
Use the IP address instead: `http://127.0.0.1:8000`

### Browser caching issues
- Hard refresh the page with `Ctrl+Shift+R` (Windows/Linux) or `Cmd+Shift+R` (Mac)
- Clear browser cache if images don't update

## Performance Tips

- For folders with many images (1000+), initial loading may take a few seconds
- The app streams images as base64-encoded data, so large images may be slow
- Consider organizing very large collections into smaller folders

## Browser Compatibility

- Chrome/Chromium: ✅ Full support
- Firefox: ✅ Full support
- Safari: ✅ Full support
- Edge: ✅ Full support

## License

MIT License - Feel free to use and modify as needed.

## Contributing

Feel free to submit issues and enhancement requests!

## Author

Created with ❤️ for photo enthusiasts and image organization.

---

**Enjoy browsing your photos! 📸**
