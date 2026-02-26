import os
import json
import zipfile
import pandas as pd
from typing import List, Dict, Any
from langchain.tools import tool

@tool
def list_directory(directory_path: str) -> str:
    """
    Lists all files in a given directory along with their sizes in MB.
    If a .zip file is found, it will list its internal contents using the syntax 'archive.zip::internal_path.txt'.
    Use this to explore the available datasets, including nested compressed folders.
    """
    try:
        files_info = []
        for root, _, files in os.walk(directory_path):
            for file in files:
                filepath = os.path.join(root, file)
                size_mb = os.path.getsize(filepath) / (1024 * 1024)
                
                if filepath.endswith('.zip'):
                    files_info.append(f"{filepath} (ZIP Archive - {size_mb:.2f} MB)")
                    try:
                        with zipfile.ZipFile(filepath, 'r') as zf:
                            zip_infolist = zf.infolist()
                            for idx, zip_info in enumerate(zip_infolist):
                                if idx >= 50:
                                    files_info.append(f"  ... and {len(zip_infolist) - 50} more files. Use python's `zipfile` module to list all contents.")
                                    break
                                if not zip_info.is_dir():
                                    z_size_mb = zip_info.file_size / (1024 * 1024)
                                    files_info.append(f"  {filepath}::{zip_info.filename} ({z_size_mb:.2f} MB)")
                    except zipfile.BadZipFile:
                        files_info.append(f"  [Error reading {filepath}: Bad zip file]")
                else:
                    files_info.append(f"{filepath} ({size_mb:.2f} MB)")
        
        if not files_info:
            return f"No files found in directory: {directory_path}"
        
        return "\n".join(files_info)
    except Exception as e:
        return f"Error listing directory: {e}"

@tool
def peek_file(filepath: str, n_lines: int = 5) -> str:
    """
    Reads the first n_lines of a file to understand its schema, contents, and column names.
    Supports CSV, TSV, TXT, and JSON formats.
    To peek inside a .zip file, use the syntax 'archive.zip::internal_path' (as output by list_directory).
    Do not use this to read the entire file if it's large.
    """
    try:
        is_zipped = "::" in filepath
        
        if is_zipped:
            zip_path, internal_path = filepath.split("::", 1)
            with zipfile.ZipFile(zip_path, 'r') as zf:
                with zf.open(internal_path) as f:
                    content_lines = [f.readline().decode('utf-8').strip() for _ in range(n_lines)]
        else:
            internal_path = filepath
            with open(filepath, 'r') as f:
                content_lines = [f.readline().strip() for _ in range(n_lines)]
        
        # Remove empty lines resulting from EOF
        content_lines = [line for line in content_lines if line]
        
        if not content_lines:
            return f"File {filepath} is empty."

        ext = internal_path.lower()
        if ext.endswith('.csv') or ext.endswith('.tsv'):
            sep = '\t' if ext.endswith('.tsv') else ','
            return (f"File: {filepath}\n"
                    f"Format: Tabular Data ({sep})\n"
                    f"First {len(content_lines)} rows raw content:\n" + "\n".join(content_lines))
        elif ext.endswith('.json'):
            return (f"File: {filepath}\n"
                    f"Format: JSON\n"
                    f"First {len(content_lines)} lines raw content:\n" + "\n".join(content_lines))
        else:
            return (f"File: {filepath}\n"
                    f"Format: Text\n"
                    f"First {len(content_lines)} lines raw content:\n" + "\n".join(content_lines))
                
    except Exception as e:
        return f"Error reading file {filepath}: {e}"
