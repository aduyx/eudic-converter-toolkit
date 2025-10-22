#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EuDic词典文件转换为JS和TXT格式工具
支持佛光大辞典和佛学大辞典的格式转换

作者：RequirementCraft
版本：2.0 - 改进版解析算法
"""

import os
import sys
import struct
import json
import xml.etree.ElementTree as ET
from pathlib import Path
import re
from typing import Dict, List, Tuple, Optional

class EuDicParser:
    """EuDic词典文件解析器 - 改进版"""
    
    def __init__(self, file_path: str):
        self.file_path = file_path
        self.entries = []
        self.metadata = {}
        
    def parse(self) -> bool:
        """解析EuDic文件"""
        try:
            with open(self.file_path, 'rb') as f:
                content = f.read()
                
                print(f"文件大小: {len(content)} 字节")
                
                # 提取元数据
                self._extract_metadata(content)
                
                # 提取词条 - 使用多种方法
                self._extract_entries_advanced(content)
                
                return True
        except Exception as e:
            print(f"解析文件时出错: {e}")
            return False
    
    def _extract_metadata(self, content: bytes):
        """提取元数据"""
        # 基于文件名推断
        filename = os.path.basename(self.file_path).lower()
        if 'foguang' in filename or '佛光' in filename:
            self.metadata['title'] = '佛光大辞典'
            self.metadata['author'] = '星云大师'
        elif 'foxue' in filename or '佛学' in filename:
            self.metadata['title'] = '佛学大辞典'
            self.metadata['author'] = '丁福保'
        else:
            self.metadata['title'] = '佛学词典'
            self.metadata['author'] = '未知'
        
        # 查找XML元数据
        try:
            text = content.decode('utf-8', errors='ignore')
            if '<?xml' in text:
                xml_start = text.find('<?xml')
                xml_end = text.find('</EuDic>', xml_start)
                if xml_end != -1:
                    xml_content = text[xml_start:xml_end + 8]
                    self._parse_xml_metadata(xml_content)
        except:
            pass
    
    def _parse_xml_metadata(self, xml_content: str):
        """解析XML元数据"""
        try:
            root = ET.fromstring(xml_content)
            category = root.find('.//DicCategory')
            if category is not None:
                self.metadata['category'] = category.text
        except:
            pass
    
    def _extract_entries_advanced(self, content: bytes):
        """高级词条提取方法"""
        print("开始高级解析...")
        
        # 方法1: 查找词条分隔模式
        self._extract_by_pattern_analysis(content)
        
        if len(self.entries) < 100:  # 如果提取的词条太少
            print("尝试备用解析方法...")
            self.entries = []
            self._extract_by_binary_analysis(content)
        
        if len(self.entries) < 50:  # 如果还是太少
            print("尝试文本模式解析...")
            self.entries = []
            self._extract_by_text_analysis(content)
        
        print(f"最终提取到 {len(self.entries)} 个词条")
    
    def _extract_by_pattern_analysis(self, content: bytes):
        """基于模式分析的提取方法"""
        # EuDic文件通常有特定的结构
        # 尝试查找重复的字节模式
        
        # 查找可能的词条开始标记
        patterns = [
            b'\x00\x00\x00',  # 三个空字节
            b'\x01\x00\x00',  # 特定标记
            b'\x00\x01\x00',  # 另一种标记
        ]
        
        for pattern in patterns:
            positions = []
            start = 0
            while True:
                pos = content.find(pattern, start)
                if pos == -1:
                    break
                positions.append(pos)
                start = pos + 1
            
            if len(positions) > 100:  # 如果找到足够多的位置
                print(f"使用模式 {pattern} 找到 {len(positions)} 个可能的词条位置")
                self._extract_from_positions(content, positions)
                if len(self.entries) > 100:
                    break
    
    def _extract_from_positions(self, content: bytes, positions: List[int]):
        """从指定位置提取词条"""
        for i in range(len(positions) - 1):
            start_pos = positions[i]
            end_pos = positions[i + 1]
            
            # 提取这个区间的内容
            segment = content[start_pos:end_pos]
            
            # 尝试解码为文本
            try:
                text = segment.decode('utf-8', errors='ignore').strip()
                
                # 查找词条和释义
                entry = self._parse_segment(text)
                if entry:
                    self.entries.append(entry)
                    
            except:
                continue
    
    def _parse_segment(self, text: str) -> Optional[Dict]:
        """解析文本段落为词条"""
        if not text or len(text) < 2:
            return None
        
        # 清理文本
        text = re.sub(r'[\x00-\x1f]', ' ', text).strip()
        
        # 尝试不同的分割方法
        separators = ['@', '：', ':', '　', '\t', '  ']
        
        for sep in separators:
            if sep in text:
                parts = text.split(sep, 1)
                if len(parts) == 2:
                    word = parts[0].strip()
                    definition = parts[1].strip()
                    
                    if self._is_valid_word(word) and self._is_valid_definition(definition):
                        return {
                            'word': word,
                            'definition': definition
                        }
        
        # 如果没有明显的分隔符，尝试其他方法
        lines = text.split('\n')
        if len(lines) >= 2:
            word = lines[0].strip()
            definition = '\n'.join(lines[1:]).strip()
            
            if self._is_valid_word(word) and self._is_valid_definition(definition):
                return {
                    'word': word,
                    'definition': definition
                }
        
        return None
    
    def _extract_by_binary_analysis(self, content: bytes):
        """基于二进制分析的提取方法"""
        # 查找UTF-8编码的中文字符模式
        chinese_pattern = re.compile(rb'[\xe4-\xe9][\x80-\xbf][\x80-\xbf]')
        
        matches = []
        for match in chinese_pattern.finditer(content):
            matches.append(match.start())
        
        print(f"找到 {len(matches)} 个中文字符位置")
        
        # 从中文字符位置开始提取可能的词条
        for i in range(0, min(len(matches), 1000), 10):  # 每10个位置取一个
            start_pos = matches[i]
            
            # 向前查找词条开始
            word_start = self._find_word_start(content, start_pos)
            if word_start == -1:
                continue
            
            # 向后查找词条结束
            word_end = self._find_word_end(content, start_pos)
            if word_end == -1:
                continue
            
            # 提取词条
            try:
                word_text = content[word_start:word_end].decode('utf-8', errors='ignore')
                entry = self._parse_segment(word_text)
                if entry:
                    self.entries.append(entry)
            except:
                continue
    
    def _find_word_start(self, content: bytes, pos: int) -> int:
        """查找词条开始位置"""
        # 向前查找到空字节或特定标记
        for i in range(pos, max(0, pos - 200), -1):
            if content[i:i+1] in [b'\x00', b'\x01', b'\x02']:
                return i + 1
        return pos
    
    def _find_word_end(self, content: bytes, pos: int) -> int:
        """查找词条结束位置"""
        # 向后查找到空字节或特定标记
        for i in range(pos, min(len(content), pos + 1000)):
            if content[i:i+2] == b'\x00\x00':
                return i
        return min(len(content), pos + 500)
    
    def _extract_by_text_analysis(self, content: bytes):
        """基于文本分析的提取方法"""
        try:
            # 尝试不同的编码
            encodings = ['utf-8', 'gbk', 'gb2312', 'big5']
            
            for encoding in encodings:
                try:
                    text = content.decode(encoding, errors='ignore')
                    
                    # 查找中文词条模式
                    # 假设词条格式为：中文词汇 + 分隔符 + 释义
                    pattern = r'([\u4e00-\u9fff]{1,20})[\s@：:　]+([\u4e00-\u9fff\s\w\.,，。；;！!？?（）()【】\[\]""'']{10,})'
                    
                    matches = re.findall(pattern, text)
                    
                    for word, definition in matches:
                        word = word.strip()
                        definition = definition.strip()
                        
                        if self._is_valid_word(word) and self._is_valid_definition(definition):
                            self.entries.append({
                                'word': word,
                                'definition': definition
                            })
                    
                    if len(self.entries) > 50:
                        print(f"使用 {encoding} 编码成功提取词条")
                        break
                        
                except UnicodeDecodeError:
                    continue
                    
        except Exception as e:
            print(f"文本分析出错: {e}")
    
    def _is_valid_word(self, word: str) -> bool:
        """判断是否是有效的词条"""
        if not word or len(word) < 1 or len(word) > 50:
            return False
        
        # 检查是否包含中文字符
        chinese_chars = sum(1 for char in word if '\u4e00' <= char <= '\u9fff')
        if chinese_chars == 0:
            return False
        
        # 过滤掉明显不是词条的内容
        exclude_patterns = [
            'xml', 'version', 'encoding', 'UTF-8', 'EuDic', 'DicCategory',
            'CDATA', 'Eudic', 'http', 'www', '.com', '.org'
        ]
        
        word_lower = word.lower()
        for pattern in exclude_patterns:
            if pattern in word_lower:
                return False
        
        return True
    
    def _is_valid_definition(self, definition: str) -> bool:
        """判断是否是有效的释义"""
        if not definition or len(definition) < 5:
            return False
        
        # 检查是否包含中文字符
        chinese_chars = sum(1 for char in definition if '\u4e00' <= char <= '\u9fff')
        if chinese_chars < 3:  # 至少包含3个中文字符
            return False
        
        return True

class JSGenerator:
    """JavaScript格式生成器"""
    
    def __init__(self, title: str, author: str, entries: List[Dict]):
        self.title = title
        self.author = author
        self.entries = entries
    
    def generate(self, output_path: str) -> bool:
        """生成JavaScript文件"""
        try:
            js_content = self._create_js_content()
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(js_content)
            
            print(f"JavaScript文件已生成: {output_path}")
            return True
        except Exception as e:
            print(f"生成JavaScript文件时出错: {e}")
            return False
    
    def _create_js_content(self) -> str:
        """创建JavaScript内容"""
        # 转换词条为JSON格式
        entries_json = []
        for entry in self.entries:
            entries_json.append({
                'word': entry['word'],
                'definition': entry['definition']
            })
        
        js_template = f'''/**
 * {self.title}
 * 作者：{self.author}
 * 生成时间：{self._get_current_time()}
 * 词条数量：{len(self.entries)}
 */

// 词典数据
const dictionaryData = {{
    title: "{self.title}",
    author: "{self.author}",
    totalEntries: {len(self.entries)},
    entries: {json.dumps(entries_json, ensure_ascii=False, indent=2)}
}};

// 搜索函数
function searchDictionary(keyword) {{
    const results = [];
    const lowerKeyword = keyword.toLowerCase();
    
    for (const entry of dictionaryData.entries) {{
        if (entry.word.toLowerCase().includes(lowerKeyword) || 
            entry.definition.toLowerCase().includes(lowerKeyword)) {{
            results.push(entry);
        }}
    }}
    
    return results;
}}

// 精确查找函数
function findExact(word) {{
    return dictionaryData.entries.find(entry => entry.word === word);
}}

// 模糊搜索函数
function fuzzySearch(keyword) {{
    const results = [];
    const lowerKeyword = keyword.toLowerCase();
    
    for (const entry of dictionaryData.entries) {{
        let score = 0;
        
        // 词条名称匹配
        if (entry.word.toLowerCase() === lowerKeyword) {{
            score += 100;
        }} else if (entry.word.toLowerCase().includes(lowerKeyword)) {{
            score += 50;
        }}
        
        // 释义匹配
        if (entry.definition.toLowerCase().includes(lowerKeyword)) {{
            score += 10;
        }}
        
        if (score > 0) {{
            results.push({{ ...entry, score }});
        }}
    }}
    
    // 按分数排序
    return results.sort((a, b) => b.score - a.score);
}}

// 获取所有词条
function getAllEntries() {{
    return dictionaryData.entries;
}}

// 获取词典信息
function getDictionaryInfo() {{
    return {{
        title: dictionaryData.title,
        author: dictionaryData.author,
        totalEntries: dictionaryData.totalEntries
    }};
}}

// 导出模块（Node.js环境）
if (typeof module !== 'undefined' && module.exports) {{
    module.exports = {{
        dictionaryData,
        searchDictionary,
        findExact,
        fuzzySearch,
        getAllEntries,
        getDictionaryInfo
    }};
}}

// 浏览器环境全局变量
if (typeof window !== 'undefined') {{
    window.BuddhistDictionary = {{
        data: dictionaryData,
        search: searchDictionary,
        findExact: findExact,
        fuzzySearch: fuzzySearch,
        getAllEntries: getAllEntries,
        getInfo: getDictionaryInfo
    }};
}}
'''
        return js_template
    
    def _get_current_time(self) -> str:
        """获取当前时间"""
        from datetime import datetime
        return datetime.now().strftime('%Y-%m-%d %H:%M:%S')

class TXTGenerator:
    """TXT格式生成器"""
    
    def __init__(self, title: str, author: str, entries: List[Dict]):
        self.title = title
        self.author = author
        self.entries = entries
    
    def generate(self, output_path: str) -> bool:
        """生成TXT文件"""
        try:
            txt_content = self._create_txt_content()
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(txt_content)
            
            print(f"TXT文件已生成: {output_path}")
            return True
        except Exception as e:
            print(f"生成TXT文件时出错: {e}")
            return False
    
    def _create_txt_content(self) -> str:
        """创建TXT内容"""
        lines = []
        
        # 添加头部信息
        lines.append(f"# {self.title}")
        lines.append(f"# 作者：{self.author}")
        lines.append(f"# 生成时间：{self._get_current_time()}")
        lines.append(f"# 词条数量：{len(self.entries)}")
        lines.append("")
        lines.append("=" * 80)
        lines.append("")
        
        # 添加词条
        for i, entry in enumerate(self.entries, 1):
            lines.append(f"【{i:04d}】 {entry['word']}")
            lines.append("-" * 40)
            lines.append(entry['definition'])
            lines.append("")
        
        return "\n".join(lines)
    
    def _get_current_time(self) -> str:
        """获取当前时间"""
        from datetime import datetime
        return datetime.now().strftime('%Y-%m-%d %H:%M:%S')

def convert_eudic_file(input_file: str, output_dir: str = None):
    """转换单个EuDic文件"""
    if not os.path.exists(input_file):
        print(f"错误：文件不存在 {input_file}")
        return False
    
    if output_dir is None:
        output_dir = os.path.dirname(input_file)
    
    print(f"开始解析EuDic文件: {input_file}")
    
    # 解析EuDic文件
    parser = EuDicParser(input_file)
    if not parser.parse():
        print("解析失败")
        return False
    
    print(f"解析完成，共找到 {len(parser.entries)} 个词条")
    
    if len(parser.entries) == 0:
        print("警告：未找到任何词条")
        return False
    
    # 生成输出文件名
    base_name = os.path.splitext(os.path.basename(input_file))[0]
    js_path = os.path.join(output_dir, f"{base_name}.js")
    txt_path = os.path.join(output_dir, f"{base_name}.txt")
    
    # 生成JavaScript文件
    print("正在生成JavaScript文件...")
    js_gen = JSGenerator(
        parser.metadata.get('title', '佛学词典'),
        parser.metadata.get('author', '未知'),
        parser.entries
    )
    js_gen.generate(js_path)
    
    # 生成TXT文件
    print("正在生成TXT文件...")
    txt_gen = TXTGenerator(
        parser.metadata.get('title', '佛学词典'),
        parser.metadata.get('author', '未知'),
        parser.entries
    )
    txt_gen.generate(txt_path)
    
    print("转换完成！")
    print(f"JavaScript文件: {js_path}")
    print(f"TXT文件: {txt_path}")
    
    return True

def main():
    """主函数"""
    if len(sys.argv) < 2:
        print("用法: python eudic_to_js_txt_converter.py <eudic文件路径> [输出目录]")
        print("示例: python eudic_to_js_txt_converter.py foguangdacidian.eudic")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else None
    
    convert_eudic_file(input_file, output_dir)

if __name__ == "__main__":
    main()