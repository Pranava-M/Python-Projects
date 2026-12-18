import pytest

from conftest import load

calc = load("calsin , dice/Calsin-dice-main/calsin.py", "calsin")


@pytest.fixture()
def app(monkeypatch):
    errors = []
    monkeypatch.setattr(calc.messagebox, "showerror", lambda title, message: errors.append(message))
    a = calc.ScientificCalculator()
    a.withdraw()
    a.errors = errors
    yield a
    a.destroy()


def press(app, *keys):
    app.clear_display()
    for key in keys:
        app.button_click(key)
    return app.current_input


@pytest.mark.parametrize("keys, result", [
    (("5", "+", "0", "="), "5.0"),          # used to fail with "Division by zero"
    (("8", "×", "2", "="), "16.0"),
    (("8", "*", "2", "="), "16.0"),          # keyboard multiply
    (("9", "/", "3", "="), "3.0"),           # keyboard divide
    (("2", "^", "10", "="), "1024.0"),
    (("7", "-", "9", "="), "-2.0"),
])
def test_arithmetic(app, keys, result):
    assert press(app, *keys) == result
    assert app.errors == []


def test_division_by_zero_is_reported(app):
    press(app, "7", "÷", "0", "=")
    assert app.errors == ["Division by zero!"]


def test_history_keeps_every_calculation(app):
    for keys in (("1", "+", "1", "="), ("2", "+", "2", "="), ("3", "+", "3", "=")):
        press(app, *keys)
    lines = app.history_text.get("1.0", "end").strip().splitlines()
    assert lines[-3:] == ["1.0 + 1.0 = 2.0", "2.0 + 2.0 = 4.0", "3.0 + 3.0 = 6.0"]


def test_scientific_functions(app):
    press(app, "9")
    app.sci_button_click("√")
    assert app.current_input == "3.0"
