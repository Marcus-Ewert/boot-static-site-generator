class HTMLNode():
    def __init__(self, tag=None, value=None, children=None, props=None) -> None:
        self.tag = tag
        self.value = value
        self.children = children
        self.props = props

    def to_html(self):
        raise NotImplementedError()
    
    def props_to_html(self) -> str:
        if self.props == None:
            return ""
        res = ""
        for prop in sorted(self.props):
            res += f" {prop}=\"{self.props[prop]}\""
        return res
    
    def __repr__(self) -> str:
        return f"HTMLNode({self.tag}, {self.value}, children: {self.children}, {self.props})"
        # res = "HTMLNode(\n"
        # if self.tag is None:
        #     res += f"Tag = None\n"
        # else:
        #     res += f"Tag = \"{self.tag}\"\n"
        
        # if self.value is None:
        #     res += f"Value = None\n"
        # else:
        #     res += f"Value = \"{self.value}\"\n"
        
        # if self.children is None:
        #     res += f"Children = None\n"
        # else:
        #     res += f"Children = [\n"
        #     for child in self.children:
        #         res += "\t" + str(child) + ",\n"
        #     res += "]\n"
        
        # if self.props is None:
        #     res += f"Props = None\n"
        # else:
        #     res += "Props = {\n"
        #     for prop in self.props:
        #         res += "\t" + f"\"{prop}\": \"{self.props[prop]}\",\n"
        #     res += "}\n"
        # res += ")\n"
        # return res
    
class LeafNode(HTMLNode):

    def __init__(self, tag, value, props=None) -> None:
        super().__init__(tag, value, None, props)

    def to_html(self):
        if self.value is None:
            raise ValueError("Leaf node has no value.")
        
        if self.tag is None:
            return str(self.value)
        
        return f"<{self.tag}{self.props_to_html()}>{self.value}</{self.tag}>"
    
    def __repr__(self) -> str:
        return f"LeafNode({self.tag}, {self.value}, {self.props})"


class ParentNode(HTMLNode):

    def __init__(self, tag, children, props=None) -> None:
        super().__init__(tag, None, children, props)

    def to_html(self):
        if self.tag is None:
            raise ValueError("Parent node has no tag.")
        
        if self.children is None:
            raise ValueError("Parent is missing children")
        
        child_array = []
        for child in self.children:
            child_array.append(child.to_html())

        return f"<{self.tag}{self.props_to_html()}>{"".join(child_array)}</{self.tag}>"
    
    def __repr__(self) -> str:
        return f"ParentNode({self.tag}, {self.children}, {self.props})"