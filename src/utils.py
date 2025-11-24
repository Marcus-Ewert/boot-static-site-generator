import os
import shutil

def copy_files(source, destination):
    if not os.path.exists(source):
        raise FileNotFoundError("Error: Source not found")
    if not os.path.isdir(source):
        raise Exception("Error: source is not a directory")
    if os.path.exists(destination):
        shutil.rmtree(destination)
    os.mkdir(destination)
    for file in os.listdir(source):
        file_source = os.path.join(source, file)
        file_destination = os.path.join(destination, file)
        if os.path.isfile(file_source):
            shutil.copy(file_source, file_destination)
        if os.path.isdir(file_source):
            copy_files(file_source, file_destination)