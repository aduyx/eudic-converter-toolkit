#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EUDIC文件格式分析工具
深入分析EUDIC文件的内部结构，提取词典数据

作者：RequirementCraft
版本：1.0
"""

import os
import struct
import json
import re
from pathlib import Path
from typing import Dict, List, Tuple, Optional

class EudicAnalyzer:
    """EUDIC文件分析器"""
    
    def __init__(self, file_path: str):
        self.file_path = file_path
        self.file_size = os.path.getsize(file_path)
        self.entries = []
        self.metadata = {}
        
    def analyze_structure(self) -> Dict:
        """分析文件结构"""
        print(f"分析文件: {self.file_path}")
        print(f"文件大小: {self.file_size:,} 字节")
        
        with open(self.file_path, 'rb') as f:
            # 读取文件头
            header = f.read(1024)
            print(f"\n文件头 (前1024字节):")
            self._print_hex_dump(header[:256])
            
            # 查找文本模式
            f.seek(0)
            content = f.read()
            
            # 分析文件结构
            structure_info = {
                'file_size': self.file_size,
                'header_analysis': self._analyze_header(header),
                'text_patterns': self._find_text_patterns(content),
                'encoding_analysis': self._analyze_encoding(content),
                'structure_markers': self._find_structure_markers(content)
            }
            
            return structure_info
    
    def _print_hex_dump(self, data: bytes, width: int = 16):
        """打印十六进制转储"""
        for i in range(0, len(data), width):
            hex_part = ' '.join(f'{b:02x}' for b in data[i:i+width])
            ascii_part = ''.join(chr(b) if 32 <= b <= 126 else '.' for b in data[i:i+width])
            print(f"{i:08x}: {hex_part:<48} |{ascii_part}|")
    
    def _analyze_header(self, header: bytes) -> Dict:
        """分析文件头"""
        analysis = {}
        
        # 查找可能的魔数
        if len(header) >= 4:
            magic = struct.unpack('<I', header[:4])[0]
            analysis['magic_number'] = f"0x{magic:08x}"
        
        # 查找版本信息
        version_patterns = [b'version', b'Version', b'VERSION']
        for pattern in version_patterns:
            pos = header.find(pattern)
            if pos != -1:
                analysis['version_marker'] = f"Found at offset {pos}"
        
        # 查找字符串
        try:
            text_start = header.find(b'\xe4\xbd\x9b')  # "佛"字的UTF-8编码
            if text_start != -1:
                analysis['chinese_text_start'] = text_start
        except:
            pass
            
        return analysis
    
    def _find_text_patterns(self, content: bytes) -> Dict:
        """查找文本模式"""
        patterns = {}
        
        # 查找中文文本
        chinese_pattern = re.compile(b'[\xe4-\xe9][\x80-\xbf][\x80-\xbf]')
        chinese_matches = chinese_pattern.findall(content[:10000])  # 只检查前10KB
        patterns['chinese_chars_sample'] = len(chinese_matches)
        
        # 查找可能的词条分隔符
        separators = [b'\x00\x00', b'\x01\x00', b'\xff\xff', b'\x0a\x00', b'\x0d\x0a']
        for sep in separators:
            count = content.count(sep)
            if count > 10:  # 如果出现次数较多，可能是分隔符
                patterns[f'separator_{sep.hex()}'] = count
        
        # 查找XML标记
        xml_markers = [b'<?xml', b'<EuDic>', b'</EuDic>']
        for marker in xml_markers:
            pos = content.find(marker)
            if pos != -1:
                patterns[f'xml_marker_{marker.decode("utf-8", errors="ignore")}'] = pos
        
        return patterns
    
    def _analyze_encoding(self, content: bytes) -> Dict:
        """分析编码"""
        encoding_info = {}
        
        # 尝试不同的编码
        encodings = ['utf-8', 'utf-16', 'utf-16le', 'utf-16be', 'gbk', 'gb2312']
        
        for encoding in encodings:
            try:
                # 尝试解码前1000字节
                decoded = content[:1000].decode(encoding, errors='ignore')
                chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', decoded))
                if chinese_chars > 0:
                    encoding_info[encoding] = {
                        'chinese_chars': chinese_chars,
                        'sample': decoded[:100]
                    }
            except:
                continue
        
        return encoding_info
    
    def _find_structure_markers(self, content: bytes) -> Dict:
        """查找结构标记"""
        markers = {}
        
        # 查找可能的索引结构
        # 查找重复的4字节模式（可能是偏移量）
        offset_pattern = re.compile(b'(.{4})\1{2,}')  # 查找重复的4字节模式
        matches = offset_pattern.findall(content[:5000])
        if matches:
            markers['repeated_4byte_patterns'] = len(matches)
        
        # 查找可能的字符串表
        null_terminated = content.split(b'\x00')
        text_strings = []
        for s in null_terminated[:100]:  # 只检查前100个
            try:
                decoded = s.decode('utf-8', errors='ignore')
                if len(decoded) > 2 and len(decoded) < 100:
                    chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', decoded))
                    if chinese_chars > 0:
                        text_strings.append(decoded)
            except:
                continue
        
        markers['potential_entries'] = len(text_strings)
        markers['sample_entries'] = text_strings[:10]
        
        return markers
    
    def extract_entries_advanced(self) -> List[Dict]:
        """高级词条提取"""
        print("\n开始高级词条提取...")
        
        with open(self.file_path, 'rb') as f:
            content = f.read()
        
        entries = []
        
        # 方法1: 基于NULL分隔符的提取
        entries.extend(self._extract_by_null_separator(content))
        
        # 方法2: 基于UTF-8模式的提取
        entries.extend(self._extract_by_utf8_pattern(content))
        
        # 去重
        unique_entries = []
        seen_words = set()
        for entry in entries:
            if entry['word'] not in seen_words and len(entry['word']) > 1:
                unique_entries.append(entry)
                seen_words.add(entry['word'])
        
        print(f"提取到 {len(unique_entries)} 个唯一词条")
        return unique_entries
    
    def _extract_by_null_separator(self, content: bytes) -> List[Dict]:
        """基于NULL分隔符提取词条"""
        entries = []
        parts = content.split(b'\x00')
        
        current_word = None
        for part in parts:
            if len(part) < 2:
                continue
                
            try:
                text = part.decode('utf-8', errors='ignore').strip()
                if not text:
                    continue
                
                # 判断是否为中文词条
                chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', text))
                
                if 2 <= len(text) <= 50 and chinese_chars > 0:
                    # 可能是词条
                    if current_word:
                        entries.append({'word': current_word, 'definition': ''})
                    current_word = text
                elif len(text) > 50 and current_word and chinese_chars > 10:
                    # 可能是释义
                    entries.append({'word': current_word, 'definition': text})
                    current_word = None
            except:
                continue
        
        if current_word:
            entries.append({'word': current_word, 'definition': ''})
        
        return entries
    
    def _extract_by_utf8_pattern(self, content: bytes) -> List[Dict]:
        """基于UTF-8模式提取词条"""
        entries = []
        
        # 查找所有可能的UTF-8中文字符序列
        chinese_pattern = re.compile(b'[\xe4-\xe9][\x80-\xbf][\x80-\xbf]+')
        matches = chinese_pattern.finditer(content)
        
        for match in matches:
            try:
                text = match.group().decode('utf-8', errors='ignore')
                if 2 <= len(text) <= 100:
                    entries.append({'word': text, 'definition': ''})
            except:
                continue
        
        return entries
    
    def save_analysis_report(self, output_file: str):
        """保存分析报告"""
        structure_info = self.analyze_structure()
        entries = self.extract_entries_advanced()
        
        report = {
            'file_info': {
                'path': self.file_path,
                'size': self.file_size
            },
            'structure_analysis': structure_info,
            'extracted_entries': {
                'count': len(entries),
                'sample': entries[:20]  # 保存前20个词条作为样本
            }
        }
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        
        print(f"\n分析报告已保存到: {output_file}")
        return report

def main():
    """主函数"""
    import sys
    
    if len(sys.argv) < 2:
        print("用法: python eudic_analyzer.py <eudic文件路径>")
        return
    
    file_path = sys.argv[1]
    if not os.path.exists(file_path):
        print(f"文件不存在: {file_path}")
        return
    
    analyzer = EudicAnalyzer(file_path)
    
    # 生成分析报告
    report_file = f"{Path(file_path).stem}_analysis_report.json"
    analyzer.save_analysis_report(report_file)
    
    print("\n分析完成！")

if __name__ == "__main__":
    main()