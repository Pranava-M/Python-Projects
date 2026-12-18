# Python Projects

A collection of my early Python projects, written while learning the language: desktop GUIs with Tkinter, file
handling and game logic. Each folder runs on its own, on Windows, macOS and Linux.

| Project | Description |
| --- | --- |
| [2048](python/2048%20game/2048-game-main) | The 2048 sliding-tile puzzle with a Tkinter GUI, arrow-key controls, live score and session best. |
| [CineBook Pro](python/movie%20booking/Movie-main) | Movie ticket booking with an interactive 13 × 10 seat map, multi-seat booking, card-format checks, generated tickets and booking history saved to JSON. |
| [Hospital Management](python/Hospital-Mangamnet/-hospital-management-system-main) | A Tkinter hospital system covering patients, doctors, nurses, departments, rooms, appointments, medical records, billing, pharmacy and lab tests, with data saved to local files. |
| [Scientific Calculator and Dice Roller](python/calsin%20,%20dice/Calsin-dice-main) | A Tkinter scientific calculator (trigonometric and inverse functions, logarithms, roots, powers) and a command-line dice simulator. The folder also holds a C program for college records with file handling. |

## Running a project

Requires Python 3.8 or newer with Tkinter (included with the standard Windows and macOS installers; on
Debian/Ubuntu run `sudo apt install python3-tk`). CineBook also needs NumPy.

```bash
git clone https://github.com/Pranava-M/Python-Projects.git
cd Python-Projects
pip install -r requirements.txt
cd "python/<project folder>"
python <file>.py        # for example: python 2024game.py
```

## Tests

```bash
pip install -r requirements-dev.txt
python -m pytest -q          # on Linux without a desktop: xvfb-run -a python -m pytest -q
```

The tests check every 2048 move against an independent implementation of the rules on thousands of random boards,
drive the calculator's buttons and keyboard input, select and deselect CineBook seats, save and reload movie data,
and start the hospital app. CI runs them on every pull request under a virtual display.

---

### Author

**Pranav Machireddy** — B.Tech Computer Science and Engineering, Amrita Vishwa Vidyapeetham  
[Portfolio](https://pranav-machireddy.netlify.app) · [LinkedIn](https://www.linkedin.com/in/pranav-machireddy-554163311) · [GitHub](https://github.com/Pranava-M)
