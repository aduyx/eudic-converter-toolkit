#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
佛学大辞典EuDic格式转换工具
支持转换为EPUB和PDF格式

作者：RequirementCraft
版本：1.0
"""

import os
import sys
import struct
import json
import xml.etree.ElementTree as ET
from pathlib import Path
import zipfile
import tempfile
from typing import Dict, List, Tuple, Optional

class EuDicParser:
    """EuDic词典文件解析器"""
    
    def __init__(self, file_path: str):
        self.file_path = file_path
        self.entries = []
        self.metadata = {}
        
    def parse(self) -> bool:
        """解析EuDic文件"""
        try:
            with open(self.file_path, 'rb') as f:
                # 读取文件头
                header = f.read(100)
                
                # 查找词典描述信息
                f.seek(0)
                content = f.read()
                
                # 寻找可读文本部分
                text_start = content.find(b'\xe4\xbd\x9b\xe5\xad\xa6\xe5\xa4\xa7\xe8\xbe\x9e\xe5\x85\xb8')  # "佛学大辞典"的UTF-8编码
                if text_start != -1:
                    # 提取描述信息
                    desc_end = content.find(b'\x00\x00', text_start)
                    if desc_end != -1:
                        description = content[text_start:desc_end].decode('utf-8', errors='ignore')
                        self.metadata['title'] = '佛学大辞典'
                        self.metadata['author'] = '丁福保'
                        self.metadata['description'] = description
                
                # 查找XML配置信息
                xml_start = content.find(b'<?xml')
                if xml_start != -1:
                    xml_end = content.find(b'</EuDic>', xml_start) + 8
                    if xml_end > xml_start:
                        xml_content = content[xml_start:xml_end].decode('utf-8', errors='ignore')
                        self._parse_xml_metadata(xml_content)
                
                # 解析词条数据（简化版本）
                self._extract_entries(content)
                
            return True
            
        except Exception as e:
            print(f"解析EuDic文件时出错: {e}")
            return False
    
    def _parse_xml_metadata(self, xml_content: str):
        """解析XML元数据"""
        try:
            root = ET.fromstring(xml_content)
            category = root.find('.//DicCategory')
            if category is not None:
                self.metadata['category'] = category.text
        except ET.ParseError:
            pass
    
    def _extract_entries(self, content: bytes):
        """提取词条（简化实现）"""
        # 这是一个简化的实现，实际的EuDic格式可能更复杂
        # 需要根据具体的文件结构进行调整
        
        # 查找可能的词条分隔符
        text_parts = content.split(b'\x00')
        
        current_entry = None
        for part in text_parts:
            try:
                text = part.decode('utf-8', errors='ignore').strip()
                if len(text) > 2 and len(text) < 100:  # 可能是词条
                    if current_entry:
                        self.entries.append(current_entry)
                    current_entry = {'word': text, 'definition': ''}
                elif len(text) > 100 and current_entry:  # 可能是释义
                    current_entry['definition'] = text
            except:
                continue
        
        if current_entry:
            self.entries.append(current_entry)
        
        print(f"提取到 {len(self.entries)} 个词条")

class EPUBGenerator:
    """EPUB格式生成器"""
    
    def __init__(self, title: str, author: str, entries: List[Dict]):
        self.title = title
        self.author = author
        self.entries = entries
        
    def generate(self, output_path: str) -> bool:
        """生成EPUB文件"""
        try:
            with tempfile.TemporaryDirectory() as temp_dir:
                # 创建EPUB目录结构
                self._create_epub_structure(temp_dir)
                
                # 创建ZIP文件
                with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as epub_zip:
                    # 添加mimetype文件
                    epub_zip.writestr('mimetype', 'application/epub+zip', compress_type=zipfile.ZIP_STORED)
                    
                    # 添加其他文件
                    for root, dirs, files in os.walk(temp_dir):
                        for file in files:
                            file_path = os.path.join(root, file)
                            arc_path = os.path.relpath(file_path, temp_dir)
                            epub_zip.write(file_path, arc_path)
            
            print(f"EPUB文件已生成: {output_path}")
            return True
            
        except Exception as e:
            print(f"生成EPUB文件时出错: {e}")
            return False
    
    def _create_epub_structure(self, temp_dir: str):
        """创建EPUB目录结构和文件"""
        # META-INF目录
        meta_inf_dir = os.path.join(temp_dir, 'META-INF')
        os.makedirs(meta_inf_dir, exist_ok=True)
        
        # container.xml
        container_xml = '''<?xml version="1.0" encoding="UTF-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
    <rootfiles>
        <rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/>
    </rootfiles>
</container>'''
        
        with open(os.path.join(meta_inf_dir, 'container.xml'), 'w', encoding='utf-8') as f:
            f.write(container_xml)
        
        # OEBPS目录
        oebps_dir = os.path.join(temp_dir, 'OEBPS')
        os.makedirs(oebps_dir, exist_ok=True)
        
        # content.opf
        self._create_content_opf(oebps_dir)
        
        # toc.ncx
        self._create_toc_ncx(oebps_dir)
        
        # 内容页面
        self._create_content_pages(oebps_dir)
        
        # CSS样式
        self._create_stylesheet(oebps_dir)
    
    def _create_content_opf(self, oebps_dir: str):
        """创建content.opf文件"""
        content_opf = f'''<?xml version="1.0" encoding="UTF-8"?>
<package xmlns="http://www.idpf.org/2007/opf" unique-identifier="BookId" version="2.0">
    <metadata xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:opf="http://www.idpf.org/2007/opf">
        <dc:title>{self.title}</dc:title>
        <dc:creator>{self.author}</dc:creator>
        <dc:language>zh-CN</dc:language>
        <dc:identifier id="BookId">urn:uuid:buddhist-dictionary-{hash(self.title)}</dc:identifier>
        <meta name="cover" content="cover-image"/>
    </metadata>
    <manifest>
        <item id="ncx" href="toc.ncx" media-type="application/x-dtbncx+xml"/>
        <item id="stylesheet" href="stylesheet.css" media-type="text/css"/>
        <item id="title-page" href="title.xhtml" media-type="application/xhtml+xml"/>
        <item id="content" href="content.xhtml" media-type="application/xhtml+xml"/>
    </manifest>
    <spine toc="ncx">
        <itemref idref="title-page"/>
        <itemref idref="content"/>
    </spine>
</package>'''
        
        with open(os.path.join(oebps_dir, 'content.opf'), 'w', encoding='utf-8') as f:
            f.write(content_opf)
    
    def _create_toc_ncx(self, oebps_dir: str):
        """创建toc.ncx文件"""
        toc_ncx = f'''<?xml version="1.0" encoding="UTF-8"?>
<ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1">
    <head>
        <meta name="dtb:uid" content="urn:uuid:buddhist-dictionary-{hash(self.title)}"/>
        <meta name="dtb:depth" content="1"/>
        <meta name="dtb:totalPageCount" content="0"/>
        <meta name="dtb:maxPageNumber" content="0"/>
    </head>
    <docTitle>
        <text>{self.title}</text>
    </docTitle>
    <navMap>
        <navPoint id="title" playOrder="1">
            <navLabel>
                <text>标题页</text>
            </navLabel>
            <content src="title.xhtml"/>
        </navPoint>
        <navPoint id="content" playOrder="2">
            <navLabel>
                <text>词典内容</text>
            </navLabel>
            <content src="content.xhtml"/>
        </navPoint>
    </navMap>
</ncx>'''
        
        with open(os.path.join(oebps_dir, 'toc.ncx'), 'w', encoding='utf-8') as f:
            f.write(toc_ncx)
    
    def _create_content_pages(self, oebps_dir: str):
        """创建内容页面"""
        # 标题页
        title_page = f'''<?xml version="1.0" encoding="UTF-8"?>
<html xmlns="http://www.w3.org/1999/xhtml">
<head>
    <title>{self.title}</title>
    <link rel="stylesheet" type="text/css" href="stylesheet.css"/>
</head>
<body>
    <div class="title-page">
        <h1>{self.title}</h1>
        <h2>作者：{self.author}</h2>
        <p class="description">此书共收辞目三万余条，内容相当广泛，包括佛教各种专门名词、术语、典故、典籍、专著、名僧、史迹等等。</p>
    </div>
</body>
</html>'''
        
        with open(os.path.join(oebps_dir, 'title.xhtml'), 'w', encoding='utf-8') as f:
            f.write(title_page)
        
        # 内容页
        content_html = '''<?xml version="1.0" encoding="UTF-8"?>
<html xmlns="http://www.w3.org/1999/xhtml">
<head>
    <title>词典内容</title>
    <link rel="stylesheet" type="text/css" href="stylesheet.css"/>
</head>
<body>
    <div class="dictionary-content">
        <h1>词典内容</h1>
'''
        
        for entry in self.entries[:1000]:  # 限制条目数量以避免文件过大
            word = entry.get('word', '').strip()
            definition = entry.get('definition', '').strip()
            if word and definition:
                content_html += f'''
        <div class="entry">
            <h3 class="word">{word}</h3>
            <p class="definition">{definition}</p>
        </div>
'''
        
        content_html += '''
    </div>
</body>
</html>'''
        
        with open(os.path.join(oebps_dir, 'content.xhtml'), 'w', encoding='utf-8') as f:
            f.write(content_html)
    
    def _create_stylesheet(self, oebps_dir: str):
        """创建CSS样式表"""
        css = '''
body {
    font-family: "SimSun", "宋体", serif;
    line-height: 1.6;
    margin: 0;
    padding: 20px;
    background-color: #fafafa;
}

.title-page {
    text-align: center;
    padding: 50px 20px;
}

.title-page h1 {
    font-size: 2.5em;
    color: #8B4513;
    margin-bottom: 20px;
}

.title-page h2 {
    font-size: 1.5em;
    color: #666;
    margin-bottom: 30px;
}

.description {
    font-size: 1.1em;
    line-height: 1.8;
    max-width: 600px;
    margin: 0 auto;
    color: #333;
}

.dictionary-content h1 {
    color: #8B4513;
    border-bottom: 2px solid #8B4513;
    padding-bottom: 10px;
}

.entry {
    margin-bottom: 25px;
    padding: 15px;
    background-color: white;
    border-left: 4px solid #8B4513;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.word {
    color: #8B4513;
    font-size: 1.3em;
    font-weight: bold;
    margin: 0 0 10px 0;
}

.definition {
    color: #333;
    margin: 0;
    text-indent: 2em;
}
'''
        
        with open(os.path.join(oebps_dir, 'stylesheet.css'), 'w', encoding='utf-8') as f:
            f.write(css)

class PDFGenerator:
    """PDF格式生成器"""
    
    def __init__(self, title: str, author: str, entries: List[Dict]):
        self.title = title
        self.author = author
        self.entries = entries
    
    def generate(self, output_path: str) -> bool:
        """生成PDF文件（需要安装reportlab库）"""
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.units import inch
            from reportlab.pdfbase import pdfmetrics
            from reportlab.pdfbase.ttfonts import TTFont
            from reportlab.pdfbase.cidfonts import UnicodeCIDFont
            import os
            
            # 尝试注册中文字体
            font_name = 'Helvetica'  # 默认字体
            
            # 尝试多种中文字体路径
            font_paths = [
                'C:/Windows/Fonts/simsun.ttc',
                'C:/Windows/Fonts/msyh.ttc',
                'C:/Windows/Fonts/simhei.ttf',
                '/System/Library/Fonts/PingFang.ttc',  # macOS
                '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'  # Linux
            ]
            
            for font_path in font_paths:
                try:
                    if os.path.exists(font_path):
                        if font_path.endswith('.ttc'):
                            # TTC文件需要指定字体索引
                            pdfmetrics.registerFont(TTFont('ChineseFont', font_path, subfontIndex=0))
                        else:
                            pdfmetrics.registerFont(TTFont('ChineseFont', font_path))
                        font_name = 'ChineseFont'
                        print(f"成功注册中文字体: {font_path}")
                        break
                except Exception as e:
                    print(f"字体注册失败 {font_path}: {e}")
                    continue
            
            # 如果所有字体都失败，尝试使用系统内置的Unicode字体
            if font_name == 'Helvetica':
                try:
                    pdfmetrics.registerFont(UnicodeCIDFont('STSong-Light'))
                    font_name = 'STSong-Light'
                    print("使用内置Unicode字体: STSong-Light")
                except:
                    print("警告: 无法找到合适的中文字体，将使用默认字体")
            
            # 创建PDF文档
            doc = SimpleDocTemplate(output_path, pagesize=A4)
            story = []
            
            # 获取样式
            styles = getSampleStyleSheet()
            
            # 自定义样式
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontName=font_name,
                fontSize=24,
                spaceAfter=30,
                alignment=1  # 居中
            )
            
            word_style = ParagraphStyle(
                'WordStyle',
                parent=styles['Heading2'],
                fontName=font_name,
                fontSize=14,
                spaceAfter=10,
                textColor='#8B4513'
            )
            
            definition_style = ParagraphStyle(
                'DefinitionStyle',
                parent=styles['Normal'],
                fontName=font_name,
                fontSize=10,
                spaceAfter=15,
                leftIndent=20
            )
            
            # 创建适合中文的样式
            normal_style = ParagraphStyle(
                'ChineseNormal',
                parent=styles['Normal'],
                fontName=font_name,
                fontSize=12,
                spaceAfter=12
            )
            
            # 添加标题页
            story.append(Paragraph(self.title, title_style))
            story.append(Paragraph(f"作者：{self.author}", normal_style))
            story.append(Spacer(1, 0.5*inch))
            story.append(Paragraph("此书共收辞目三万余条，内容相当广泛，包括佛教各种专门名词、术语、典故、典籍、专著、名僧、史迹等等。", normal_style))
            story.append(PageBreak())
            
            # 添加词条内容
            valid_entries = 0
            for i, entry in enumerate(self.entries):
                if valid_entries >= 200:  # 限制条目数量，避免文件过大
                    break
                    
                word = entry.get('word', '').strip()
                definition = entry.get('definition', '').strip()
                
                # 过滤掉太短或太长的词条
                if len(word) < 2 or len(word) > 50 or len(definition) < 5:
                    continue
                
                if word and definition:
                    # 清理HTML标签和特殊字符
                    import re
                    word = re.sub(r'<[^>]+>', '', word)
                    definition = re.sub(r'<[^>]+>', '', definition)
                    
                    # 限制释义长度，避免过长的文本
                    if len(definition) > 500:
                        definition = definition[:500] + "..."
                    
                    # 确保文本是有效的Unicode
                    try:
                        word = word.encode('utf-8').decode('utf-8')
                        definition = definition.encode('utf-8').decode('utf-8')
                    except:
                        continue
                    
                    # 转义XML特殊字符
                    word = word.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                    definition = definition.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                    
                    try:
                        story.append(Paragraph(word, word_style))
                        story.append(Paragraph(definition, definition_style))
                        valid_entries += 1
                        
                        if valid_entries % 20 == 0:  # 每20个词条换页
                            story.append(PageBreak())
                    except Exception as e:
                        print(f"处理词条时出错: {word[:20]}... - {e}")
                        continue
            
            # 构建PDF
            doc.build(story)
            print(f"PDF文件已生成: {output_path}")
            return True
            
        except ImportError:
            print("错误：需要安装reportlab库才能生成PDF文件")
            print("请运行: pip install reportlab")
            return False
        except Exception as e:
            print(f"生成PDF文件时出错: {e}")
            return False

def main():
    """主函数"""
    if len(sys.argv) < 2:
        print("用法: python eudic_converter.py <eudic文件路径> [输出目录]")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else os.path.dirname(input_file)
    
    if not os.path.exists(input_file):
        print(f"错误：文件不存在 {input_file}")
        sys.exit(1)
    
    print(f"开始解析EuDic文件: {input_file}")
    
    # 解析EuDic文件
    parser = EuDicParser(input_file)
    if not parser.parse():
        print("解析失败")
        sys.exit(1)
    
    print(f"解析完成，共找到 {len(parser.entries)} 个词条")
    
    # 生成输出文件名
    base_name = os.path.splitext(os.path.basename(input_file))[0]
    epub_path = os.path.join(output_dir, f"{base_name}.epub")
    pdf_path = os.path.join(output_dir, f"{base_name}.pdf")
    
    # 生成EPUB
    print("正在生成EPUB文件...")
    epub_gen = EPUBGenerator(
        parser.metadata.get('title', '佛学大辞典'),
        parser.metadata.get('author', '丁福保'),
        parser.entries
    )
    epub_gen.generate(epub_path)
    
    # 生成PDF
    print("正在生成PDF文件...")
    pdf_gen = PDFGenerator(
        parser.metadata.get('title', '佛学大辞典'),
        parser.metadata.get('author', '丁福保'),
        parser.entries
    )
    pdf_gen.generate(pdf_path)
    
    print("转换完成！")
    print(f"EPUB文件: {epub_path}")
    print(f"PDF文件: {pdf_path}")

if __name__ == "__main__":
    main()