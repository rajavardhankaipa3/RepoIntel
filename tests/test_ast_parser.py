
from backend.analyzer.ast_parser import ASTParser


def test_function_extraction(tmp_path):

    file = tmp_path / "sample.py"

    file.write_text(
        "def add(a, b):\n    return a + b\n"
    )

    result = ASTParser().parse(file)

    assert result["functions"][0]["name"] == "add"
    assert result["functions"][0]["parameters"] == ["a", "b"]
    assert result["errors"] == []


def test_import_extraction(tmp_path):

    file = tmp_path / "sample.py"

    file.write_text("from database import get_user\n")

    result = ASTParser().parse(file)

    assert result["imports"][0]["module"] == "database"
    assert result["imports"][0]["name"] == "get_user"


def test_class_extraction(tmp_path):

    file = tmp_path / "sample.py"

    file.write_text("class User:\n    pass\n")

    result = ASTParser().parse(file)

    assert result["classes"][0]["name"] == "User"


def test_invalid_python(tmp_path):

    file = tmp_path / "broken.py"

    file.write_text("def broken(")

    result = ASTParser().parse(file)

    assert len(result["errors"]) > 0
