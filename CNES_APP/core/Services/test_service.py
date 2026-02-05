import pytest
import sys
import os
import tempfile
import shutil
import csv
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock, mock_open
import subprocess

# Add the project root to sys.path to allow imports from core
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from core.Services.doc_service import DocService
from core.Services import diagram_service
from core.Quiz.question import Question
from core.Quiz.quiz import Quiz
from core.Quiz.user import User
from core.Quiz.result import Result
from core.Quiz.statistics import Statistics
from core.Word import word_reader
from core.Word import json_export
from core.Word import yaml_export
from core.UI.window_manager import window_manager


class TestDocService:
    """Test class for DocService using pytest"""

    @pytest.fixture
    def temp_project_root(self, tmp_path):
        """Create a temporary project structure for testing"""
        # Create mock project structure
        project_root = tmp_path / "mock_project"
        docs_dir = project_root / "docs"
        build_dir = docs_dir / "_build"
        html_dir = build_dir / "html"

        # Create directories
        docs_dir.mkdir(parents=True)
        build_dir.mkdir()
        html_dir.mkdir()

        # Create mock conf.py and index.rst
        (docs_dir / "conf.py").write_text("# Mock Sphinx config")
        (docs_dir / "index.rst").write_text("Mock Documentation\n==================")
        (html_dir / "index.html").write_text("<html>Mock HTML</html>")

        return project_root

    @pytest.fixture
    def doc_service(self, temp_project_root):
        """Create DocService instance with temporary project root"""
        return DocService(temp_project_root)

    def test_init_default(self):
        """Test DocService initialization with default project root"""
        service = DocService()
        assert service.project_root == Path(__file__).parent.parent.parent
        assert service.docs_dir == service.project_root / "docs"
        assert service.source_dir == service.docs_dir
        assert service.build_dir == service.docs_dir / "_build"
        assert service.html_dir == service.build_dir / "html"

    def test_init_custom_root(self, temp_project_root):
        """Test DocService initialization with custom project root"""
        service = DocService(temp_project_root)
        assert service.project_root == temp_project_root
        assert service.docs_dir == temp_project_root / "docs"

    @patch('subprocess.run')
    def test_check_sphinx_installation_success(self, mock_run, doc_service):
        """Test successful Sphinx installation check"""
        mock_run.return_value = Mock(stdout="4.5.0\n", returncode=0)

        result = doc_service.check_sphinx_installation()
        assert result is True
        mock_run.assert_called_once()

    @patch('subprocess.run')
    def test_check_sphinx_installation_failure(self, mock_run, doc_service):
        """Test failed Sphinx installation check"""
        mock_run.side_effect = subprocess.CalledProcessError(1, 'python')

        result = doc_service.check_sphinx_installation()
        assert result is False

    @patch('subprocess.check_call')
    def test_install_sphinx_success(self, mock_check_call, doc_service):
        """Test successful Sphinx installation"""
        mock_check_call.return_value = None

        result = doc_service.install_sphinx()
        assert result is True
        mock_check_call.assert_called_once()

    @patch('subprocess.check_call')
    def test_install_sphinx_failure(self, mock_check_call, doc_service):
        """Test failed Sphinx installation"""
        mock_check_call.side_effect = subprocess.CalledProcessError(1, 'pip')

        result = doc_service.install_sphinx()
        assert result is False

    @patch('core.Services.doc_service.DocService.check_sphinx_installation')
    def test_build_html_no_sphinx(self, mock_check, doc_service):
        """Test build_html when Sphinx is not available"""
        mock_check.return_value = False

        result = doc_service.build_html()
        assert result is False

    @patch('core.Services.doc_service.DocService.check_sphinx_installation')
    def test_build_html_no_docs_dir(self, mock_check, doc_service, tmp_path):
        """Test build_html when docs directory doesn't exist"""
        mock_check.return_value = True
        doc_service.docs_dir = tmp_path / "nonexistent"

        result = doc_service.build_html()
        assert result is False

    @patch('subprocess.run')
    @patch('core.Services.doc_service.DocService.check_sphinx_installation')
    def test_build_html_success(self, mock_check, mock_run, doc_service, temp_project_root):
        """Test successful HTML build"""
        mock_check.return_value = True
        mock_run.return_value = Mock(returncode=0, stdout="", stderr="")

        result = doc_service.build_html()
        assert result is True
        mock_run.assert_called_once()

    @patch('subprocess.run')
    @patch('core.Services.doc_service.DocService.check_sphinx_installation')
    def test_build_html_failure(self, mock_check, mock_run, doc_service, temp_project_root):
        """Test failed HTML build"""
        mock_check.return_value = True
        mock_run.return_value = Mock(returncode=1, stdout="error", stderr="build failed")

        result = doc_service.build_html()
        assert result is False

    def test_clean_build_existing_dir(self, doc_service, temp_project_root):
        """Test cleaning existing build directory"""
        # Ensure build dir exists
        assert doc_service.build_dir.exists()

        result = doc_service.clean_build()
        assert result is True
        assert not doc_service.build_dir.exists()

    def test_clean_build_nonexistent_dir(self, doc_service, tmp_path):
        """Test cleaning non-existent build directory"""
        doc_service.build_dir = tmp_path / "nonexistent"

        result = doc_service.clean_build()
        assert result is True

    @patch('core.Services.doc_service.DocService.clean_build')
    @patch('core.Services.doc_service.DocService.build_html')
    def test_update_docs_success(self, mock_build, mock_clean, doc_service):
        """Test successful documentation update"""
        mock_clean.return_value = True
        mock_build.return_value = True

        result = doc_service.update_docs()
        assert result is True
        mock_clean.assert_called_once()
        mock_build.assert_called_once()

    @patch('core.Services.doc_service.DocService.clean_build')
    @patch('core.Services.doc_service.DocService.build_html')
    def test_update_docs_clean_failure(self, mock_build, mock_clean, doc_service):
        """Test documentation update when clean fails"""
        mock_clean.return_value = False

        result = doc_service.update_docs()
        assert result is False
        mock_clean.assert_called_once()
        mock_build.assert_not_called()

    @patch('os.startfile')
    @patch('os.name', 'nt')
    def test_open_docs_windows_success(self, mock_startfile, doc_service, temp_project_root):
        """Test opening docs on Windows"""
        result = doc_service.open_docs()
        assert result is True
        mock_startfile.assert_called_once()

    @patch('subprocess.run')
    @patch('os.name', 'posix')
    def test_open_docs_posix_success(self, mock_run, doc_service, temp_project_root):
        """Test opening docs on POSIX systems"""
        result = doc_service.open_docs()
        assert result is True
        mock_run.assert_called_once_with(['xdg-open', str(doc_service.html_dir / "index.html")])

    def test_open_docs_no_index_file(self, doc_service, tmp_path):
        """Test opening docs when index file doesn't exist"""
        doc_service.html_dir = tmp_path / "empty_html"

        result = doc_service.open_docs()
        assert result is False


class TestDiagramService:
    """Test class for diagram_service functions using pytest"""

    @pytest.fixture
    def temp_core_path(self, tmp_path):
        """Create temporary core directory structure"""
        core_path = tmp_path / "core"
        core_path.mkdir()

        # Create mock Python files with classes
        (core_path / "test_class.py").write_text("""
class TestClass:
    def __init__(self):
        self.attr = "value"

class AnotherClass:
    def __init__(self):
        self.test_instances = []
        self.another_dict = {}
""")

        return core_path

    @pytest.fixture
    def temp_diagram_path(self, tmp_path):
        """Create temporary diagram file"""
        diagram_path = tmp_path / "diagram.md"
        diagram_path.write_text("""```mermaid
classDiagram
    class TestClass
    class AnotherClass
```
""")
        return diagram_path

    @patch('subprocess.run')
    @patch('core.Services.diagram_service.append_associations_to_diagram')
    def test_generate_class_diagram_success(self, mock_append, mock_run, temp_core_path):
        """Test successful class diagram generation"""
        mock_run.return_value = Mock(returncode=0, stdout="", stderr="")

        diagram_service.generate_class_diagram()

        # Verify pymermaider was called
        assert mock_run.call_count >= 1
        mock_append.assert_called_once()

    @patch('subprocess.run')
    @patch('core.Services.diagram_service.append_associations_to_diagram')
    def test_generate_class_diagram_install_retry(self, mock_append, mock_run, temp_core_path):
        """Test class diagram generation with installation retry"""
        # First call fails with FileNotFoundError, second succeeds
        mock_run.side_effect = [FileNotFoundError, Mock(returncode=0)]

        diagram_service.generate_class_diagram()

        assert mock_run.call_count == 2
        mock_append.assert_called_once()

    @patch('subprocess.run')
    @patch('core.Services.diagram_service.append_associations_to_diagram')
    def test_generate_class_diagram_failure(self, mock_append, mock_run, temp_core_path):
        """Test class diagram generation failure"""
        mock_run.return_value = Mock(returncode=1, stderr="Error occurred")

        diagram_service.generate_class_diagram()

        mock_append.assert_called_once()

    @patch('os.path.exists')
    def test_visualize_diagram_invalid_type(self, mock_exists):
        """Test visualize_diagram with invalid diagram type"""
        with patch('builtins.print') as mock_print:
            diagram_service.visualize_diagram('invalid')

            mock_print.assert_called_with("Invalid diagram type. Use 'class' or 'flowchart'")

    @patch('os.path.exists')
    @patch('mermaid_cli.render_mermaid_file_sync')
    def test_visualize_diagram_class_success(self, mock_render, mock_exists):
        """Test successful class diagram visualization"""
        mock_exists.return_value = True

        diagram_service.visualize_diagram('class')

        mock_render.assert_called_once()

    @patch('os.path.exists')
    @patch('mermaid_cli.render_mermaid_file_sync')
    def test_visualize_diagram_flowchart_success(self, mock_render, mock_exists):
        """Test successful flowchart visualization"""
        mock_exists.return_value = True

        diagram_service.visualize_diagram('flowchart')

        mock_render.assert_called_once()

    @patch('os.path.exists')
    def test_visualize_diagram_missing_file(self, mock_exists):
        """Test visualization when diagram file doesn't exist"""
        mock_exists.return_value = False

        with patch('builtins.print') as mock_print:
            diagram_service.visualize_diagram('class')

            # Check that print was called with the correct message containing the path
            mock_print.assert_called_once()
            call_args = mock_print.call_args[0][0]
            assert "Diagram file not found:" in call_args
            assert "class_diagram.md" in call_args

    @pytest.mark.skip(reason="Complex import mocking for installation retry is difficult to test reliably")
    def test_visualize_diagram_install_retry(self):
        """Test visualization with mermaid-cli installation - skipped due to complexity"""
        pass

    def test_detect_associations_basic(self, temp_core_path):
        """Test basic association detection"""
        relationships = diagram_service.detect_associations(str(temp_core_path))

        assert 'associations' in relationships
        assert 'compositions' in relationships
        assert isinstance(relationships['associations'], set)
        assert isinstance(relationships['compositions'], set)

    def test_get_full_name_name(self):
        """Test get_full_name with Name node"""
        import ast

        name_node = ast.Name(id='TestClass', ctx=ast.Load())
        result = diagram_service.get_full_name(name_node)

        assert result == 'TestClass'

    def test_get_full_name_attribute(self):
        """Test get_full_name with Attribute node"""
        import ast

        attr_node = ast.Attribute(
            value=ast.Name(id='module', ctx=ast.Load()),
            attr='TestClass',
            ctx=ast.Load()
        )
        result = diagram_service.get_full_name(attr_node)

        assert result == 'module.TestClass'

    def test_get_full_name_none(self):
        """Test get_full_name with unsupported node"""
        import ast

        result = diagram_service.get_full_name(ast.Str(s='test'))
        assert result is None

    @patch('builtins.open', new_callable=mock_open, read_data="""```mermaid
classDiagram
    class TestClass
```
""")
    def test_append_associations_success(self, mock_file, temp_diagram_path):
        """Test successful appending of associations to diagram"""
        relationships = {
            'associations': {('ClassA', 'ClassB', 'association')},
            'compositions': {('ClassC', 'ClassD', 'composition')}
        }

        diagram_service.append_associations_to_diagram(str(temp_diagram_path), relationships)

        # Verify file was opened for reading and writing
        assert mock_file.call_count == 2

    @patch('builtins.open', new_callable=mock_open, read_data="no closing fence")
    def test_append_associations_no_fence(self, mock_file, temp_diagram_path):
        """Test appending associations when no closing fence found"""
        relationships = {'associations': set(), 'compositions': set()}

        with patch('builtins.print') as mock_print:
            diagram_service.append_associations_to_diagram(str(temp_diagram_path), relationships)

            mock_print.assert_called_with("Could not find end of Mermaid diagram to append associations.")

    @patch('builtins.open', side_effect=Exception("File error"))
    def test_append_associations_file_error(self, mock_file, temp_diagram_path):
        """Test appending associations with file error"""
        relationships = {'associations': set(), 'compositions': set()}

        with patch('builtins.print') as mock_print:
            diagram_service.append_associations_to_diagram(str(temp_diagram_path), relationships)

            mock_print.assert_called_with("Error appending associations: File error")


class TestQuestion:
    """Test class for Question using pytest"""

    def test_init(self):
        """Test Question initialization"""
        question = Question("What is 2+2?", ["3", "4", "5"], "4", "Math")
        assert question.text == "What is 2+2?"
        assert question.choices == ["3", "4", "5"]
        assert question.answer == "4"
        assert question.theme == "Math"

    def test_is_correct_true(self):
        """Test is_correct with correct answer"""
        question = Question("What is 2+2?", ["3", "4", "5"], "4", "Math")
        assert question.is_correct("4") is True

    def test_is_correct_false(self):
        """Test is_correct with incorrect answer"""
        question = Question("What is 2+2?", ["3", "4", "5"], "4", "Math")
        assert question.is_correct("3") is False


class TestUser:
    """Test class for User using pytest"""

    def test_init(self):
        """Test User initialization"""
        user = User("testuser")
        assert user.username == "testuser"
        assert user.answers == {}
        assert user.has_exported is False

    def test_answer(self):
        """Test answering a question"""
        user = User("testuser")
        user.answer("What is 2+2?", "4")
        assert user.answers["What is 2+2?"] == "4"


class TestResult:
    """Test class for Result using pytest"""

    def test_init(self):
        """Test Result initialization"""
        result = Result("What is 2+2?", "4", True, "Math")
        assert result.question_text == "What is 2+2?"
        assert result.user_response == "4"
        assert result.correct is True
        assert result.theme == "Math"


class TestQuiz:
    """Test class for Quiz using pytest"""

    @pytest.fixture
    def quiz(self):
        """Create a Quiz instance for testing"""
        return Quiz()

    @pytest.fixture
    def temp_csv_file(self, tmp_path):
        """Create a temporary CSV file for testing"""
        csv_file = tmp_path / "test_quiz.csv"
        csv_file.write_text('question;choices;answer;theme\nWhat is 2+2?;"3;4;5";4;Math\nWhat is 3+3?;"5;6;7";6;Math\n')
        return str(csv_file)

    def test_init(self, quiz):
        """Test Quiz initialization"""
        assert quiz.questions == []
        assert quiz.results == []

    def test_load_from_csv(self, quiz, temp_csv_file):
        """Test loading questions from CSV"""
        quiz.load_from_csv(temp_csv_file)
        assert len(quiz.questions) == 2
        assert quiz.questions[0].text == "What is 2+2?"
        assert quiz.questions[0].answer == "4"
        assert quiz.questions[0].theme == "Math"

    def test_calculate_score(self, quiz):
        """Test score calculation"""
        quiz.results = [
            Result("Q1", "A", True, "Math"),
            Result("Q2", "B", False, "Math"),
            Result("Q3", "C", True, "Science")
        ]
        assert quiz.calculate_score() == 2

    def test_answer_question(self, quiz):
        """Test answering a question"""
        quiz.questions = [Question("Q1", ["A", "B"], "A", "Math")]
        quiz.answer_question(0, "A")
        assert len(quiz.results) == 1
        assert quiz.results[0].correct is True

    @patch('builtins.open', new_callable=mock_open)
    @patch('csv.writer')
    def test_save_results_to_csv(self, mock_writer, mock_file, quiz):
        """Test saving results to CSV"""
        user = User("testuser")
        quiz.results = [Result("Q1", "A", True, "Math")]
        quiz.save_results_to_csv(user, "test.csv")
        mock_writer.assert_called()


class TestStatistics:
    """Test class for Statistics using pytest"""

    def test_score_by_theme(self):
        """Test scoring by theme"""
        results = [
            Result("Q1", "A", True, "Math"),
            Result("Q2", "B", True, "Math"),
            Result("Q3", "C", False, "Science"),
            Result("Q4", "D", True, "Science")
        ]
        scores = Statistics.score_by_theme(results)
        assert scores["Math"] == 2
        assert scores["Science"] == 1

    def test_overall_accuracy(self):
        """Test overall accuracy calculation"""
        results = [
            Result("Q1", "A", True, "Math"),
            Result("Q2", "B", False, "Math"),
            Result("Q3", "C", True, "Science")
        ]
        accuracy = Statistics.overall_accuracy(results)
        assert accuracy == (2/3) * 100

    def test_overall_accuracy_empty(self):
        """Test overall accuracy with empty results"""
        accuracy = Statistics.overall_accuracy([])
        assert accuracy == 0

    @pytest.fixture
    def temp_csv_file(self, tmp_path):
        """Create a temporary CSV file for testing"""
        csv_file = tmp_path / "test_scores.csv"
        csv_file.write_text("Q1;True;Math;user1\nQ2;False;Math;user1\nQ3;True;Science;user2\n")
        return str(csv_file)

    def test_load_scores_from_csv(self, temp_csv_file):
        """Test loading scores from CSV"""
        scores = Statistics.load_scores_from_csv(temp_csv_file)
        assert scores["user1"] == 1
        assert scores["user2"] == 1

    def test_load_scores_from_csv_not_found(self):
        """Test loading scores when file doesn't exist"""
        scores = Statistics.load_scores_from_csv("nonexistent.csv")
        assert scores == {}


class TestWordReader:
    """Test class for word_reader functions using pytest"""

    @pytest.fixture
    def temp_docx_file(self, tmp_path):
        """Create a temporary DOCX file for testing"""
        docx_file = tmp_path / "test.docx"
        # For testing purposes, we'll mock the Document class
        return str(docx_file)

    @patch('core.Word.word_reader.Document')
    def test_read_word_document(self, mock_document, temp_docx_file):
        """Test reading Word document"""
        # Mock the document structure
        mock_doc = Mock()
        mock_para1 = Mock()
        mock_para1.style.name = "Heading 1"
        mock_para1.text = "Test Title"
        mock_para2 = Mock()
        mock_para2.style.name = "Normal"
        mock_para2.text = "Test paragraph"
        mock_doc.paragraphs = [mock_para1, mock_para2]
        mock_doc.tables = []
        mock_doc.part.rels = {}

        mock_document.return_value = mock_doc

        result = word_reader.read_word_document(temp_docx_file)

        assert "titles" in result
        assert "paragraphs" in result
        assert "images" in result
        assert "tables" in result
        assert result["titles"] == ["Test Title"]
        assert result["paragraphs"] == ["Test paragraph"]


class TestJsonExport:
    """Test class for json_export functions using pytest"""

    @pytest.fixture
    def temp_json_file(self, tmp_path):
        """Create a temporary JSON file for testing"""
        return str(tmp_path / "test.json")

    @patch('core.Word.json_export.open', new_callable=mock_open)
    @patch('json.dump')
    def test_export_to_json(self, mock_json_dump, mock_file, temp_json_file):
        """Test exporting data to JSON"""
        test_data = {"titles": ["Title"], "paragraphs": ["Para"]}
        json_export.export_to_json(test_data, temp_json_file)
        mock_json_dump.assert_called_once_with(test_data, mock_file(), ensure_ascii=False, indent=4)


class TestYamlExport:
    """Test class for yaml_export functions using pytest"""

    @pytest.fixture
    def temp_yaml_file(self, tmp_path):
        """Create a temporary YAML file for testing"""
        return str(tmp_path / "test.yaml")

    @patch('core.Word.yaml_export.open', new_callable=mock_open)
    def test_export_to_yaml(self, mock_file, temp_yaml_file):
        """Test exporting data to YAML"""
        test_data = {"titles": ["Title"], "paragraphs": ["Para"]}
        yaml_export.export_to_yaml(test_data, temp_yaml_file)
        # Verify file was opened and truncated
        mock_file.assert_called_with(temp_yaml_file, 'w', encoding='utf-8')


class TestWindowManager:
    """Test class for window_manager using pytest"""

    @patch('core.UI.window_manager.main_window')
    @patch('core.UI.window_manager.user_window')
    @patch('core.UI.window_manager.question_window')
    @patch('core.UI.window_manager.result_window')
    @patch('core.UI.window_manager.leaderboard_window')
    @patch('core.UI.window_manager.word_window')
    @patch('core.UI.window_manager.appTools_window')
    def test_init(self, mock_tools, mock_word, mock_leaderboard, mock_result, mock_question, mock_user, mock_main):
        """Test window_manager initialization"""
        # Mock all window classes
        mock_main.return_value = Mock()
        mock_user.return_value = Mock()
        mock_question.return_value = Mock()
        mock_result.return_value = Mock()
        mock_leaderboard.return_value = Mock()
        mock_word.return_value = Mock()
        mock_tools.return_value = Mock()

        manager = window_manager()

        assert hasattr(manager, 'main')
        assert hasattr(manager, 'user')
        assert hasattr(manager, 'question')
        assert hasattr(manager, 'result')
        assert hasattr(manager, 'leaderboard')
        assert hasattr(manager, 'word')
        assert hasattr(manager, 'tools')
        assert manager.current == manager.main

    @patch('core.UI.window_manager.main_window')
    @patch('core.UI.window_manager.user_window')
    @patch('core.UI.window_manager.question_window')
    @patch('core.UI.window_manager.result_window')
    @patch('core.UI.window_manager.leaderboard_window')
    @patch('core.UI.window_manager.word_window')
    @patch('core.UI.window_manager.appTools_window')
    def test_switch_main(self, mock_tools, mock_word, mock_leaderboard, mock_result, mock_question, mock_user, mock_main):
        """Test switching to main window"""
        # Mock all window classes
        mock_main.return_value = Mock()
        mock_user.return_value = Mock()
        mock_question.return_value = Mock()
        mock_result.return_value = Mock()
        mock_leaderboard.return_value = Mock()
        mock_word.return_value = Mock()
        mock_tools.return_value = Mock()

        manager = window_manager()
        manager.switch("main")

        assert manager.current == manager.main


# Run tests if executed directly
if __name__ == "__main__":
    pytest.main([__file__])
