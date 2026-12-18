import tkinter as tk

import pytest

from conftest import load

cinebook = load("movie booking/Movie-main/moviespot.py", "moviespot")
hospital = load("Hospital-Mangamnet/-hospital-management-system-main/main.py", "hospital_app")


@pytest.fixture()
def root():
    r = tk.Tk()
    r.withdraw()
    yield r
    r.destroy()


def test_seats_can_be_selected_and_deselected(root):
    cinebook.initialize_data()
    window = cinebook.SeatSelection(root, 0, 0)
    window.toggle_seat(0, 0)
    window.toggle_seat(1, 4)
    assert window.selected_seats == ["A1", "B5"]
    window.toggle_seat(0, 0)                      # used to crash outside Windows
    assert window.selected_seats == ["B5"]


def test_movie_data_survives_save_and_load(in_tmp_dir):
    cinebook.initialize_data()
    cinebook.movies[0]["available_seats"][0][2][3] = False
    cinebook.save_data("movies.json")
    cinebook.load_data("movies.json")
    assert bool(cinebook.movies[0]["available_seats"][0][2][3]) is False


def test_hospital_app_starts(root, in_tmp_dir):
    hospital.HospitalGUI(root)                    # used to crash outside Windows ('zoomed')
