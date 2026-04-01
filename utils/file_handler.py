"""File handling utilities for saving and loading data."""

import os
import json


def save_json(data, file_path):
    with open(file_path, "w") as f:
        json.dump(data, f, indent=4)

def save_to_file(data, filename, mode="w"):
    """Save data to a file.
    
    Args:
        data: Data to save (string or list)
        filename: Name of the file
        mode: File open mode (default: "w")
    """
    if isinstance(data, list):
        data = "\n".join(data)
    
    with open(filename, mode, encoding="utf-8") as f:
        f.write(data)
    
    print(f"Data saved to {filename}")


def load_from_file(filename):
    """Load data from a file.
    
    Args:
        filename: Name of the file to read
        
    Returns:
        File contents as string, or None if file doesn't exist
    """
    if not os.path.exists(filename):
        print(f"File {filename} not found!")
        return None
    
    with open(filename, "r", encoding="utf-8") as f:
        return f.read()


def append_to_file(data, filename):
    """Append data to an existing file.
    
    Args:
        data: Data to append (string or list)
        filename: Name of the file
    """
    save_to_file(data, filename, mode="a")


def create_output_directory(directory="output"):
    """Create an output directory if it doesn't exist.
    
    Args:
        directory: Directory name to create
        
    Returns:
        Directory path
    """
    if not os.path.exists(directory):
        os.makedirs(directory)
        print(f"Created directory: {directory}")
    return directory
