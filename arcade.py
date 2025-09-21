import typer
from games import menu as menu_mod
from games import flappy_plus, invaders_plus
from games import common

app = typer.Typer(add_completion=False)

@app.command()
def menu():
    """Launch menu with games, settings, and highscores."""
    menu_mod.run()

@app.command()
def flappy():
    """Run Flappy Process+."""
    flappy_plus.play()

@app.command()
def invaders():
    """Run Space Invaders+."""
    invaders_plus.play()

@app.command()
def highscores():
    import json
    print(json.dumps(common.read_scores(), indent=2))

@app.command()
def settings(colors: bool = None, difficulty: str = None, tutorial: bool = None, fps: int = None):
    cfg = common.load_settings()
    if colors is not None: cfg["colors"] = colors
    if difficulty is not None: cfg["difficulty"] = difficulty
    if tutorial is not None: cfg["show_tutorial"] = tutorial
    if fps is not None: cfg["fps"] = fps
    common.save_settings(cfg)
    print("Saved settings:", cfg)

if __name__ == "__main__":
    app()

