# 欧路词典转换工具包 - API文档

## 📋 概述

本文档描述了欧路词典转换工具包中各个模块的API接口，方便开发者集成和扩展功能。

## 🔧 核心模块

### 1. EuDicConverter - 格式转换器

#### 类定义
```python
class EuDicConverter:
    """EuDic格式转换器"""
    
    def __init__(self, config=None):
        """
        初始化转换器
        
        Args:
            config (dict, optional): 配置参数
        """
```

#### 主要方法

##### convert_file()
```python
def convert_file(self, input_file, output_path, format='eudic', **kwargs):
    """
    转换单个文件
    
    Args:
        input_file (str): 输入文件路径
        output_path (str): 输出路径
        format (str): 目标格式 ('eudic', 'txt', 'json', 'csv')
        **kwargs: 其他参数
            - encoding (str): 文件编码，默认'utf-8'
            - keep_original (bool): 是否保留原文件，默认True
            - backup (bool): 是否创建备份，默认False
    
    Returns:
        dict: 转换结果
            - success (bool): 是否成功
            - output_file (str): 输出文件路径
            - message (str): 结果消息
            - stats (dict): 统计信息
    
    Raises:
        FileNotFoundError: 输入文件不存在
        ValueError: 不支持的格式
        IOError: 文件读写错误
    """
```

##### convert_batch()
```python
def convert_batch(self, input_dir, output_dir, format='eudic', **kwargs):
    """
    批量转换文件
    
    Args:
        input_dir (str): 输入目录
        output_dir (str): 输出目录
        format (str): 目标格式
        **kwargs: 其他参数
            - file_pattern (str): 文件匹配模式，默认'*.txt'
            - recursive (bool): 是否递归处理子目录，默认False
            - max_workers (int): 最大并发数，默认4
    
    Returns:
        dict: 批量转换结果
            - total_files (int): 总文件数
            - success_count (int): 成功转换数
            - failed_count (int): 失败转换数
            - failed_files (list): 失败文件列表
            - duration (float): 处理时间(秒)
    """
```

##### validate_format()
```python
def validate_format(self, file_path):
    """
    验证文件格式
    
    Args:
        file_path (str): 文件路径
    
    Returns:
        dict: 验证结果
            - is_valid (bool): 是否有效
            - format (str): 检测到的格式
            - encoding (str): 文件编码
            - errors (list): 错误列表
    """
```

### 2. EuDicAnalyzer - 词典分析器

#### 类定义
```python
class EuDicAnalyzer:
    """EuDic词典分析器"""
    
    def __init__(self):
        """初始化分析器"""
```

#### 主要方法

##### analyze_file()
```python
def analyze_file(self, file_path, detailed=False):
    """
    分析词典文件
    
    Args:
        file_path (str): 文件路径
        detailed (bool): 是否进行详细分析，默认False
    
    Returns:
        dict: 分析结果
            - file_info (dict): 文件基本信息
                - size (int): 文件大小(字节)
                - encoding (str): 文件编码
                - format (str): 文件格式
            - content_info (dict): 内容信息
                - entry_count (int): 词条数量
                - avg_definition_length (float): 平均释义长度
                - languages (list): 检测到的语言
            - structure_info (dict): 结构信息
                - has_phonetic (bool): 是否包含音标
                - has_examples (bool): 是否包含例句
                - field_count (int): 字段数量
            - quality_info (dict): 质量信息
                - duplicate_entries (int): 重复词条数
                - empty_definitions (int): 空释义数
                - encoding_errors (int): 编码错误数
    """
```

##### get_statistics()
```python
def get_statistics(self, file_path):
    """
    获取统计信息
    
    Args:
        file_path (str): 文件路径
    
    Returns:
        dict: 统计信息
            - word_count (int): 单词总数
            - unique_words (int): 唯一单词数
            - avg_word_length (float): 平均单词长度
            - char_distribution (dict): 字符分布
            - length_distribution (dict): 长度分布
    """
```

### 3. EuDicReader - 词典阅读器

#### 类定义
```python
class EuDicReader:
    """EuDic词典阅读器"""
    
    def __init__(self, file_path):
        """
        初始化阅读器
        
        Args:
            file_path (str): 词典文件路径
        """
```

#### 主要方法

##### read_entries()
```python
def read_entries(self, start=0, limit=None):
    """
    读取词条
    
    Args:
        start (int): 起始位置，默认0
        limit (int, optional): 读取数量限制
    
    Returns:
        list: 词条列表
            每个词条包含:
            - word (str): 单词
            - phonetic (str): 音标
            - definition (str): 释义
            - examples (list): 例句
    """
```

##### search()
```python
def search(self, keyword, mode='contains'):
    """
    搜索词条
    
    Args:
        keyword (str): 搜索关键词
        mode (str): 搜索模式
            - 'exact': 精确匹配
            - 'starts': 开头匹配
            - 'contains': 包含匹配
            - 'regex': 正则表达式
    
    Returns:
        list: 匹配的词条列表
    """
```

##### export()
```python
def export(self, output_path, format='txt', **kwargs):
    """
    导出词典内容
    
    Args:
        output_path (str): 输出文件路径
        format (str): 导出格式 ('txt', 'json', 'csv', 'html')
        **kwargs: 其他参数
            - encoding (str): 输出编码
            - template (str): 模板文件路径
    
    Returns:
        bool: 是否成功导出
    """
```

### 4. JSTextConverter - JS/TXT转换器

#### 类定义
```python
class JSTextConverter:
    """JS/TXT格式转换器"""
    
    def __init__(self, config=None):
        """
        初始化转换器
        
        Args:
            config (dict, optional): 配置参数
        """
```

#### 主要方法

##### convert_to_js()
```python
def convert_to_js(self, input_path, output_path, **kwargs):
    """
    转换为JavaScript格式
    
    Args:
        input_path (str): 输入路径
        output_path (str): 输出路径
        **kwargs: 其他参数
            - var_name (str): JavaScript变量名
            - format_type (str): 格式类型 ('array', 'object')
            - minify (bool): 是否压缩
    
    Returns:
        dict: 转换结果
    """
```

##### convert_to_txt()
```python
def convert_to_txt(self, input_path, output_path, **kwargs):
    """
    转换为文本格式
    
    Args:
        input_path (str): 输入路径
        output_path (str): 输出路径
        **kwargs: 其他参数
            - separator (str): 字段分隔符
            - line_ending (str): 行结束符
            - include_header (bool): 是否包含标题行
    
    Returns:
        dict: 转换结果
    """
```

## 🔌 工具函数

### 文件处理工具

#### detect_encoding()
```python
def detect_encoding(file_path):
    """
    检测文件编码
    
    Args:
        file_path (str): 文件路径
    
    Returns:
        str: 检测到的编码格式
    """
```

#### validate_file()
```python
def validate_file(file_path, expected_format=None):
    """
    验证文件
    
    Args:
        file_path (str): 文件路径
        expected_format (str, optional): 期望的格式
    
    Returns:
        dict: 验证结果
            - is_valid (bool): 是否有效
            - format (str): 文件格式
            - errors (list): 错误列表
    """
```

#### backup_file()
```python
def backup_file(file_path, backup_dir=None):
    """
    备份文件
    
    Args:
        file_path (str): 要备份的文件路径
        backup_dir (str, optional): 备份目录
    
    Returns:
        str: 备份文件路径
    """
```

### 格式处理工具

#### parse_eudic_entry()
```python
def parse_eudic_entry(entry_line):
    """
    解析EuDic词条
    
    Args:
        entry_line (str): 词条行
    
    Returns:
        dict: 解析结果
            - word (str): 单词
            - phonetic (str): 音标
            - definition (str): 释义
            - examples (list): 例句
    """
```

#### format_eudic_entry()
```python
def format_eudic_entry(word, phonetic, definition, examples=None):
    """
    格式化EuDic词条
    
    Args:
        word (str): 单词
        phonetic (str): 音标
        definition (str): 释义
        examples (list, optional): 例句
    
    Returns:
        str: 格式化的词条
    """
```

## 📊 数据结构

### 词条结构
```python
{
    "word": "hello",           # 单词
    "phonetic": "/həˈloʊ/",   # 音标
    "definition": "问候语",    # 释义
    "examples": [              # 例句
        "Hello, world!",
        "Say hello to everyone."
    ],
    "metadata": {              # 元数据
        "frequency": 1000,     # 词频
        "difficulty": "basic", # 难度
        "tags": ["greeting"]   # 标签
    }
}
```

### 转换结果结构
```python
{
    "success": True,                    # 是否成功
    "input_file": "input.txt",         # 输入文件
    "output_file": "output.eudic",     # 输出文件
    "format": "eudic",                 # 目标格式
    "stats": {                         # 统计信息
        "total_entries": 1000,         # 总词条数
        "processed_entries": 995,      # 处理成功数
        "failed_entries": 5,           # 处理失败数
        "processing_time": 12.5        # 处理时间(秒)
    },
    "errors": [                        # 错误列表
        {
            "line": 100,
            "error": "Invalid format",
            "details": "Missing definition"
        }
    ]
}
```

### 分析结果结构
```python
{
    "file_info": {
        "path": "/path/to/file.eudic",
        "size": 1048576,               # 文件大小(字节)
        "encoding": "utf-8",           # 文件编码
        "format": "eudic",             # 文件格式
        "created": "2024-01-01T00:00:00Z"
    },
    "content_info": {
        "entry_count": 10000,          # 词条数量
        "unique_words": 9500,          # 唯一单词数
        "avg_definition_length": 45.2, # 平均释义长度
        "languages": ["en", "zh"],     # 检测到的语言
        "has_phonetic": True,          # 是否包含音标
        "has_examples": False          # 是否包含例句
    },
    "quality_info": {
        "duplicate_entries": 50,       # 重复词条数
        "empty_definitions": 10,       # 空释义数
        "encoding_errors": 2,          # 编码错误数
        "format_errors": 5             # 格式错误数
    }
}
```

## 🔧 配置参数

### 全局配置
```python
{
    "encoding": "utf-8",              # 默认编码
    "temp_dir": "temp",               # 临时目录
    "backup_enabled": True,           # 是否启用备份
    "max_workers": 4,                 # 最大并发数
    "timeout": 300,                   # 超时时间(秒)
    "memory_limit": 512,              # 内存限制(MB)
    "log_level": "INFO"               # 日志级别
}
```

### 转换配置
```python
{
    "default_format": "eudic",        # 默认输出格式
    "keep_original": True,            # 保留原文件
    "auto_backup": True,              # 自动备份
    "batch_size": 1000,               # 批处理大小
    "validate_input": True,           # 验证输入
    "compress_output": False,         # 压缩输出
    "add_timestamp": True             # 添加时间戳
}
```

## 🚨 异常处理

### 自定义异常
```python
class EuDicError(Exception):
    """EuDic工具基础异常"""
    pass

class FormatError(EuDicError):
    """格式错误异常"""
    pass

class ConversionError(EuDicError):
    """转换错误异常"""
    pass

class ValidationError(EuDicError):
    """验证错误异常"""
    pass
```

### 错误代码
```python
ERROR_CODES = {
    1001: "文件不存在",
    1002: "文件格式不支持",
    1003: "编码错误",
    1004: "内存不足",
    1005: "转换失败",
    1006: "验证失败",
    1007: "权限不足",
    1008: "磁盘空间不足"
}
```

## 📝 使用示例

### 基本转换
```python
from eudic_converter import EuDicConverter

# 创建转换器
converter = EuDicConverter()

# 转换单个文件
result = converter.convert_file(
    input_file="input.txt",
    output_path="output.eudic",
    format="eudic",
    encoding="utf-8"
)

if result['success']:
    print(f"转换成功: {result['output_file']}")
else:
    print(f"转换失败: {result['message']}")
```

### 批量转换
```python
# 批量转换
batch_result = converter.convert_batch(
    input_dir="input_files",
    output_dir="output_files",
    format="eudic",
    file_pattern="*.txt",
    max_workers=4
)

print(f"总计: {batch_result['total_files']}")
print(f"成功: {batch_result['success_count']}")
print(f"失败: {batch_result['failed_count']}")
```

### 文件分析
```python
from eudic_analyzer import EuDicAnalyzer

# 创建分析器
analyzer = EuDicAnalyzer()

# 分析文件
analysis = analyzer.analyze_file("dictionary.eudic", detailed=True)

print(f"词条数量: {analysis['content_info']['entry_count']}")
print(f"文件大小: {analysis['file_info']['size']} 字节")
print(f"质量评分: {analysis['quality_info']}")
```

### 词典搜索
```python
from eudic_reader import EuDicReader

# 创建阅读器
reader = EuDicReader("dictionary.eudic")

# 搜索词条
results = reader.search("hello", mode="starts")

for entry in results:
    print(f"{entry['word']}: {entry['definition']}")

# 导出搜索结果
reader.export("search_results.txt", format="txt")
```

---

**注意**: 本API文档基于v1.0版本，具体实现可能因版本而异。使用前请参考最新的代码实现。