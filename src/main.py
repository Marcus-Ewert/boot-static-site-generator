import re
import os
import shutil
from textnode import TextNode, TextType
from htmlnode import HTMLNode, ParentNode, LeafNode
from converter import extract_markdown_images, extract_markdown_links, text_node_to_html_node, split_nodes_delimiter, split_nodes_link, extract_title
from utils import copy_files
from web_page_generator import generate_pages_recursive



    

def main():
    copy_files("static", "public")
    generate_pages_recursive("content", "template.html", "public")
    print(os.listdir("static"))
main()