# Open With – Nautilus Extension

Right-click menu plugin for GNOME Files (Nautilus ≥43) to open files with one or more configured tools based on extension or MIME type.

## Installation

```bash
sudo apt install python3-nautilus python3-gi file
mkdir -p ~/.local/share/nautilus-python/extensions
# save plugin as OpenWith.py 
nautilus -q
nautilus &
```

## Configuration

Create `~/.config/nautilus-python/extensions/OpenWith.json` with extension or MIME → tool(s):

example config:
```json
{
  ".txt": ["code", "gnome-text-editor", "vim"],
  "application/pdf": ["google-chrome"]
}
```

* Extensions start with `.`; MIME types as string.
* Value can be a string (single tool) or list (multiple tools).
* use "directory" for directorys

## Usage

Right-click on a file → “Open with \<Tool>” menu items appear for configured types.
