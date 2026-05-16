#!/usr/bin/env python3
"""Python项目文档自动生成工具"""

import ast
import tokenize
import os
import sys
import json
import argparse
import re
from pathlib import Path
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple, Set
import html


class ModuleInfo:
    def __init__(self, name: str, filepath: str):
        self.name = name
        self.filepath = filepath
        self.docstring = ""
        self.classes: List[ClassInfo] = []
        self.functions: List[FunctionInfo] = []
        self.constants: List[ConstantInfo] = []
        self.mod_time = 0.0


class ClassInfo:
    def __init__(self, name: str, lineno: int):
        self.name = name
        self.lineno = lineno
        self.bases: List[str] = []
        self.docstring = ""
        self.methods: List[FunctionInfo] = []


class FunctionInfo:
    def __init__(self, name: str, lineno: int):
        self.name = name
        self.lineno = lineno
        self.params: List[ParamInfo] = []
        self.return_type = ""
        self.docstring = ""
        self.parsed_doc: DocstringSections = DocstringSections()


class ParamInfo:
    def __init__(self, name: str):
        self.name = name
        self.type_annotation = ""
        self.default_value = ""


class ConstantInfo:
    def __init__(self, name: str, value: str, lineno: int):
        self.name = name
        self.value = value
        self.lineno = lineno


class DocstringSections:
    def __init__(self):
        self.description = ""
        self.args: List[Dict[str, str]] = []
        self.returns: List[Dict[str, str]] = []
        self.raises: List[Dict[str, str]] = []
        self.examples = ""


class ClassMapping:
    def __init__(self):
        self.class_to_modules: Dict[str, List[str]] = {}
        self.module_classes: Dict[str, List[str]] = {}
    
    def add_class(self, class_name: str, module_name: str):
        if class_name not in self.class_to_modules:
            self.class_to_modules[class_name] = []
        if module_name not in self.class_to_modules[class_name]:
            self.class_to_modules[class_name].append(module_name)
        
        if module_name not in self.module_classes:
            self.module_classes[module_name] = []
        if class_name not in self.module_classes[module_name]:
            self.module_classes[module_name].append(class_name)
    
    def has_duplicate(self, class_name: str) -> bool:
        return class_name in self.class_to_modules and len(self.class_to_modules[class_name]) > 1
    
    def get_modules(self, class_name: str) -> List[str]:
        return self.class_to_modules.get(class_name, [])


class SourceParser(ast.NodeVisitor):
    def __init__(self, filepath: str):
        self.filepath = filepath
        self.module_name = Path(filepath).stem
        self.module_info = ModuleInfo(self.module_name, filepath)
        self.module_info.mod_time = os.path.getmtime(filepath)
        
    def parse(self) -> ModuleInfo:
        with open(self.filepath, 'r', encoding='utf-8') as f:
            source = f.read()
        
        tree = ast.parse(source, filename=self.filepath)
        self.module_info.docstring = ast.get_docstring(tree) or ""
        self._extract_constants(source)
        self.visit(tree)
        return self.module_info
    
    def _extract_constants(self, source: str):
        lines = source.split('\n')
        for i, line in enumerate(lines, 1):
            match = re.match(r'^([A-Z][A-Z0-9_]*)\s*=\s*(.+)$', line.strip())
            if match:
                name, value = match.groups()
                const = ConstantInfo(name, value.strip(), i)
                self.module_info.constants.append(const)
    
    def visit_ClassDef(self, node: ast.ClassDef):
        cls = ClassInfo(node.name, node.lineno)
        cls.docstring = ast.get_docstring(node) or ""
        cls.bases = [self._get_name(base) for base in node.bases]
        
        for item in node.body:
            if isinstance(item, ast.FunctionDef):
                method = self._parse_function(item)
                cls.methods.append(method)
        
        self.module_info.classes.append(cls)
        self.generic_visit(node)
    
    def visit_FunctionDef(self, node: ast.FunctionDef):
        if not any(isinstance(parent, ast.ClassDef) for parent in self._get_parents(node)):
            func = self._parse_function(node)
            self.module_info.functions.append(func)
        self.generic_visit(node)
    
    def _get_parents(self, node: ast.AST) -> List[ast.AST]:
        parents = []
        for child in ast.walk(node):
            if hasattr(child, 'body') and node in child.body:
                parents.append(child)
        return parents
    
    def _parse_function(self, node: ast.FunctionDef) -> FunctionInfo:
        func = FunctionInfo(node.name, node.lineno)
        func.docstring = ast.get_docstring(node) or ""
        
        for arg in node.args.args:
            param = ParamInfo(arg.arg)
            if arg.annotation:
                param.type_annotation = self._get_name(arg.annotation)
            func.params.append(param)
        
        if node.args.vararg:
            param = ParamInfo(f"*{node.args.vararg.arg}")
            if node.args.vararg.annotation:
                param.type_annotation = self._get_name(node.args.vararg.annotation)
            func.params.append(param)
        
        if node.args.kwarg:
            param = ParamInfo(f"**{node.args.kwarg.arg}")
            if node.args.kwarg.annotation:
                param.type_annotation = self._get_name(node.args.kwarg.annotation)
            func.params.append(param)
        
        if node.returns:
            func.return_type = self._get_name(node.returns)
        
        func.parsed_doc = DocstringParser.parse(func.docstring)
        return func
    
    def _get_name(self, node: ast.AST) -> str:
        if isinstance(node, ast.Name):
            return node.id
        elif isinstance(node, ast.Attribute):
            return f"{self._get_name(node.value)}.{node.attr}"
        elif isinstance(node, ast.Subscript):
            return f"{self._get_name(node.value)}[{self._get_name(node.slice)}]"
        elif isinstance(node, ast.Constant):
            return repr(node.value)
        elif isinstance(node, ast.List):
            return f"[{', '.join(self._get_name(elem) for elem in node.elts)}]"
        elif isinstance(node, ast.Tuple):
            return f"({', '.join(self._get_name(elem) for elem in node.elts)})"
        else:
            return ast.unparse(node) if hasattr(ast, 'unparse') else ''


class DocstringParser:
    @staticmethod
    def parse(docstring: str) -> DocstringSections:
        sections = DocstringSections()
        if not docstring:
            return sections
        
        lines = docstring.strip().split('\n')
        sections.description = lines[0].strip()
        
        style = DocstringParser._detect_style(docstring)
        
        if style == 'google':
            return DocstringParser._parse_google(docstring, sections)
        elif style == 'numpy':
            return DocstringParser._parse_numpy(docstring, sections)
        elif style == 'rst':
            return DocstringParser._parse_rst(docstring, sections)
        
        return sections
    
    @staticmethod
    def _detect_style(docstring: str) -> str:
        if re.search(r'^Args:', docstring, re.MULTILINE):
            return 'google'
        if re.search(r'^Parameters', docstring, re.MULTILINE):
            return 'numpy'
        if re.search(r':param', docstring) or re.search(r':return:', docstring):
            return 'rst'
        return 'google'
    
    @staticmethod
    def _get_indent_level(line: str) -> int:
        return len(line) - len(line.lstrip())
    
    @staticmethod
    def _parse_google(docstring: str, sections: DocstringSections) -> DocstringSections:
        lines = docstring.split('\n')
        current_section = 'description'
        current_lines: List[str] = []
        current_arg: Optional[Dict[str, str]] = None
        first_arg_indent: Optional[int] = None
        
        for line in lines:
            stripped = line.strip()
            current_indent = DocstringParser._get_indent_level(line)
            
            if stripped in ('Args:', 'Parameters:', 'Arguments:'):
                sections.description = '\n'.join(current_lines).strip()
                current_section = 'args'
                current_lines = []
                first_arg_indent = None
                continue
            elif stripped == 'Returns:':
                if current_section == 'args' and current_arg:
                    sections.args.append(current_arg)
                current_section = 'returns'
                current_lines = []
                continue
            elif stripped == 'Raises:':
                if current_section == 'args' and current_arg:
                    sections.args.append(current_arg)
                if current_section == 'returns' and current_lines:
                    sections.returns.append({'desc': '\n'.join(current_lines).strip()})
                current_section = 'raises'
                current_lines = []
                continue
            elif stripped == 'Examples:':
                if current_section == 'args' and current_arg:
                    sections.args.append(current_arg)
                if current_section == 'returns' and current_lines:
                    sections.returns.append({'desc': '\n'.join(current_lines).strip()})
                if current_section == 'raises' and current_lines:
                    sections.raises.append({'desc': '\n'.join(current_lines).strip()})
                current_section = 'examples'
                current_lines = []
                continue
            
            if current_section == 'description':
                current_lines.append(stripped)
            elif current_section == 'args':
                match = re.match(r'^(\w+)\s*(?:\(([^)]+)\))?\s*:\s*(.*)$', stripped)
                if match:
                    if current_arg:
                        sections.args.append(current_arg)
                    name, type_, desc = match.groups()
                    current_arg = {'name': name, 'type': type_ or '', 'desc': desc}
                    if first_arg_indent is None:
                        first_arg_indent = current_indent
                elif current_arg and stripped:
                    if first_arg_indent is not None and current_indent > first_arg_indent:
                        current_arg['desc'] += ' ' + stripped
                    elif first_arg_indent is not None and current_indent <= first_arg_indent:
                        pass
                    else:
                        current_arg['desc'] += ' ' + stripped
            elif current_section == 'returns':
                match = re.match(r'^(\w+)\s*:\s*(.*)$', stripped)
                if match:
                    type_, desc = match.groups()
                    sections.returns.append({'type': type_, 'desc': desc})
                else:
                    current_lines.append(stripped)
            elif current_section == 'raises':
                match = re.match(r'^(\w+)\s*:\s*(.*)$', stripped)
                if match:
                    exc, desc = match.groups()
                    sections.raises.append({'exception': exc, 'desc': desc})
                else:
                    current_lines.append(stripped)
            elif current_section == 'examples':
                current_lines.append(line)
        
        if current_section == 'args' and current_arg:
            sections.args.append(current_arg)
        elif current_section == 'returns' and current_lines:
            sections.returns.append({'desc': '\n'.join(current_lines).strip()})
        elif current_section == 'raises' and current_lines:
            sections.raises.append({'desc': '\n'.join(current_lines).strip()})
        elif current_section == 'examples':
            sections.examples = '\n'.join(current_lines).strip()
        
        return sections
    
    @staticmethod
    def _parse_numpy(docstring: str, sections: DocstringSections) -> DocstringSections:
        lines = docstring.split('\n')
        current_section = 'description'
        current_lines: List[str] = []
        first_arg_indent: Optional[int] = None
        
        for i, line in enumerate(lines):
            stripped = line.strip()
            current_indent = DocstringParser._get_indent_level(line)
            
            if stripped in ('Parameters', 'Other Parameters'):
                if i + 1 < len(lines) and re.match(r'^[-=]+$', lines[i + 1].strip()):
                    sections.description = '\n'.join(current_lines).strip()
                    current_section = 'args'
                    current_lines = []
                    first_arg_indent = None
                    continue
            elif stripped == 'Returns':
                if i + 1 < len(lines) and re.match(r'^[-=]+$', lines[i + 1].strip()):
                    current_section = 'returns'
                    current_lines = []
                    continue
            elif stripped == 'Raises':
                if i + 1 < len(lines) and re.match(r'^[-=]+$', lines[i + 1].strip()):
                    current_section = 'raises'
                    current_lines = []
                    continue
            elif stripped == 'Examples':
                if i + 1 < len(lines) and re.match(r'^[-=]+$', lines[i + 1].strip()):
                    current_section = 'examples'
                    current_lines = []
                    continue
            
            if current_section == 'description':
                current_lines.append(stripped)
            elif current_section == 'args':
                match = re.match(r'^(\w+)\s*:\s*(.+)$', stripped)
                if match:
                    name, type_ = match.groups()
                    sections.args.append({'name': name, 'type': type_, 'desc': ''})
                    if first_arg_indent is None:
                        first_arg_indent = current_indent
                elif sections.args and stripped:
                    if first_arg_indent is not None and current_indent > first_arg_indent:
                        sections.args[-1]['desc'] += ' ' + stripped
                    elif first_arg_indent is not None and current_indent <= first_arg_indent:
                        pass
                    else:
                        sections.args[-1]['desc'] += ' ' + stripped
            elif current_section == 'returns':
                match = re.match(r'^(\w+)\s*:\s*(.+)$', stripped)
                if match:
                    name, type_ = match.groups()
                    sections.returns.append({'name': name, 'type': type_, 'desc': ''})
                elif sections.returns and stripped:
                    sections.returns[-1]['desc'] += ' ' + stripped
            elif current_section == 'raises':
                match = re.match(r'^(\w+)\s*:$', stripped)
                if match:
                    exc = match.group(1)
                    sections.raises.append({'exception': exc, 'desc': ''})
                elif sections.raises and stripped:
                    sections.raises[-1]['desc'] += ' ' + stripped
            elif current_section == 'examples':
                current_lines.append(line)
        
        if current_section == 'examples':
            sections.examples = '\n'.join(current_lines).strip()
        
        return sections
    
    @staticmethod
    def _parse_rst(docstring: str, sections: DocstringSections) -> DocstringSections:
        lines = docstring.split('\n')
        current_lines: List[str] = []
        
        for line in lines:
            stripped = line.strip()
            current_indent = DocstringParser._get_indent_level(line)
            
            match = re.match(r':param\s+(\w+):\s*(.*)', stripped)
            if match:
                if current_lines and not sections.description:
                    sections.description = '\n'.join(current_lines).strip()
                    current_lines = []
                name, desc = match.groups()
                sections.args.append({'name': name, 'type': '', 'desc': desc})
                continue
            
            match = re.match(r':type\s+(\w+):\s*(.*)', stripped)
            if match:
                name, type_ = match.groups()
                for arg in sections.args:
                    if arg['name'] == name:
                        arg['type'] = type_
                        break
                continue
            
            match = re.match(r':returns?:\s*(.*)', stripped)
            if match:
                desc = match.group(1)
                sections.returns.append({'type': '', 'desc': desc})
                continue
            
            match = re.match(r':rtype:\s*(.*)', stripped)
            if match:
                type_ = match.group(1)
                if sections.returns:
                    sections.returns[-1]['type'] = type_
                continue
            
            match = re.match(r':raises?\s+(\w+):\s*(.*)', stripped)
            if match:
                exc, desc = match.groups()
                sections.raises.append({'exception': exc, 'desc': desc})
                continue
            
            if sections.args and current_indent > 4 and sections.args[-1]['desc']:
                sections.args[-1]['desc'] += ' ' + stripped.strip()
            elif sections.returns and current_indent > 4 and sections.returns[-1]['desc']:
                sections.returns[-1]['desc'] += ' ' + stripped.strip()
            elif sections.raises and current_indent > 4 and sections.raises[-1]['desc']:
                sections.raises[-1]['desc'] += ' ' + stripped.strip()
            elif not sections.description:
                current_lines.append(stripped)
        
        if not sections.description and current_lines:
            sections.description = '\n'.join(current_lines).strip()
        
        return sections


class MarkdownGenerator:
    def __init__(self, module_info: ModuleInfo, class_mapping: ClassMapping):
        self.module = module_info
        self.class_mapping = class_mapping
    
    def generate(self) -> str:
        lines = []
        lines.append(f"# {self.module.name}")
        lines.append("")
        
        if self.module.docstring:
            lines.append(self.module.docstring.strip())
            lines.append("")
        
        if self.module.constants:
            lines.append("## 模块常量")
            lines.append("")
            for const in self.module.constants:
                lines.append(f"- `{const.name}` = `{const.value}`")
            lines.append("")
        
        if self.module.classes:
            lines.append("## 类")
            lines.append("")
            for cls in self.module.classes:
                lines.extend(self._generate_class(cls))
        
        if self.module.functions:
            lines.append("## 函数")
            lines.append("")
            for func in self.module.functions:
                lines.extend(self._generate_function(func))
        
        return '\n'.join(lines)
    
    def _generate_class(self, cls: ClassInfo) -> List[str]:
        lines = []
        bases_str = f"({', '.join(self._link_type(b) for b in cls.bases)})" if cls.bases else ""
        lines.append(f"### {cls.name}{bases_str}")
        lines.append("")
        
        if cls.docstring:
            lines.append(cls.docstring.strip())
            lines.append("")
        
        if cls.methods:
            lines.append("#### 方法")
            lines.append("")
            for method in cls.methods:
                lines.extend(self._generate_function(method, indent=0))
        
        return lines
    
    def _generate_function(self, func: FunctionInfo, indent: int = 0) -> List[str]:
        lines = []
        prefix = "    " * indent
        
        params_str = ', '.join(
            f"{p.name}{': ' + self._link_type(p.type_annotation) if p.type_annotation else ''}"
            for p in func.params
        )
        return_str = f" -> {self._link_type(func.return_type)}" if func.return_type else ""
        lines.append(f"{prefix}#### {func.name}({params_str}){return_str}")
        lines.append("")
        
        if func.parsed_doc.description:
            lines.append(f"{prefix}{func.parsed_doc.description}")
            lines.append("")
        
        if func.parsed_doc.args:
            lines.append(f"{prefix}**参数:**")
            lines.append("")
            for arg in func.parsed_doc.args:
                type_str = f" ({arg['type']})" if arg['type'] else ""
                lines.append(f"{prefix}- `{arg['name']}`{type_str}: {arg['desc']}")
            lines.append("")
        
        if func.parsed_doc.returns:
            lines.append(f"{prefix}**返回:**")
            lines.append("")
            for ret in func.parsed_doc.returns:
                type_str = f" ({ret.get('type', '')})" if ret.get('type') else ""
                lines.append(f"{prefix}- {type_str}: {ret['desc']}")
            lines.append("")
        
        if func.parsed_doc.raises:
            lines.append(f"{prefix}**异常:**")
            lines.append("")
            for exc in func.parsed_doc.raises:
                exc_name = exc.get('exception', exc.get('type', 'Unknown'))
                lines.append(f"{prefix}- `{exc_name}`: {exc['desc']}")
            lines.append("")
        
        if func.parsed_doc.examples:
            lines.append(f"{prefix}**示例:**")
            lines.append("")
            lines.append(f"{prefix}```python")
            for line in func.parsed_doc.examples.split('\n'):
                lines.append(f"{prefix}{line}")
            lines.append(f"{prefix}```")
            lines.append("")
        
        return lines
    
    def _link_type(self, type_name: str) -> str:
        if type_name in self.class_mapping.class_to_modules:
            if self.class_mapping.has_duplicate(type_name):
                modules = self.class_mapping.get_modules(type_name)
                return f"[{type_name}](../search.html?q={type_name})"
            else:
                module_name = self.class_mapping.get_modules(type_name)[0]
                return f"[{type_name}]({module_name}.md#{type_name})"
        return type_name


class HTMLGenerator:
    def __init__(self, modules: List[ModuleInfo], output_dir: str, class_mapping: ClassMapping):
        self.modules = modules
        self.output_dir = output_dir
        self.class_mapping = class_mapping
    
    def generate_all(self):
        for mod in self.modules:
            self._generate_module_html(mod)
        self._generate_index()
        self._generate_search_index()
        self._generate_search_page()
    
    def _generate_module_html(self, mod: ModuleInfo):
        md_gen = MarkdownGenerator(mod, self.class_mapping)
        markdown = md_gen.generate()
        html_content = self._markdown_to_html(markdown)
        
        full_html = self._wrap_html(f"""
            <div class="content">
                {html_content}
            </div>
        """, mod.name)
        
        output_path = Path(self.output_dir) / "html" / f"{mod.name}.html"
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(full_html)
    
    def _generate_index(self):
        index_html = self._wrap_html(f"""
            <div class="content">
                <h1>API 文档</h1>
                <p>共 {len(self.modules)} 个模块</p>
                <ul>
                    {"".join(f'<li><a href="html/{mod.name}.html">{mod.name}</a></li>' 
                             for mod in sorted(self.modules, key=lambda m: m.name))}
                </ul>
            </div>
        """, "索引")
        
        output_path = Path(self.output_dir) / "index.html"
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(index_html)
    
    def _generate_search_index(self):
        search_data = []
        for mod in self.modules:
            for cls in mod.classes:
                search_data.append({
                    'name': cls.name,
                    'type': 'class',
                    'module': mod.name,
                    'path': f"html/{mod.name}.html#{cls.name}"
                })
                for method in cls.methods:
                    search_data.append({
                        'name': f"{cls.name}.{method.name}",
                        'type': 'method',
                        'module': mod.name,
                        'path': f"html/{mod.name}.html#{method.name}"
                    })
            for func in mod.functions:
                search_data.append({
                    'name': func.name,
                    'type': 'function',
                    'module': mod.name,
                    'path': f"html/{mod.name}.html#{func.name}"
                })
        
        output_path = Path(self.output_dir) / "search_index.json"
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(search_data, f, ensure_ascii=False, indent=2)
    
    def _generate_search_page(self):
        search_html = self._wrap_html(f"""
            <div class="content">
                <h1>搜索</h1>
                <input type="text" id="searchInput" placeholder="搜索类、方法、函数..." style="width: 100%; padding: 10px; font-size: 16px; margin-bottom: 20px;">
                <div id="searchResults"></div>
            </div>
            <script>
                let searchData = [];
                fetch('search_index.json')
                    .then(response => response.json())
                    .then(data => {{
                        searchData = data;
                    }});
                
                document.getElementById('searchInput').addEventListener('input', function(e) {{
                    const query = e.target.value.toLowerCase();
                    const results = searchData.filter(item => 
                        item.name.toLowerCase().includes(query) || 
                        item.module.toLowerCase().includes(query)
                    );
                    
                    const resultsDiv = document.getElementById('searchResults');
                    if (query.length === 0) {{
                        resultsDiv.innerHTML = '';
                        return;
                    }}
                    
                    if (results.length === 0) {{
                        resultsDiv.innerHTML = '<p>没有找到匹配的结果</p>';
                    }} else {{
                        const grouped = {{}};
                        results.forEach(item => {{
                            if (!grouped[item.type]) grouped[item.type] = [];
                            grouped[item.type].push(item);
                        }});
                        
                        let html = '';
                        for (const [type, items] of Object.entries(grouped)) {{
                            const typeNames = {{'class': '类', 'method': '方法', 'function': '函数'}};
                            html += `<h3>${{typeNames[type] || type}} (${{items.length}})</h3><ul>`;
                            items.forEach(item => {{
                                html += `<li><a href="${{item.path}}">${{item.name}}</a> (${{item.module}})</li>`;
                            }});
                            html += '</ul>';
                        }}
                        resultsDiv.innerHTML = html;
                    }}
                }});
            </script>
        """, "搜索")
        
        output_path = Path(self.output_dir) / "search.html"
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(search_html)
    
    def _markdown_to_html(self, md: str) -> str:
        lines = md.split('\n')
        html_lines = []
        in_code = False
        code_lines: List[str] = []
        
        for line in lines:
            if line.strip().startswith('```'):
                if in_code:
                    html_lines.append(f'<pre><code>{"".join(code_lines)}</code></pre>')
                    code_lines = []
                    in_code = False
                else:
                    in_code = True
                continue
            
            if in_code:
                code_lines.append(html.escape(line) + '\n')
                continue
            
            if line.startswith('# '):
                html_lines.append(f'<h1 id="{line[2:].lower().replace(" ", "-")}">{line[2:]}</h1>')
            elif line.startswith('## '):
                html_lines.append(f'<h2 id="{line[3:].lower().replace(" ", "-")}">{line[3:]}</h2>')
            elif line.startswith('### '):
                html_lines.append(f'<h3 id="{line[4:].lower().replace(" ", "-")}">{line[4:]}</h3>')
            elif line.startswith('#### '):
                html_lines.append(f'<h4 id="{line[5:].lower().replace(" ", "-")}">{line[5:]}</h4>')
            elif line.startswith('- '):
                html_lines.append(f'<li>{self._process_inline_markdown(line[2:])}</li>')
            elif line.strip() == '':
                html_lines.append('<br>')
            else:
                html_lines.append(f'<p>{self._process_inline_markdown(line)}</p>')
        
        return '\n'.join(html_lines)
    
    def _process_inline_markdown(self, text: str) -> str:
        text = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2">\1</a>', text)
        text = re.sub(r'`([^`]+)`', r'<code>\1</code>', text)
        text = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', text)
        return html.escape(text).replace('&lt;a', '<a').replace('&lt;/a&gt;', '</a>')
    
    def _wrap_html(self, content: str, title: str) -> str:
        nav_items = []
        for mod in sorted(self.modules, key=lambda m: m.name):
            nav_items.append(f'<a href="../html/{mod.name}.html" class="sidebar-link">{mod.name}</a>')
        
        return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title} - API文档</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; display: flex; }}
        .sidebar {{ width: 250px; background: #2d3748; color: white; height: 100vh; overflow-y: auto; position: fixed; }}
        .sidebar-header {{ padding: 20px; border-bottom: 1px solid #4a5568; }}
        .sidebar-link {{ display: block; padding: 10px 20px; color: #e2e8f0; text-decoration: none; }}
        .sidebar-link:hover {{ background: #4a5568; }}
        .content {{ flex: 1; margin-left: 250px; padding: 40px; max-width: 900px; }}
        h1, h2, h3, h4 {{ color: #2d3748; margin: 20px 0 10px; }}
        p {{ margin: 10px 0; line-height: 1.6; color: #4a5568; }}
        code {{ background: #f7fafc; padding: 2px 6px; border-radius: 4px; font-family: monospace; }}
        pre {{ background: #2d3748; color: #e2e8f0; padding: 20px; border-radius: 8px; overflow-x: auto; margin: 20px 0; }}
        pre code {{ background: none; padding: 0; color: inherit; }}
        li {{ margin: 8px 0; color: #4a5568; }}
        a {{ color: #3182ce; text-decoration: none; }}
        a:hover {{ text-decoration: underline; }}
    </style>
</head>
<body>
    <div class="sidebar">
        <div class="sidebar-header">
            <h3>API 文档</h3>
        </div>
        <a href="../index.html" class="sidebar-link">首页</a>
        <a href="../search.html" class="sidebar-link">搜索</a>
        {''.join(nav_items)}
    </div>
    {content}
</body>
</html>"""


class DocGenerator:
    def __init__(self, src_dir: str, out_dir: str):
        self.src_dir = Path(src_dir).resolve()
        self.out_dir = Path(out_dir).resolve()
        self.cache_file = self.out_dir / ".docgen_cache.json"
        self.cache = self._load_cache()
        self.template_files: List[Path] = []
    
    def _load_cache(self) -> Dict[str, Any]:
        if self.cache_file.exists():
            with open(self.cache_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}
    
    def _save_cache(self):
        self.out_dir.mkdir(parents=True, exist_ok=True)
        cache_data = self.cache.copy()
        cache_data['template_mtime'] = self._get_template_max_mtime()
        with open(self.cache_file, 'w', encoding='utf-8') as f:
            json.dump(cache_data, f, indent=2)
    
    def _get_template_max_mtime(self) -> float:
        max_mtime = 0.0
        for template_file in self.template_files:
            if template_file.exists():
                mtime = os.path.getmtime(template_file)
                if mtime > max_mtime:
                    max_mtime = mtime
        return max_mtime
    
    def _get_python_files(self) -> List[Path]:
        py_files = []
        for root, _, files in os.walk(self.src_dir):
            for file in files:
                if file.endswith('.py') and not file.startswith('_'):
                    py_files.append(Path(root) / file)
        return py_files
    
    def _needs_update(self, filepath: Path) -> bool:
        source_mtime = os.path.getmtime(filepath)
        rel_path = str(filepath.relative_to(self.src_dir))
        
        cached_template_mtime = self.cache.get('template_mtime', 0)
        current_template_mtime = self._get_template_max_mtime()
        
        if current_template_mtime > cached_template_mtime:
            return True
        
        return rel_path not in self.cache or self.cache.get(rel_path, 0) < source_mtime
    
    def generate(self):
        py_files = self._get_python_files()
        all_modules: List[ModuleInfo] = []
        updated_modules: List[ModuleInfo] = []
        class_mapping = ClassMapping()
        
        for py_file in py_files:
            parser = SourceParser(str(py_file))
            mod_info = parser.parse()
            all_modules.append(mod_info)
            
            for cls in mod_info.classes:
                class_mapping.add_class(cls.name, mod_info.name)
            
            if self._needs_update(py_file):
                print(f"解析: {py_file}")
                updated_modules.append(mod_info)
                
                rel_path = str(py_file.relative_to(self.src_dir))
                self.cache[rel_path] = mod_info.mod_time
            else:
                print(f"跳过 (无变化): {py_file}")
        
        if not updated_modules:
            print("没有需要更新的模块")
            return
        
        self._generate_markdown(updated_modules, class_mapping)
        self._generate_json(all_modules)
        
        html_gen = HTMLGenerator(all_modules, str(self.out_dir), class_mapping)
        html_gen.generate_all()
        
        self._save_cache()
        print(f"文档生成完成，输出目录: {self.out_dir}")
    
    def _generate_markdown(self, modules: List[ModuleInfo], class_mapping: ClassMapping):
        md_dir = self.out_dir / "markdown"
        md_dir.mkdir(parents=True, exist_ok=True)
        
        for mod in modules:
            md_gen = MarkdownGenerator(mod, class_mapping)
            content = md_gen.generate()
            output_path = md_dir / f"{mod.name}.md"
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"生成 Markdown: {output_path}")
    
    def _generate_json(self, modules: List[ModuleInfo]):
        json_dir = self.out_dir / "json"
        json_dir.mkdir(parents=True, exist_ok=True)
        
        api_data = []
        for mod in modules:
            data = {
                'name': mod.name,
                'filepath': mod.filepath,
                'docstring': mod.docstring,
                'constants': [{'name': c.name, 'value': c.value, 'lineno': c.lineno} for c in mod.constants],
                'classes': [],
                'functions': []
            }
            
            for cls in mod.classes:
                cls_data = {
                    'name': cls.name,
                    'lineno': cls.lineno,
                    'bases': cls.bases,
                    'docstring': cls.docstring,
                    'methods': []
                }
                for method in cls.methods:
                    cls_data['methods'].append(self._func_to_dict(method))
                data['classes'].append(cls_data)
            
            for func in mod.functions:
                data['functions'].append(self._func_to_dict(func))
            
            api_data.append(data)
            
            output_path = json_dir / f"{mod.name}.json"
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        
        all_json_path = self.out_dir / "api.json"
        with open(all_json_path, 'w', encoding='utf-8') as f:
            json.dump(api_data, f, ensure_ascii=False, indent=2)
        print(f"生成 JSON: {all_json_path}")
    
    def _func_to_dict(self, func: FunctionInfo) -> Dict[str, Any]:
        return {
            'name': func.name,
            'lineno': func.lineno,
            'params': [{'name': p.name, 'type': p.type_annotation, 'default': p.default_value} for p in func.params],
            'return_type': func.return_type,
            'docstring': func.docstring,
            'parsed_doc': {
                'description': func.parsed_doc.description,
                'args': func.parsed_doc.args,
                'returns': func.parsed_doc.returns,
                'raises': func.parsed_doc.raises,
                'examples': func.parsed_doc.examples
            }
        }


def main():
    parser = argparse.ArgumentParser(description='Python项目文档自动生成工具')
    parser.add_argument('--src', required=True, help='源代码目录')
    parser.add_argument('--out', required=True, help='输出目录')
    args = parser.parse_args()
    
    generator = DocGenerator(args.src, args.out)
    generator.generate()


if __name__ == '__main__':
    main()
