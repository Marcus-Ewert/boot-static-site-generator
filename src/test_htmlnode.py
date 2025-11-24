import unittest

from htmlnode import HTMLNode, ParentNode, LeafNode


class TestHTMLNode(unittest.TestCase):
    
    
    
    def test_props_to_html_1(self):
        test_props = {
            "href": "https://www.google.com",
            "target": "_blank",
        }
        node = HTMLNode(props=test_props)
        html_props = node.props_to_html()
        self.assertEqual(html_props, " href=\"https://www.google.com\" target=\"_blank\"")
    
    def test_props_to_html_2(self):
        test_props = {
            "href": "https://www.google.com",
            "target": "_blank",
        }
        node = HTMLNode(tag="div")
        html_props = node.props_to_html()
        self.assertEqual(html_props, "")
    
    def test_props_to_html_3(self):
        test_props = {
            "href": "\"\"\"\"\"",
            "target": "\"\"\"\"\"",
        }
        node = HTMLNode(props=test_props)
        html_props = node.props_to_html()
        self.assertEqual(html_props, " href=\"\"\"\"\"\"\" target=\"\"\"\"\"\"\"")

    def test_to_html_props(self):
        node = HTMLNode(
            "div",
            "Hello, world!",
            None,
            {"class": "greeting", "href": "https://boot.dev"},
        )
        self.assertEqual(
            node.props_to_html(),
            ' class="greeting" href="https://boot.dev"',
        )

    def test_values(self):
        node = HTMLNode(
            "div",
            "I wish I could read",
        )
        self.assertEqual(
            node.tag,
            "div",
        )
        self.assertEqual(
            node.value,
            "I wish I could read",
        )
        self.assertEqual(
            node.children,
            None,
        )
        self.assertEqual(
            node.props,
            None,
        )

    def test_repr(self):
        node = HTMLNode(
            "p",
            "What a strange world",
            None,
            {"class": "primary"},
        )
        self.assertEqual(
            node.__repr__(),
            "HTMLNode(p, What a strange world, children: None, {'class': 'primary'})",
        )

    # --------- Parent Node --------------

    def test_parent_values(self):
        node = ParentNode(
            "div",
            [],
            {"id": "placeholder"},
        )
        self.assertEqual(
            node.tag,
            "div",
        )
        self.assertEqual(
            node.children,
            [],
        )
        self.assertEqual(
            node.props,
            {"id": "placeholder"},
        )

    def test_parent_repr(self):
        child_node = LeafNode("b", "hi")
        node = ParentNode(
            "p",
            [child_node],
            {"class": "primary"},
        )
        self.assertEqual(
            node.__repr__(),
            "ParentNode(p, [LeafNode(b, hi, None)], {'class': 'primary'})",
        )
        
    def test_to_html_empty_1(self):
        parent_node = ParentNode(None, None)
        self.assertRaisesRegex(ValueError, "Parent", parent_node.to_html)
    
    def test_to_html_empty_2(self):
        parent_node = ParentNode("div", [])
        self.assertEqual(parent_node.to_html(), "<div></div>")
    
    def test_to_html_with_children(self):
        child_node = LeafNode("span", "child")
        parent_node = ParentNode("div", [child_node])
        self.assertEqual(parent_node.to_html(), "<div><span>child</span></div>")

    def test_to_html_with_grandchildren_1(self):
        grandchild_node = LeafNode("b", "grandchild")
        child_node = ParentNode("span", [grandchild_node])
        parent_node = ParentNode("div", [child_node])
        self.assertEqual(
            parent_node.to_html(),
            "<div><span><b>grandchild</b></span></div>",
        )

    def test_to_html_with_grandchildren_2(self):
        grandchild_node_1 = LeafNode("b", "grandchild")
        grandchild_node_2 = LeafNode("b", "grandchild")
        grandchild_node_3 = LeafNode("a", "grandchild", {"href": "localhost:8888"})
        child_node_1 = ParentNode("p", [grandchild_node_1, grandchild_node_2])
        child_node_2 = ParentNode("span", [grandchild_node_3])
        parent_node = ParentNode("div", [child_node_1, child_node_2], {"id": "root"})
        self.assertEqual(
            parent_node.to_html(),
            "<div id=\"root\"><p><b>grandchild</b><b>grandchild</b></p><span><a href=\"localhost:8888\">grandchild</a></span></div>",
        )

    # --------- Leaf Node --------------


    def test_leaf_values(self):
        node = LeafNode(
            "div",
            "I wish I could read",
        )
        self.assertEqual(
            node.tag,
            "div",
        )
        self.assertEqual(
            node.value,
            "I wish I could read",
        )
        self.assertEqual(
            node.props,
            None,
        )

    def test_leaf_repr(self):
        node = LeafNode(
            "p",
            "What a strange world",
            {"class": "primary"},
        )
        self.assertEqual(
            node.__repr__(),
            "LeafNode(p, What a strange world, {'class': 'primary'})",
        )

    def test_leaf_to_html_1(self):
        node = LeafNode(
            "p",
            "This is a paragraph of text.",
        )
        self.assertEqual(
            node.to_html(),
            "<p>This is a paragraph of text.</p>",
        )

    def test_leaf_to_html_2(self):
        node = LeafNode(
            "a",
            "Click me!",
            {"href": "https://www.google.com"},
        )
        self.assertEqual(
            node.to_html(),
            "<a href=\"https://www.google.com\">Click me!</a>",
        )
        



if __name__ == "__main__":
    unittest.main()