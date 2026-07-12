import json
from typing import Dict, Any, List
from playwright.async_api import Page

class DOMParser:
    """
    Parses the DOM of a Playwright Page and extracts a simplified text-based representation
    focused on interactive elements and readable text.
    """
    
    # JavaScript injected into the page to parse the DOM efficiently.
    # It checks for visibility, assigns unique IDs to interactive elements,
    # and builds a clean tree.
    _EXTRACT_SCRIPT = """
    () => {
        let nodeIdCounter = 0;
        const interactiveTags = new Set(['A', 'BUTTON', 'INPUT', 'SELECT', 'TEXTAREA']);
        
        function isVisible(el) {
            if (el.nodeType !== Node.ELEMENT_NODE) return true;
            const style = window.getComputedStyle(el);
            if (style.display === 'none' || style.visibility === 'hidden' || style.opacity === '0') {
                return false;
            }
            const rect = el.getBoundingClientRect();
            if (rect.width === 0 || rect.height === 0) return false;
            return true;
        }

        function buildTree(node) {
            if (node.nodeType === Node.TEXT_NODE) {
                const text = node.textContent.trim();
                if (text) {
                    return { type: 'text', content: text };
                }
                return null;
            }

            if (node.nodeType !== Node.ELEMENT_NODE) return null;
            if (!isVisible(node)) return null;
            
            // Skip script and style tags completely
            if (node.tagName === 'SCRIPT' || node.tagName === 'STYLE' || node.tagName === 'NOSCRIPT' || node.tagName === 'SVG') {
                return null;
            }

            const isInteractive = interactiveTags.has(node.tagName) || node.onclick != null || node.getAttribute('role') === 'button';
            
            let elementData = {
                tagName: node.tagName.toLowerCase(),
                interactive: isInteractive,
                attributes: {},
                children: []
            };

            if (isInteractive) {
                elementData.id = nodeIdCounter++;
                node.setAttribute('data-agent-id', elementData.id);
                // Capture important attributes
                for (const attr of ['href', 'type', 'name', 'value', 'placeholder', 'aria-label']) {
                    const val = node.getAttribute(attr);
                    if (val) elementData.attributes[attr] = val;
                }
            }

            for (const child of node.childNodes) {
                const childTree = buildTree(child);
                if (childTree) {
                    elementData.children.push(childTree);
                }
            }

            // Collapse unnecessary wrappers that only contain text or single children
            if (!isInteractive && elementData.children.length === 0) {
                return null;
            }

            return elementData;
        }

        const root = buildTree(document.body);
        return root;
    }
    """

    @staticmethod
    def _tree_to_markdown(node: Dict[str, Any], indent: int = 0) -> str:
        """Converts the JSON tree into a markdown-like text representation."""
        if not node:
            return ""
            
        if node.get('type') == 'text':
            return "  " * indent + node['content'] + "\\n"
            
        markdown = ""
        tag = node.get('tagName')
        
        # Build node representation
        node_str = f"<{tag}"
        if node.get('interactive'):
            node_str += f" id={node.get('id')}"
            
        attrs = node.get('attributes', {})
        for k, v in attrs.items():
            node_str += f" {k}='{v}'"
            
        node_str += ">"
        
        # If it's a semantic block element, we add it explicitly.
        # Otherwise, if it's just a wrapper (div/span) without interactability and just text, 
        # we might just render the text. But for now let's render everything to see structure.
        if tag in ['h1', 'h2', 'h3', 'h4', 'h5', 'h6']:
            prefix = "#" * int(tag[1]) + " "
            children_text = "".join([DOMParser._tree_to_markdown(c, 0).strip() for c in node.get('children', [])])
            markdown += "  " * indent + prefix + children_text + "\\n"
        else:
            is_block = tag in ['div', 'section', 'article', 'main', 'header', 'footer', 'p', 'ul', 'li']
            
            if node.get('interactive'):
                markdown += "  " * indent + node_str + "\\n"
                child_indent = indent + 1
            else:
                # To reduce noise, don't print non-interactive wrappers if they don't have semantic meaning
                if is_block:
                    child_indent = indent
                else:
                    child_indent = indent

            for child in node.get('children', []):
                markdown += DOMParser._tree_to_markdown(child, child_indent)
                
            if node.get('interactive'):
                markdown += "  " * indent + f"</{tag}>\\n"

        return markdown

    @classmethod
    async def parse(cls, page: Page) -> str:
        """
        Executes the JS on the page and returns a Markdown representation of the actionable DOM.
        """
        tree = await page.evaluate(cls._EXTRACT_SCRIPT)
        
        # Post-process tree in python to convert it to a readable string for the LLM
        # We can format it as a simplified Markdown/HTML hybrid
        markdown = cls._tree_to_markdown(tree)
        
        # Clean up multiple empty lines
        lines = [line.rstrip() for line in markdown.split('\\n')]
        cleaned_lines = [line for line in lines if line]
        
        return "\\n".join(cleaned_lines)
