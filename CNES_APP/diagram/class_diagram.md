```mermaid
---
title: core
---
classDiagram
    class AnimatedButton {
        - \_\_init__(self, text, parent) None
        + bounce(self)
    }

    class AnimatedRadioButton {
        - \_\_init__(self, text, parent) None
        + bounce(self)
    }

    class DocService {
        - \_\_init__(self, project_root) None
        + check_sphinx_installation(self)
        + install_sphinx(self)
        + build_html(self)
        + clean_build(self)
        + update_docs(self)
        + open_docs(self)
    }

    class FilePathHandler {
        + @staticmethod get_base_path()$
        + @staticmethod get_data_input_path(filename)$
        + @staticmethod get_data_output_path(filename)$
        + @staticmethod get_extracted_images_path(filename)$
        + @staticmethod get_diagram_path(filename)$
        + @staticmethod get_core_path()$
        + @staticmethod get_quiz_input_csv()$
        + @staticmethod get_quiz_results_csv()$
        + @staticmethod get_word_data_json()$
        + @staticmethod get_word_data_yaml()$
        + @staticmethod get_class_diagram_md()$
        + @staticmethod get_flowchart_diagram_md()$
        + @staticmethod get_class_diagram_svg()$
        + @staticmethod get_flowchart_diagram_svg()$
        + @staticmethod get_class_diagram_svg_old()$
        + @staticmethod get_flowchart_diagram_svg_old()$
    }

    class Question {
        - \_\_init__(self, text, choices, answer, theme) None
        + is_correct(self, response)
    }

    class Quiz {
        - \_\_init__(self) None
        + load_from_csv(self, csv_file)
        + calculate_score(self)
        + answer_question(self, question_index, response)
        + save_results_to_csv(self, user, csv_file)
    }

    class Result {
        - \_\_init__(self, question_text, user_response, correct, theme) None
    }

    class Statistics {
        + @staticmethod score_by_theme(results)$
        + @staticmethod overall_accuracy(results)$
        + @staticmethod load_scores_from_csv(csv_path)$
    }

    class User {
        - \_\_init__(self, username) None
        + answer(self, question_text, response)
    }

    class appTools_window {
        + Any switch_window
        + Any log_signal
        - \_\_init__(self) None
        + initUI(self)
        + log_message(self, message)
        + run_tests(self)
        + generate_class_diagram(self)
        + visualize_diagram(self, diagram_type)
        + generate_documentation(self)
        + open_documentation(self)
    }

    class leaderboard_window {
        + Any switch_window
        - \_\_init__(self) None
        + load_leaderboard(self)
        + showEvent(self, event)
        + initUI(self)
    }

    class main_window {
        + Any switch_window
        - \_\_init__(self) None
        + initUI(self)
    }

    class question_window {
        + Any switch_window
        - \_\_init__(self, user) None
        + initUI(self)
        + load_questions(self)
        + show_question(self)
        + next_question(self)
        + resizeEvent(self, event)
        + show_results(self)
    }

    class result_window {
        + Any switch_window
        - \_\_init__(self, quiz, user) None
        + export_results(self)
        + initUI(self)
    }

    class user_window {
        + Any switch_window
        - \_\_init__(self) None
        + initUI(self)
        + start_quiz(self)
    }

    class window_manager {
        - \_\_init__(self) None
        + switch(self, window_name, user)
    }

    class word_window {
        + Any switch_window
        - \_\_init__(self) None
        + initUI(self)
        + read_word_doc(self)
        + export_json(self)
        + export_yaml(self)
        + open_json(self)
        + open_yaml(self)
    }

    AnimatedButton --|> PyQt5.QtWidgets.QPushButton

    AnimatedRadioButton --|> PyQt5.QtWidgets.QRadioButton

    appTools_window --|> PyQt5.QtWidgets.QWidget

    main_window --|> PyQt5.QtWidgets.QWidget

    leaderboard_window --|> PyQt5.QtWidgets.QWidget

    question_window --|> PyQt5.QtWidgets.QWidget

    result_window --|> PyQt5.QtWidgets.QWidget

    user_window --|> PyQt5.QtWidgets.QWidget

    word_window --|> PyQt5.QtWidgets.QWidget
    window_manager --> word_window
    appTools_window --> AnimatedButton
    word_window --> AnimatedButton
    window_manager --> question_window
    window_manager --> result_window
    result_window --> AnimatedButton
    window_manager --> main_window
    main_window --> AnimatedButton
    question_window --> Quiz
    window_manager --> user_window
    window_manager --> appTools_window
    appTools_window --> DocService
    question_window --> AnimatedButton
    window_manager --> leaderboard_window
    Quiz *-- Question
    Quiz *-- Result
```
