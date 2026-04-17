import subprocess
import sys
from pathlib import Path
from typing import Optional

from langchain_core.tools import tool


@tool
def read_file(file_path: str) -> str:
    """读取文件内容。
    
    Args:
        file_path: 要读取的文件路径
        
    Returns:
        文件内容
    """
    try:
        path = Path(file_path)
        if not path.exists():
            return f"错误: 文件不存在 - {file_path}"
        if not path.is_file():
            return f"错误: 路径不是文件 - {file_path}"

        content = path.read_text(encoding="utf-8")
        return content
    except Exception as e:
        return f"读取文件时出错: {e}"


@tool
def write_file(file_path: str, content: str) -> str:
    """写入内容到文件。
    
    Args:
        file_path: 要写入的文件路径
        content: 要写入的内容
        
    Returns:
        操作结果
    """
    try:
        path = Path(file_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return f"成功写入文件: {file_path}"
    except Exception as e:
        return f"写入文件时出错: {e}"


@tool
def list_directory(path: str = ".") -> str:
    """列出目录内容。
    
    Args:
        path: 要列出的目录路径，默认为当前目录
        
    Returns:
        目录内容列表
    """
    try:
        dir_path = Path(path)
        if not dir_path.exists():
            return f"错误: 目录不存在 - {path}"
        if not dir_path.is_dir():
            return f"错误: 路径不是目录 - {path}"

        items = []
        for item in dir_path.iterdir():
            prefix = "[DIR]" if item.is_dir() else "[FILE]"
            items.append(f"{prefix} {item.name}")

        return "\n".join(items) if items else "目录为空"
    except Exception as e:
        return f"列出目录时出错: {e}"


@tool
def execute_python(code: str) -> str:
    """执行 Python 代码并返回输出。
    
    Args:
        code: 要执行的 Python 代码
        
    Returns:
        代码执行输出或错误信息
    """
    try:
        result = subprocess.run(
            [sys.executable, "-c", code],
            capture_output=True,
            text=True,
            timeout=30
        )

        output = []
        if result.stdout:
            output.append("输出:")
            output.append(result.stdout)
        if result.stderr:
            output.append("错误:")
            output.append(result.stderr)
        if result.returncode != 0:
            output.append(f"返回码: {result.returncode}")

        return "\n".join(output) if output else "执行成功，无输出"
    except subprocess.TimeoutExpired:
        return "错误: 代码执行超时 (30秒)"
    except Exception as e:
        return f"执行代码时出错: {e}"


@tool
def search_files(pattern: str, path: str = ".") -> str:
    """搜索匹配模式的文件。
    
    Args:
        pattern: 文件匹配模式 (支持通配符)
        path: 搜索起始路径，默认为当前目录
        
    Returns:
        匹配的文件列表
    """
    try:
        search_path = Path(path)
        if not search_path.exists():
            return f"错误: 路径不存在 - {path}"

        files = list(search_path.rglob(pattern))
        if not files:
            return f"未找到匹配 '{pattern}' 的文件"

        return "\n".join([str(f) for f in files])
    except Exception as e:
        return f"搜索文件时出错: {e}"


def get_all_tools():
    """获取所有可用工具。
    
    Returns:
        工具列表
    """
    return [
        read_file,
        write_file,
        list_directory,
        execute_python,
        search_files,
    ]
