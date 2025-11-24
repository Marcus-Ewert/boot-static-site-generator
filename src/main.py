import re
import os
import shutil
import sys
from textnode import TextNode, TextType
from htmlnode import HTMLNode, ParentNode, LeafNode
from converter import extract_markdown_images, extract_markdown_links, text_node_to_html_node, split_nodes_delimiter, split_nodes_link, extract_title
from utils import copy_files
from web_page_generator import generate_pages_recursive



    

def main():
    basepath = "/"
    if len(sys.argv) > 1:
        basepath = sys.argv[1]
    copy_files("static", "docs")
    generate_pages_recursive(basepath, "content", "template.html", "docs")
main()