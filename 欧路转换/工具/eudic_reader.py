#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EUDIC文件读取器
正确解析文本格式的EUDIC词典文件

作者：RequirementCraft
版本：1.0
"""

import os
import json
import re
from pathlib import Path
from typing import Dict, List, Tuple, Optional

class EudicReader:
    """EUDIC文件读取器"""
    
    def __init__(self, file_path: str):
        self.file_path = file_path
        self.entries = []
        self.metadata = {}
        
    def parse(self) -> bool:
        """解析EUDIC文件"""
        try:
            print(f"开始解析EUDIC文件: {self.file_path}")
            
            with open(self.file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 解析文件头部的元数据
            self._parse_metadata(content)
            
            # 解析词条
            self._parse_entries(content)
            
            print(f"解析完成，共提取 {len(self.entries)} 个词条")
            return True
            
        except Exception as e:
            print(f"解析EUDIC文件时出错: {e}")
            return False
    
    def _parse_metadata(self, content: str):
        """解析元数据"""
        lines = content.split('\n')
        
        for line in lines[:10]:  # 只检查前10行
            line = line.strip()
            if line.startswith('#'):
                if '条目总数' in line:
                    match = re.search(r'(\d+)', line)
                    if match:
                        self.metadata['total_entries'] = int(match.group(1))
                elif '创建时间' in line:
                    match = re.search(r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})', line)
                    if match:
                        self.metadata['created_time'] = match.group(1)
                elif '丁福保佛学大辞典' in line:
                    self.metadata['title'] = '丁福保佛学大辞典'
                    self.metadata['author'] = '丁福保'
                elif '欧路词典格式' in line:
                    self.metadata['format'] = '欧路词典格式'
    
    def _parse_entries(self, content: str):
        """解析词条"""
        # 移除文件头部的注释
        content_lines = content.split('\n')
        content_start = 0
        for i, line in enumerate(content_lines):
            if not line.strip().startswith('#') and line.strip():
                content_start = i
                break
        
        # 重新组合内容
        main_content = '\n'.join(content_lines[content_start:])
        
        # 使用%%分割词条
        entries_raw = main_content.split('%%')
        
        for entry_text in entries_raw:
            entry_text = entry_text.strip()
            if not entry_text:
                continue
            
            entry = self._parse_single_entry(entry_text)
            if entry:
                self.entries.append(entry)
    
    def _parse_single_entry(self, entry_text: str) -> Optional[Dict]:
        """解析单个词条"""
        lines = entry_text.strip().split('\n')
        if len(lines) < 2:
            return None
        
        # 第一行通常是词条的标识符（可能包含特殊字符）
        # 第二行是实际的词条名称
        # 第三行开始是释义
        
        word_line = ""
        definition_lines = []
        
        # 查找实际的词条名称（通常是第二行或第一个不包含特殊符号的行）
        for i, line in enumerate(lines):
            line = line.strip()
            if not line:
                continue
            
            # 跳过包含特殊HTML实体的行
            if '&' in line and ';' in line:
                continue
            
            # 如果还没有找到词条名称
            if not word_line:
                # 检查是否为纯中文词条（可能包含括号等）
                if re.search(r'[\u4e00-\u9fff]', line):
                    word_line = line
                    continue
            
            # 其余行作为释义
            if word_line and line:
                definition_lines.append(line)
        
        if not word_line:
            return None
        
        # 清理词条名称（移除可能的重复）
        word = word_line.strip()
        
        # 合并释义
        definition = '\n'.join(definition_lines).strip()
        
        return {
            'word': word,
            'definition': definition,
            'raw_text': entry_text
        }
    
    def get_entries(self) -> List[Dict]:
        """获取所有词条"""
        return self.entries
    
    def get_metadata(self) -> Dict:
        """获取元数据"""
        return self.metadata
    
    def search(self, keyword: str) -> List[Dict]:
        """搜索词条"""
        results = []
        keyword_lower = keyword.lower()
        
        for entry in self.entries:
            if (keyword_lower in entry['word'].lower() or 
                keyword_lower in entry['definition'].lower()):
                results.append(entry)
        
        return results
    
    def export_to_json(self, output_file: str):
        """导出为JSON格式"""
        data = {
            'metadata': self.metadata,
            'entries': self.entries
        }
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        print(f"已导出到JSON文件: {output_file}")
    
    def export_to_txt(self, output_file: str):
        """导出为纯文本格式"""
        with open(output_file, 'w', encoding='utf-8') as f:
            # 写入元数据
            f.write("=" * 50 + "\n")
            f.write(f"词典名称: {self.metadata.get('title', '未知')}\n")
            f.write(f"作者: {self.metadata.get('author', '未知')}\n")
            f.write(f"词条总数: {len(self.entries)}\n")
            f.write(f"创建时间: {self.metadata.get('created_time', '未知')}\n")
            f.write("=" * 50 + "\n\n")
            
            # 写入词条
            for i, entry in enumerate(self.entries, 1):
                f.write(f"{i}. {entry['word']}\n")
                f.write("-" * 30 + "\n")
                f.write(f"{entry['definition']}\n")
                f.write("\n" + "=" * 50 + "\n\n")
        
        print(f"已导出到文本文件: {output_file}")
    
    def get_statistics(self) -> Dict:
        """获取统计信息"""
        if not self.entries:
            return {}
        
        total_entries = len(self.entries)
        total_chars = sum(len(entry['definition']) for entry in self.entries)
        avg_definition_length = total_chars / total_entries if total_entries > 0 else 0
        
        # 词条长度分布
        word_lengths = [len(entry['word']) for entry in self.entries]
        
        return {
            'total_entries': total_entries,
            'total_characters': total_chars,
            'average_definition_length': round(avg_definition_length, 2),
            'shortest_word': min(word_lengths) if word_lengths else 0,
            'longest_word': max(word_lengths) if word_lengths else 0,
            'average_word_length': round(sum(word_lengths) / len(word_lengths), 2) if word_lengths else 0
        }

def main():
    """主函数"""
    import sys
    
    if len(sys.argv) < 2:
        print("用法: python eudic_reader.py <eudic文件路径> [操作]")
        print("操作选项:")
        print("  parse    - 解析并显示统计信息（默认）")
        print("  export   - 导出为JSON和TXT格式")
        print("  search   - 搜索词条")
        return
    
    file_path = sys.argv[1]
    operation = sys.argv[2] if len(sys.argv) > 2 else 'parse'
    
    if not os.path.exists(file_path):
        print(f"文件不存在: {file_path}")
        return
    
    reader = EudicReader(file_path)
    
    if not reader.parse():
        print("解析失败")
        return
    
    if operation == 'parse':
        # 显示统计信息
        metadata = reader.get_metadata()
        stats = reader.get_statistics()
        
        print("\n=== 词典信息 ===")
        for key, value in metadata.items():
            print(f"{key}: {value}")
        
        print("\n=== 统计信息 ===")
        for key, value in stats.items():
            print(f"{key}: {value}")
        
        # 显示前5个词条作为示例
        entries = reader.get_entries()
        print(f"\n=== 前5个词条示例 ===")
        for i, entry in enumerate(entries[:5], 1):
            print(f"{i}. {entry['word']}")
            definition = entry['definition'][:100] + "..." if len(entry['definition']) > 100 else entry['definition']
            print(f"   {definition}")
            print()
    
    elif operation == 'export':
        # 导出文件
        base_name = Path(file_path).stem
        reader.export_to_json(f"{base_name}_parsed.json")
        reader.export_to_txt(f"{base_name}_parsed.txt")
    
    elif operation == 'search':
        keyword = input("请输入搜索关键词: ")
        results = reader.search(keyword)
        
        print(f"\n找到 {len(results)} 个相关词条:")
        for i, entry in enumerate(results[:10], 1):  # 只显示前10个结果
            print(f"{i}. {entry['word']}")
            definition = entry['definition'][:100] + "..." if len(entry['definition']) > 100 else entry['definition']
            print(f"   {definition}")
            print()

if __name__ == "__main__":
    main()