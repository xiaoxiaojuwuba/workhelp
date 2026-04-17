import tempfile
from pathlib import Path

from ai_assistant_cli.tools import (
    execute_python,
    list_directory,
    read_file,
    search_files,
    write_file,
)


class TestReadFile:
    def test_read_existing_file(self):
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("test content")
            temp_path = f.name

        try:
            result = read_file.invoke({"file_path": temp_path})
            assert "test content" in result
        finally:
            Path(temp_path).unlink()

    def test_read_nonexistent_file(self):
        result = read_file.invoke({"file_path": "/nonexistent/file.txt"})
        assert "错误" in result or "Error" in result


class TestWriteFile:
    def test_write_file(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            file_path = Path(tmpdir) / "test.txt"
            result = write_file.invoke({
                "file_path": str(file_path),
                "content": "test content"
            })

            assert "成功" in result or "Success" in result
            assert file_path.exists()
            assert file_path.read_text() == "test content"

    def test_write_file_creates_directories(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            file_path = Path(tmpdir) / "subdir" / "test.txt"
            write_file.invoke({
                "file_path": str(file_path),
                "content": "test content"
            })

            assert file_path.exists()


class TestListDirectory:
    def test_list_current_directory(self):
        result = list_directory.invoke({"path": "."})
        assert isinstance(result, str)
        assert len(result) > 0

    def test_list_nonexistent_directory(self):
        result = list_directory.invoke({"path": "/nonexistent/path"})
        assert "错误" in result or "Error" in result


class TestExecutePython:
    def test_execute_simple_code(self):
        result = execute_python.invoke({"code": "print('hello')"})
        assert "hello" in result

    def test_execute_code_with_output(self):
        result = execute_python.invoke({"code": "print(1 + 1)"})
        assert "2" in result

    def test_execute_code_with_error(self):
        result = execute_python.invoke({"code": "raise ValueError('test')"})
        assert "错误" in result or "Error" in result or "ValueError" in result


class TestSearchFiles:
    def test_search_python_files(self):
        result = search_files.invoke({"pattern": "*.py", "path": "."})
        assert isinstance(result, str)
        assert ".py" in result

    def test_search_nonexistent_pattern(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            result = search_files.invoke({
                "pattern": "*.nonexistent",
                "path": tmpdir
            })
            assert "未找到" in result or "not found" in result.lower()
