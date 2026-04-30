#!/usr/bin/env python3
"""
测试用例自动生成工具 - GitHub Copilot辅助开发示例
展示了AI辅助编程在测试自动化中的应用
"""

import ast
import inspect
from pathlib import Path
import argparse

class TestGenerator:
    """基于已有代码自动生成测试用例"""
    
    def __init__(self, source_file):
        """初始化测试生成器
        
        Args:
            source_file: 源代码文件路径
        """
        self.source_file = source_file
        self.tree = None
        self.source_code = None
    
    def parse_source(self):
        """解析源代码，提取函数和类
        
        Returns:
            dict: 包含函数和类信息的字典
        """
        try:
            with open(self.source_file, 'r', encoding='utf-8') as f:
                self.source_code = f.read()
            
            self.tree = ast.parse(self.source_code)
            functions = self._extract_functions()
            classes = self._extract_classes()
            
            return {
                'functions': functions,
                'classes': classes,
                'imports': self._extract_imports()
            }
        except FileNotFoundError:
            print(f"错误：文件未找到 - {self.source_file}")
            return None
        except SyntaxError as e:
            print(f"错误：代码语法错误 - {e}")
            return None
    
    def _extract_functions(self):
        """提取所有函数定义
        
        Returns:
            list: 函数信息列表
        """
        functions = []
        
        for node in ast.walk(self.tree):
            if isinstance(node, ast.FunctionDef):
                # 跳过私有函数和特殊方法
                if node.name.startswith('_') and node.name not in ['__init__', '__str__', '__repr__']:
                    continue
                
                func_info = {
                    'name': node.name,
                    'args': [arg.arg for arg in node.args.args],
                    'defaults': len(node.args.defaults),
                    'lineno': node.lineno,
                    'is_method': self._is_method(node),
                    'decorators': [ast.dump(d) for d in node.decorator_list]
                }
                functions.append(func_info)
        
        return functions
    
    def _extract_classes(self):
        """提取所有类定义
        
        Returns:
            list: 类信息列表
        """
        classes = []
        
        for node in ast.walk(self.tree):
            if isinstance(node, ast.ClassDef):
                class_info = {
                    'name': node.name,
                    'methods': [],
                    'bases': [ast.dump(b) for b in node.bases]
                }
                
                # 提取类的方法
                for item in node.body:
                    if isinstance(item, ast.FunctionDef):
                        class_info['methods'].append(item.name)
                
                classes.append(class_info)
        
        return classes
    
    def _extract_imports(self):
        """提取导入语句
        
        Returns:
            list: 导入信息列表
        """
        imports = []
        
        for node in ast.walk(self.tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.append(alias.name)
            elif isinstance(node, ast.ImportFrom):
                for alias in node.names:
                    imports.append(f"{node.module}.{alias.name}")
        
        return imports
    
    def _is_method(self, node):
        """判断函数是否是类方法
        
        Args:
            node: AST节点
            
        Returns:
            bool: 是否是类方法
        """
        for parent in ast.walk(self.tree):
            if isinstance(parent, ast.ClassDef):
                if node in parent.body:
                    return True
        return False
    
    def generate_test_cases(self, functions):
        """为每个函数生成测试用例 - AI辅助优化
        
        Args:
            functions: 函数信息列表
            
        Returns:
            str: 生成的测试代码
        """
        test_code = []
        
        for func in functions:
            # AI建议：生成正常场景和边界场景的测试
            test_case = self._generate_test_for_function(func)
            test_code.append(test_case)
        
        return "\n\n".join(test_code)
    
    def _generate_test_for_function(self, func):
        """为单个函数生成测试用例
        
        Args:
            func: 函数信息
            
        Returns:
            str: 测试代码
        """
        func_name = func['name']
        args = func['args']
        
        # 生成测试代码
        test_code = f"""
    def test_{func_name}_success(self):
        \"\"\"测试 {func_name} 成功场景\"\"\"
        # TODO: 准备测试数据
        {'args_str = ' + str(args) if args else '# 无参数'}
        
        # TODO: 调用被测试函数
        # result = {func_name}({', '.join(args)})
        
        # TODO: 断言结果
        # assert result is not None
        # assert isinstance(result, expected_type)
        pass
    
    def test_{func_name}_edge_cases(self):
        \"\"\"测试 {func_name} 边界场景\"\"\"
        # AI生成：边界测试用例
        # TODO: 测试空输入
        # TODO: 测试None输入
        # TODO: 测试极大值/极小值
        # TODO: 测试非法输入
        pass
    
    def test_{func_name}_error_handling(self):
        \"\"\"测试 {func_name} 错误处理\"\"\"
        # AI生成：错误处理测试用例
        # TODO: 测试异常输入
        # TODO: 测试异常情况
        # TODO: 验证异常类型
        pass
"""
        
        return test_code
    
    def save_test_file(self, test_cases, output_file):
        """保存生成的测试用例到文件
        
        Args:
            test_cases: 测试代码
            output_file: 输出文件路径
        """
        try:
            module_name = Path(self.source_file).stem
            
            with open(output_file, 'w', encoding='utf-8') as f:
                # 写入文件头
                f.write(f"\"\"\"{module_name} 模块的测试用例\"\"\"\n\n")
                
                # 写入导入语句
                f.write("import pytest\n")
                f.write(f"from {module_name} import *\n")
                f.write("import unittest\n")
                f.write("from unittest.mock import Mock, patch\n\n")
                
                # 写入测试类开始
                f.write(f"class Test{module_name.capitalize()}:\n")
                
                # 写入测试用例
                f.write(test_cases)
            
            print(f"✅ 测试用例已生成：{output_file}")
            print(f"   请手动完善测试用例中的TODO部分")
            
        except Exception as e:
            print(f"❌ 保存测试文件失败：{e}")

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='测试用例自动生成工具')
    parser.add_argument('--source-file', required=True, help='源代码文件路径')
    parser.add_argument('--output-file', help='输出测试文件路径（可选，默认为 test_源文件名.py）')
    
    args = parser.parse_args()
    
    # 检查文件是否存在
    if not Path(args.source_file).exists():
        print(f"错误：文件不存在 - {args.source_file}")
        return
    
    # 生成输出文件名
    if not args.output_file:
        source_path = Path(args.source_file)
        args.output_file = f"test_{source_path.stem}.py"
    
    # 创建生成器
    generator = TestGenerator(args.source_file)
    
    # 解析源代码
    result = generator.parse_source()
    
    if not result:
        print("解析源代码失败，请检查代码格式")
        return
    
    print(f"📋 解析结果：")
    print(f"   函数数量：{len(result['functions'])}")
    print(f"   类数量：{len(result['classes'])}")
    print(f"   导入数量：{len(result['imports'])}")
    print()
    
    # 生成测试用例
    test_cases = generator.generate_test_cases(result['functions'])
    
    # 保存测试文件
    generator.save_test_file(test_cases, args.output_file)
    
    print(f"\n💡 使用提示：")
    print(f"   1. 检查生成的测试文件：{args.output_file}")
    print(f"   2. 完善测试用例中的TODO部分")
    print(f"   3. 运行测试：pytest {args.output_file} -v")

if __name__ == "__main__":
    main()
