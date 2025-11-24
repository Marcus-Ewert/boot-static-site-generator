import os
from htmlnode import HTMLNode, ParentNode, LeafNode
from converter import markdown_to_html_node, extract_title

def generate_page(basepath, from_path, template_path, dest_path):
    print(f"Generating page from {from_path} to {dest_path} using {template_path}")
    markdown = get_file_text(from_path)
    template = get_file_text(template_path)
    html = markdown_to_html_node(markdown).to_html()
    title = extract_title(markdown)
    template = template.replace("{{ Title }}", title)
    template = template.replace("{{ Content }}", html)
    template = template.replace("href=\"/", f"href=\"{basepath}")
    template = template.replace("src=\"/", f"src=\"{basepath}")
    if not os.path.exists(os.path.dirname(dest_path)):
        os.makedirs(os.path.dirname(dest_path), exist_ok=True)
    with open(dest_path, "w") as f:
        f.write(template)


def get_file_text(path):
    text = ""
    with open(path) as f:
        text = f.read()
    return text

def generate_pages_recursive(basepath, dir_path_content, template_path, dest_dir_path):
    if not os.path.exists(dir_path_content):
        raise FileNotFoundError("Error: Source not found")
    if not os.path.isdir(dir_path_content):
        raise Exception("Error: source is not a directory")
    for file in os.listdir(dir_path_content):
        file_path = os.path.join(dir_path_content, file)
        if os.path.isfile(file_path) and file.endswith(".md"):
            file_destination = os.path.join(dest_dir_path, file[:-3] + ".html")
            generate_page(basepath, file_path, template_path, file_destination)
        if os.path.isdir(file_path):
            file_destination = os.path.join(dest_dir_path, file)
            generate_pages_recursive(basepath, file_path, template_path, file_destination)

