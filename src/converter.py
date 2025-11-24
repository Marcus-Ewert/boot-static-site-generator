import re
from enum import Enum

from textnode import TextType, TextNode
from htmlnode import HTMLNode, ParentNode, LeafNode

class BlockType(Enum):
    HEADING = "heading"
    CODE_BLOCK = "code_block"
    QUOTE_BLOCK = "quote_block"
    UNORDERED_LIST = "unordered_list"
    ORDERED_LIST = "ordered_list"
    PARAGRAPH = "paragraph"

def block_to_block_type(text_block):
    lines = text_block.split("\n")

    if re.match(r"#{1,6} .+", text_block):
        return BlockType.HEADING
    
    if text_block.startswith("```") and lines[-1].startswith("```") and len(lines) > 1:
        return BlockType.CODE_BLOCK
    
    is_quote_block = True
    for line in lines:
        if not line.startswith(">"):
            is_quote_block = False
            break
    if is_quote_block:
        return BlockType.QUOTE_BLOCK
    
    is_unordered_list = True
    for line in lines:
        if not line.startswith("- "):
            is_unordered_list = False
            break
    if is_unordered_list:
        return BlockType.UNORDERED_LIST
    
    is_ordered_list = True
    for i in range(0, len(lines)):
        if not lines[i].startswith(f"{i+1}. "):
            is_ordered_list = False
            break 
    if is_ordered_list:
        return BlockType.ORDERED_LIST
    
    return BlockType.PARAGRAPH

def split_nodes_delimiter(old_nodes, delimiter, text_type):
    new_nodes = []
    for old_node in old_nodes:
        if old_node.text_type is not TextType.TEXT:
            new_nodes.append(old_node)
            continue
        splits = old_node.text.split(delimiter)
        for i in range(0, len(splits)):
            if i % 2 == 1:
                if len(splits) <= i + 1:
                    raise Exception(f"Invalid Markdown Syntax: missing closing delimiter for \"{delimiter}\" in \"{old_node.text}\"")
                else:
                    new_nodes.append(TextNode(splits[i], text_type))
            else:
                if splits[i] != "":
                    new_nodes.append(TextNode(splits[i], TextType.TEXT))
    return new_nodes

def extract_markdown_images(text):
    pattern = r"!\[([^\[\]]*)\]\(([^\(\)]*)\)"
    res = re.findall(pattern, text)
    return res

def split_nodes_image(old_nodes):
    new_nodes = []
    for old_node in old_nodes:
        if old_node.text_type is not TextType.TEXT:
            new_nodes.append(old_node)
            continue
        matches = extract_markdown_images(old_node.text)
        splits = re.split(r"!\[[^\[\]]*\]\([^\(\)]*\)", old_node.text) # no capture groups
        if len(splits) - 1 != len(matches):
                raise Exception("Error: splitting didn't work properly")
        for part in splits:
            if part != "":
                new_nodes.append(TextNode(part, TextType.TEXT))
            if len(matches) > 0:
                matched = matches.pop(0)
                new_nodes.append(TextNode(matched[0], TextType.IMAGE, matched[1]))
    return new_nodes

def extract_markdown_links(text):
    pattern = r"(?<!!)\[([^\[\]]*)\]\(([^\(\)]*)\)"
    res = re.findall(pattern, text)
    return res

def split_nodes_link(old_nodes):
    new_nodes = []
    for old_node in old_nodes:
        if old_node.text_type is not TextType.TEXT:
            new_nodes.append(old_node)
            continue
        matches = extract_markdown_links(old_node.text)
        splits = re.split(r"(?<!!)\[[^\[\]]*\]\([^\(\)]*\)", old_node.text) # no capture groups 
        if len(splits) - 1 != len(matches):
                raise Exception("Error: splitting didn't work properly")
        for part in splits:
            if part != "":
                new_nodes.append(TextNode(part, TextType.TEXT))
            if len(matches) > 0:
                matched = matches.pop(0)
                new_nodes.append(TextNode(matched[0], TextType.LINK, matched[1]))
    return new_nodes


def text_node_to_html_node(text_node) -> HTMLNode:
    if text_node.text_type not in TextType:
        raise Exception("Invalid Text Type")
    match text_node.text_type:
        case TextType.TEXT:
            return LeafNode(None, text_node.text)
        case TextType.BOLD:
            return LeafNode("b", text_node.text)
        case TextType.ITALIC:
            return LeafNode("i", text_node.text)
        case TextType.CODE:
            return LeafNode("code", text_node.text)
        case TextType.LINK:
            return LeafNode("a", text_node.text, {"href": text_node.url})
        case TextType.IMAGE:
            return LeafNode("img", "", {"src": text_node.url, "alt": text_node.text})
    raise Exception("couldn't match Text Type")

def text_to_textnodes(text):
    result = [TextNode(text, TextType.TEXT)]
    result = split_nodes_delimiter(result, delimiter="**", text_type=TextType.BOLD)
    result = split_nodes_delimiter(result, delimiter="_", text_type=TextType.ITALIC)
    result = split_nodes_delimiter(result, delimiter="`", text_type=TextType.CODE)
    result = split_nodes_link(result)
    result = split_nodes_image(result)
    return result

def markdown_to_blocks(markdown):
    if len(markdown) == 0:
        return []
    return list(filter(lambda x: len(x) > 0, map(lambda x: x.strip(), markdown.split("\n\n"))))

def markdown_to_html_node(markdown):
    blocks = markdown_to_blocks(markdown)
    html_block_nodes = []
    for block in blocks:
        html_block_nodes.append(process_block(block))
    return ParentNode("div", html_block_nodes)
        

def process_block(block):
    block_type = block_to_block_type(block)
    match block_type:
        case BlockType.HEADING:
            level = count_hashes(block)
            text_nodes = text_to_textnodes(block[level + 1:])
            leaf_nodes = list(map(lambda x: text_node_to_html_node(x), text_nodes))
            return ParentNode(f"h{level}", leaf_nodes)

        case BlockType.QUOTE_BLOCK:
            block_without_quote_signs = " ".join(list(map(lambda x: x[2:], block.split("\n"))))
            text_nodes = text_to_textnodes(block_without_quote_signs)
            leaf_nodes = list(map(lambda x: text_node_to_html_node(x), text_nodes))
            return ParentNode("blockquote", leaf_nodes)
        
        case BlockType.CODE_BLOCK:
            cut_block = "\n".join(block.split("\n")[1:-1]) + "\n"
            return ParentNode("pre", [ParentNode("code", [LeafNode(None, cut_block)])])

        case BlockType.UNORDERED_LIST:
            lines = block.split("\n")
            li_nodes = []
            for line in lines:
                text_nodes = text_to_textnodes(line[2:])
                leaf_nodes = list(map(lambda x: text_node_to_html_node(x), text_nodes))
                li_nodes.append(ParentNode("li", leaf_nodes))
            return ParentNode("ul", li_nodes)
        
        case BlockType.ORDERED_LIST:
            lines = block.split("\n")
            li_nodes = []
            for i in range(0, len(lines)):
                offset = len(str(i+1)) + 2
                text_nodes = text_to_textnodes(lines[i][offset:])
                leaf_nodes = list(map(lambda x: text_node_to_html_node(x), text_nodes))
                li_nodes.append(ParentNode("li", leaf_nodes))
            return ParentNode("ol", li_nodes)
        
        case BlockType.PARAGRAPH:
            block_without_line_breaks = " ".join(block.split("\n"))
            text_nodes = text_to_textnodes(block_without_line_breaks)
            leaf_nodes = list(map(lambda x: text_node_to_html_node(x), text_nodes))
            return ParentNode("p", leaf_nodes)

def count_hashes(markdown_heading):
    level = 0
    for i in range(0, 6):
        if markdown_heading[i] != "#":
            break
        level += 1
    return level

def extract_title(markdown):
    title = ""
    for block in markdown.split("\n\n"):
        if block.startswith("# "):
            title = block[2:]
            break
    if title == "":
        raise Exception("Error: No Header found")
    return title