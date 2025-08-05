# Keystroke Logger

A Python application that logs keystrokes in a circular buffer and detects typing pauses. When you pause typing for a configurable amount of time, it logs the buffer contents and automatically deletes and retypes your text.

## Features

- **Circular Buffer**: Stores keystrokes in a configurable-size buffer
- **Pause Detection**: Automatically detects when you stop typing
- **Auto-Retype**: Deletes and retypes your text after each pause
- **Configurable Timing**: Adjustable pause threshold
- **Thread-Safe**: Uses proper locking for concurrent access
- **Graceful Shutdown**: Handles interrupts properly
- **Logging**: Saves keystrokes to both file and console

## Setup

1. **Create a virtual environment:**
   ```bash
   python3 -m venv venv
   ```

2. **Activate the virtual environment:**
   - On macOS/Linux:
     ```bash
     source venv/bin/activate
     ```
   - On Windows:
     ```bash
     venv\Scripts\activate
     ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure the application:**
   ```bash
   cp config.env.example .env
   # Edit .env file with your preferred settings
   ```

## Usage

### Basic Usage

Run the application:
```bash
python main.py
```

The application will:
- Start listening for keystrokes
- Store them in a circular buffer
- Log the buffer contents when you pause typing
- **Automatically delete and retype your text**
- Continue monitoring until you press Ctrl+C

### Configuration

Create a `.env` file with these options:

```bash
# Maximum number of keystrokes to store in the circular buffer
BUFFER_SIZE=100

# Time in seconds to wait before considering it a typing pause
PAUSE_THRESHOLD=2.0

# Whether to automatically delete and retype sentences after each pause
AUTO_RETYPE=True

# Optional: Enable debug logging
DEBUG=False
```

### Example Output

```
=== Keystroke Logger ===
Buffer size: 100
Pause threshold: 2.0 seconds
Auto-retype: True
Press Ctrl+C to stop
=========================
Logged keystrokes: Hello world this is a test
Starting auto-retype: Hello world this is a test
Auto-retype completed
```

## Development

- **Format code:** `black .`
- **Lint code:** `flake8 .`
- **Type checking:** `mypy .`
- **Run tests:** `pytest`

## Project Structure

```
.
├── main.py                 # Main application entry point
├── keystroke_logger.py     # Core keystroke logging functionality
├── requirements.txt        # Python dependencies
├── config.env.example      # Example configuration file
├── README.md              # This file
├── keystrokes.log         # Log file (created when running)
└── venv/                  # Virtual environment (created after setup)
```

## Security Note

⚠️ **Important**: This application logs all keystrokes, including sensitive information like passwords. Use responsibly and ensure the log files are properly secured.

## Permissions

On macOS, you may need to grant accessibility permissions to your terminal application:
1. Go to System Preferences > Security & Privacy > Privacy > Accessibility
2. Add your terminal application (Terminal, iTerm2, etc.)
3. Enable the checkbox for the application

## Troubleshooting

- **No keystrokes detected**: Check if your terminal has accessibility permissions
- **Permission denied**: Run with appropriate permissions or check file permissions
- **Import errors**: Ensure all dependencies are installed in the virtual environment
- **Auto-retype not working**: Make sure accessibility permissions are granted for keyboard control 