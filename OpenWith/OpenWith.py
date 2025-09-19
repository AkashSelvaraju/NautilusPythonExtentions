from gi.repository import Nautilus, GObject
import subprocess
import os
import json
import mimetypes

CONFIG_FILE = os.path.expanduser("~/.config/nautilus-python/extentions/OpenWith.json")

def load_config():
    """Load JSON configuration mapping extensions/MIME types to tools."""
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r") as f:
                print("Loading  configs")
                return json.load(f)
        except Exception as e:
            print("Error reading OpenWithExtension config:", e)
    return {}

def parse_tool_config(config, tool):
    tool_config=config.get(tool)
    if tool_config:
        return(tool_config.get("name"), tool_config.get("executable"))
    return (tool, tool)


def get_tools_for_opening_directory(config):
    """Return a list of configured tools for opeing a directory"""
    tools = config.get("directory")
    if tools:
        return [tools] if isinstance(tools, str) else sorted(list(tools))
    return None

def get_tools_for_opening_file(config, filepath):
    """Return a list of configured tools for opening a given file (extension or MIME)."""
    ext = os.path.splitext(filepath)[1].lower()
    cfg = config.get(ext)
    if not cfg:
        try:
            result = subprocess.run(
                ["file", "--mime-type", "-b", filepath],
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                text=True
            )
            mime_type = result.stdout.strip()
            cfg = config.get(mime_type)
            if cfg:
                return [cfg] if isinstance(cfg, str) else list(cfg)
        except Exception as e:
            print("Error detecting MIME type:", e)
    if cfg:
        return [cfg] if isinstance(cfg, str) else sorted(list(cfg))
    
    return None

def get_tools_for_files(config, files):
    """
    Given a list of Nautilus.FileInfo objects, return a consistent list of tools
    if all files share the same config; otherwise None.
    """
    if not files:
        return None  # skip if empty or directories present
    
    if all(f.is_directory() for f in files):
        return get_tools_for_opening_directory(config)
    elif any(f.is_directory() for f in files):
        return None # skip if the selected files are a mix of files and directories
    
    first_path = files[0].get_location().get_path()
    first_tools = get_tools_for_opening_file(config, first_path)
    if not first_tools:
        return None
    
    for f in files[1:]: # improve this logic to look for common tools
        path = f.get_location().get_path()
        this_tools = get_config_for_opening_file(config, path)
        if not this_tools:
            return None
        if this_tools != first_tools:
            return None  # mismatch between files

    return first_tools

def launch_tool(tool, files):
    """Launch a tool with all selected files."""
    for f in files:
        filepath = f.get_location().get_path()
        subprocess.Popen([tool, filepath])

class OpenWithExtension(GObject.GObject, Nautilus.MenuProvider):
    def __init__(self):
        GObject.GObject.__init__(self)
        self.config = load_config()

    def reload_config(self):
        self.config = load_config()

    def get_file_items(self, files):
        """Create Nautilus menu items based on config."""

        tools = get_tools_for_files(self.config.get("tool_map"), files)
        if not tools:
            return  # nothing configured or mismatch

        items = []
        for tool in tools:
            tool_name,tool_exec= parse_tool_config(self.config.get("tools"), tool)
            item = Nautilus.MenuItem(
                name=f'OpenWithExtension::OpenWith{tool_name}',
                label=f'Open in {tool_name}',
                tip=f'Open selected items with {tool_name}'
            )
            # Pass tool as default arg to lambda
            item.connect('activate', lambda m, fs, t=tool_exec: launch_tool(t, fs), files)
            items.append(item)

        return items
