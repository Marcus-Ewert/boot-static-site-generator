import unittest

from textnode import TextType, TextNode
from htmlnode import HTMLNode, ParentNode, LeafNode
from converter import *

class TestConverter(unittest.TestCase):

    def test_text(self):
        node = TextNode("This is a text node", TextType.TEXT)
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.tag, None)
        self.assertIsInstance(html_node, LeafNode)
        self.assertEqual(html_node.value, "This is a text node")

    def test_bold(self):
        node = TextNode("This is a bold node", TextType.BOLD)
        html_node = text_node_to_html_node(node)
        self.assertIsInstance(html_node, LeafNode)
        self.assertEqual(html_node.value, "This is a bold node")
        self.assertEqual(html_node.tag, "b")

    def test_italic(self):
        node = TextNode("This is an italic node", TextType.ITALIC)
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.value, "This is an italic node")
        self.assertEqual(html_node.tag, "i")

    def test_code(self):
        node = TextNode("This is a code node", TextType.CODE)
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.value, "This is a code node")
        self.assertEqual(html_node.tag, "code")

    def test_link(self):
        node = TextNode("This is a link node", TextType.LINK, "localhost:8888")
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.value, "This is a link node")
        self.assertEqual(html_node.tag, "a")
        self.assertEqual(html_node.props, {"href": "localhost:8888"})

    def test_img(self):
        node = TextNode("This is an img node", TextType.IMAGE, "localhost:8888")
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.value, "")
        self.assertEqual(html_node.tag, "img")
        self.assertEqual(html_node.props, {"src": "localhost:8888", "alt": "This is an img node"})

    

    # Extractions

    def test_extract_markdown_images_1(self):
        matches = extract_markdown_images(
            "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png)"
        )
        self.assertListEqual(matches, [("image", "https://i.imgur.com/zjjcJKZ.png")])
    
    def test_extract_markdown_images_2(self):
        text = "This is text with a ![rick roll](https://i.imgur.com/aKaOqIh.gif) and ![obi wan](https://i.imgur.com/fJRm4Vk.jpeg)"
        matches = extract_markdown_images(text)
        self.assertListEqual(matches, [("rick roll","https://i.imgur.com/aKaOqIh.gif"),("obi wan","https://i.imgur.com/fJRm4Vk.jpeg")])

    def test_extract_markdown_images_3(self):
        text = "This is text with a ![]()"
        matches = extract_markdown_images(text)
        self.assertListEqual(matches, [("","")])

    def test_extract_markdown_images_4(self):
        text = "This is text with a ![(localhost:8888)"
        matches = extract_markdown_images(text)
        self.assertListEqual(matches, [])


    def test_extract_markdown_link_1(self):
        text = "This is text with a link [to boot dev](https://www.boot.dev) and [to youtube](https://www.youtube.com/@bootdotdev)"
        matches = extract_markdown_links(text)
        self.assertListEqual(matches, [("to boot dev", "https://www.boot.dev"), ("to youtube", "https://www.youtube.com/@bootdotdev")])
    
    def test_extract_markdown_link_2(self):
        text = "This is text with a link [to boot dev](https://www.boot.dev)"
        matches = extract_markdown_links(text)
        self.assertListEqual(matches, [("to boot dev", "https://www.boot.dev")])
    
    def test_extract_markdown_link_3(self):
        text = "This is text with a link []()"
        matches = extract_markdown_links(text)
        self.assertListEqual(matches, [("","")])

    def test_extract_markdown_link_4(self):
        text = "This is text with a link to boot dev](https://www.boot.dev)"
        matches = extract_markdown_links(text)
        self.assertListEqual(matches, [])

    # Text Node Splitting

    def test_split_1(self):
        nodes = [
            TextNode("ich hab nen **fetten** Text.", TextType.TEXT),
            TextNode("ich hab nen _italic_ Text.", TextType.TEXT),
            TextNode("ich hab nen `code` Text.", TextType.TEXT),
            TextNode("ich hab nen normalen Text.", TextType.TEXT),
        ]
        nodes_result_step_1 = [
            TextNode("ich hab nen ", TextType.TEXT),
            TextNode("fetten", TextType.BOLD),
            TextNode(" Text.", TextType.TEXT),
            TextNode("ich hab nen _italic_ Text.", TextType.TEXT),
            TextNode("ich hab nen `code` Text.", TextType.TEXT),
            TextNode("ich hab nen normalen Text.", TextType.TEXT),
        ]
        nodes_result_step_2 = [
            TextNode("ich hab nen ", TextType.TEXT),
            TextNode("fetten", TextType.BOLD),
            TextNode(" Text.", TextType.TEXT),
            TextNode("ich hab nen ", TextType.TEXT),
            TextNode("italic", TextType.ITALIC),
            TextNode(" Text.", TextType.TEXT),
            TextNode("ich hab nen `code` Text.", TextType.TEXT),
            TextNode("ich hab nen normalen Text.", TextType.TEXT),
        ]
        nodes_result_step_3 = [
            TextNode("ich hab nen ", TextType.TEXT),
            TextNode("fetten", TextType.BOLD),
            TextNode(" Text.", TextType.TEXT),
            TextNode("ich hab nen ", TextType.TEXT),
            TextNode("italic", TextType.ITALIC),
            TextNode(" Text.", TextType.TEXT),
            TextNode("ich hab nen ", TextType.TEXT),
            TextNode("code", TextType.CODE),
            TextNode(" Text.", TextType.TEXT),
            TextNode("ich hab nen normalen Text.", TextType.TEXT),
        ]
        nodes_1 = split_nodes_delimiter(nodes, "**", TextType.BOLD)
        nodes_2 = split_nodes_delimiter(nodes_1, "_", TextType.ITALIC)
        nodes_3 = split_nodes_delimiter(nodes_2, "`", TextType.CODE)
        self.assertListEqual(nodes_1, nodes_result_step_1)
        self.assertListEqual(nodes_2, nodes_result_step_2)
        self.assertListEqual(nodes_3, nodes_result_step_3)

    def test_split_2(self):
        nodes = [
            TextNode("Beispiel mit **fettem** und _italic_ Text in Einem.", TextType.TEXT),
        ]
        node_result_1 = [
            TextNode("Beispiel mit ", TextType.TEXT),
            TextNode("fettem", TextType.BOLD),
            TextNode(" und _italic_ Text in Einem.", TextType.TEXT),
        ]
        node_result_2 = [
            TextNode("Beispiel mit ", TextType.TEXT),
            TextNode("fettem", TextType.BOLD),
            TextNode(" und ", TextType.TEXT),
            TextNode("italic", TextType.ITALIC),
            TextNode(" Text in Einem.", TextType.TEXT),
        ]
        nodes_1 = split_nodes_delimiter(nodes, "**", TextType.BOLD)
        nodes_2 = split_nodes_delimiter(nodes_1, "_", TextType.ITALIC)
        self.assertListEqual(nodes_1, node_result_1)
        self.assertListEqual(nodes_2, node_result_2)

    def test_split_3(self):
        nodes = [
            TextNode("Beispiel mit **zwei** Mal **fett**", TextType.TEXT),
        ]
        node_result_1 = [
            TextNode("Beispiel mit ", TextType.TEXT),
            TextNode("zwei", TextType.BOLD),
            TextNode(" Mal ", TextType.TEXT),
            TextNode("fett", TextType.BOLD),
        ]
        nodes_1 = split_nodes_delimiter(nodes, "**", TextType.BOLD)
        self.assertListEqual(nodes_1, node_result_1)

    def test_exception(self):
        node_list = [TextNode("Beispieltext mit offenen `code`` Zeichen", TextType.TEXT)]
        self.assertRaises(Exception, split_nodes_delimiter, node_list, "`", TextType.CODE)

    # link splitting

    def test_split_links_1(self):
        node = TextNode(
            "This is text with an [image](https://i.imgur.com/zjjcJKZ.png) and another [second image](https://i.imgur.com/3elNhQu.png)",
            TextType.TEXT,
        )
        new_nodes = split_nodes_link([node])
        self.assertListEqual(
            [
                TextNode("This is text with an ", TextType.TEXT),
                TextNode("image", TextType.LINK, "https://i.imgur.com/zjjcJKZ.png"),
                TextNode(" and another ", TextType.TEXT),
                TextNode(
                    "second image", TextType.LINK, "https://i.imgur.com/3elNhQu.png"
                ),
            ],
            new_nodes,
        )
    
    def test_split_links_2(self):
        node = TextNode("This one has no links", TextType.TEXT,)
        new_nodes = split_nodes_link([node])
        self.assertListEqual([TextNode("This one has no links", TextType.TEXT),], new_nodes,)
    
    def test_split_links_3(self):
        new_nodes = split_nodes_link([])
        self.assertListEqual([], new_nodes,)
    
    # image splitting

    def test_split_images_1(self):
        node = TextNode(
            "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png) and another ![second image](https://i.imgur.com/3elNhQu.png)",
            TextType.TEXT,
        )
        new_nodes = split_nodes_image([node])
        self.assertListEqual(
            [
                TextNode("This is text with an ", TextType.TEXT),
                TextNode("image", TextType.IMAGE, "https://i.imgur.com/zjjcJKZ.png"),
                TextNode(" and another ", TextType.TEXT),
                TextNode(
                    "second image", TextType.IMAGE, "https://i.imgur.com/3elNhQu.png"
                ),
            ],
            new_nodes,
        )

    def test_split_images_2(self):
        node = TextNode("This one has no images", TextType.TEXT,)
        new_nodes = split_nodes_link([node])
        self.assertListEqual([TextNode("This one has no images", TextType.TEXT),], new_nodes,)
    
    def test_split_images_3(self):
        new_nodes = split_nodes_link([])
        self.assertListEqual([], new_nodes,)

    # text to text node

    def test_text_to_text_node_empty(self):
        text = ""
        result = text_to_textnodes(text)
        expected = []
        self.assertListEqual(expected, result)

    def test_text_to_text_node_1(self):
        text = "This is **text** with an _italic_ word and a `code block` and an ![obi wan image](https://i.imgur.com/fJRm4Vk.jpeg) and a [link](https://boot.dev)"
        result = text_to_textnodes(text)
        expected = [
            TextNode("This is ", TextType.TEXT),
            TextNode("text", TextType.BOLD),
            TextNode(" with an ", TextType.TEXT),
            TextNode("italic", TextType.ITALIC),
            TextNode(" word and a ", TextType.TEXT),
            TextNode("code block", TextType.CODE),
            TextNode(" and an ", TextType.TEXT),
            TextNode("obi wan image", TextType.IMAGE, "https://i.imgur.com/fJRm4Vk.jpeg"),
            TextNode(" and a ", TextType.TEXT),
            TextNode("link", TextType.LINK, "https://boot.dev"),
        ]
        self.assertListEqual(expected, result)

    def test_text_to_text_node_2(self):
        text = "This is **text** that **is** just **some** random **fat** words"
        result = text_to_textnodes(text)
        expected = [
            TextNode("This is ", TextType.TEXT),
            TextNode("text", TextType.BOLD),
            TextNode(" that ", TextType.TEXT),
            TextNode("is", TextType.BOLD),
            TextNode(" just ", TextType.TEXT),
            TextNode("some", TextType.BOLD),
            TextNode(" random ", TextType.TEXT),
            TextNode("fat", TextType.BOLD),
            TextNode(" words", TextType.TEXT),
        ]
        self.assertListEqual(expected, result)

    def test_text_to_text_node_wrong_markdown(self):
        text = "some text with **wrong** markdown**"
        self.assertRaises(Exception, text_to_textnodes, text)

    # markdown document to text blocks

    def test_markdown_to_blocks_1(self):
        md = """
This is **bolded** paragraph

This is another paragraph with _italic_ text and `code` here
This is the same paragraph on a new line

- This is a list
- with items
"""
        blocks = markdown_to_blocks(md)
        self.assertEqual(
            blocks,
            [
                "This is **bolded** paragraph",
                "This is another paragraph with _italic_ text and `code` here\nThis is the same paragraph on a new line",
                "- This is a list\n- with items",
            ],
        )

    def test_markdown_to_blocks_2(self):
        md = """







"""
        blocks = markdown_to_blocks(md)
        self.assertEqual(blocks, [])

    # text block to block type

    def test_block_to_block_type_1(self):
        text_block = "ganz einfacher Text"
        self.assertEqual(block_to_block_type(text_block), BlockType.PARAGRAPH)
        text_block = "# Überschrift"
        self.assertEqual(block_to_block_type(text_block), BlockType.HEADING)
        text_block = "###### winzige Überschrift"
        self.assertEqual(block_to_block_type(text_block), BlockType.HEADING)
        text_block = ">Zitat-Block"
        self.assertEqual(block_to_block_type(text_block), BlockType.QUOTE_BLOCK)
        text_block = "```\nschöner Code Block\n```"
        self.assertEqual(block_to_block_type(text_block), BlockType.CODE_BLOCK)
        text_block = "- ungeordnete\n- Liste"
        self.assertEqual(block_to_block_type(text_block), BlockType.UNORDERED_LIST)
        text_block = "1. eine\n2. schön\n3. geordnete\n4. Liste!"
        self.assertEqual(block_to_block_type(text_block), BlockType.ORDERED_LIST)
    
    def test_block_to_block_type_2(self):
        text_block = ""
        self.assertEqual(block_to_block_type(text_block), BlockType.PARAGRAPH)
        text_block = "#keine Überschrift"
        self.assertEqual(block_to_block_type(text_block), BlockType.PARAGRAPH)
        text_block = "kein> Zitat-Block"
        self.assertEqual(block_to_block_type(text_block), BlockType.PARAGRAPH)
        text_block = "```kein Code Block``"
        self.assertEqual(block_to_block_type(text_block), BlockType.PARAGRAPH)
        text_block = "-- fehlerhafte \n- ungeordnete\n- Liste"
        self.assertEqual(block_to_block_type(text_block), BlockType.PARAGRAPH)
        text_block = "1. eine\n1. fehlerhafte\n3. geordnete\n4. Liste!"
        self.assertEqual(block_to_block_type(text_block), BlockType.PARAGRAPH)


    def test_paragraph(self):
        md = """
This is **bolded** paragraph
text in a p
tag here

"""

        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><p>This is <b>bolded</b> paragraph text in a p tag here</p></div>",
        )

    def test_paragraphs(self):
        md = """
This is **bolded** paragraph
text in a p
tag here

This is another paragraph with _italic_ text and `code` here

"""

        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><p>This is <b>bolded</b> paragraph text in a p tag here</p><p>This is another paragraph with <i>italic</i> text and <code>code</code> here</p></div>",
        )

    def test_lists(self):
        md = """
- This is a list
- with items
- and _more_ items

1. This is an `ordered` list
2. with items
3. and more items

"""

        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><ul><li>This is a list</li><li>with items</li><li>and <i>more</i> items</li></ul><ol><li>This is an <code>ordered</code> list</li><li>with items</li><li>and more items</li></ol></div>",
        )

    def test_headings(self):
        md = """
# this is an h1

this is paragraph text

## this is an h2
"""

        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><h1>this is an h1</h1><p>this is paragraph text</p><h2>this is an h2</h2></div>",
        )

    def test_blockquote(self):
        md = """
> This is a
> blockquote block

this is paragraph text

"""

        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><blockquote>This is a blockquote block</blockquote><p>this is paragraph text</p></div>",
        )

    def test_code(self):
        md = """
```
This is text that _should_ remain
the **same** even with inline stuff
```
"""

        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><pre><code>This is text that _should_ remain\nthe **same** even with inline stuff\n</code></pre></div>",
        )

    def test_extract_title(self):
        text_block = "# eine einfache Überschrift"
        self.assertEqual(extract_title(text_block), "eine einfache Überschrift")
        text_block = """eine falsche Überschrift

# die erste richtige Überschrift

# eine zweite Überschrift zum Überspringen        
"""
        self.assertEqual(extract_title(text_block), "die erste richtige Überschrift")
        text_block = "keine Überschrift"
        self.assertRaises(Exception, extract_title, text_block)


if __name__ == "__main__":
    unittest.main()