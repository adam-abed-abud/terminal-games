import curses, time
from . import common
from . import flappy_plus, invaders_plus, snake_plus

OPTIONS = [
    ("▶  Play Flappy Process+", lambda s: flappy_plus.play(settings=s)),
    ("▶  Play Space Invaders+", lambda s: invaders_plus.play(settings=s)),
    ("▶  Play Snake+", lambda s: snake_plus.play(settings=s)),
    ("🏆  View High Scores", "scores"),
    ("⚙️  Settings", "settings"),
    ("❌  Quit", "quit"),
]

def menu(stdscr):
    curses.curs_set(0)
    settings = common.load_settings()
    COLORS, C = common.safe_colors(settings.get("colors", True))
    stdscr.nodelay(False); current = 0

    def draw():
        stdscr.erase()
        common.draw_center(stdscr, 2, "Dev Arcade — Terminal Edition", (C(6)|curses.A_BOLD) if COLORS else curses.A_BOLD)
        common.draw_center(stdscr, 3, "↑/↓ select • Enter confirm • h help • q quit", C(7) if COLORS else 0)
        for i,(label,_) in enumerate(OPTIONS):
            marker = "➤ " if i==current else "  "
            try: stdscr.addstr(6+i, 4, marker+label, (curses.A_REVERSE if i==current else 0)|(C(2) if COLORS else 0))
            except curses.error: pass
        stdscr.refresh()

    while True:
        draw(); ch = stdscr.getch()
        if ch in (ord('q'), 27): break
        if ch in (curses.KEY_UP, ord('k')): current = (current-1)%len(OPTIONS)
        elif ch in (curses.KEY_DOWN, ord('j')): current = (current+1)%len(OPTIONS)
        elif ch in (10,13,curses.KEY_ENTER):
            label, action = OPTIONS[current]
            if action == "quit": break
            elif action == "scores": view_scores(stdscr)
            elif action == "settings": settings = tweak_settings(stdscr, settings)
            else: action(settings)
        elif ch in (ord('h'), ord('?')): help_overlay(stdscr)

def help_overlay(stdscr):
    lines = [
        "Controls:",
        "  • Flappy: space=flap, p=pause, h=help, q=quit",
        "  • Invaders: ←/→ move, space=fire, p=pause, h=help, q=quit",
        "  • Snake: arrows move, p=pause, h=help, q=quit",
        "", "Tips:", "  • Resize your terminal for more space.", "  • Toggle colors in Settings if needed.",
    ]
    y=5
    for i,ln in enumerate(lines):
        common.draw_center(stdscr, y+i, ln, curses.A_BOLD if i==0 else 0)
    stdscr.getch()

def view_scores(stdscr):
    scores = common.read_scores(); stdscr.erase()
    common.draw_center(stdscr, 2, "🏆 High Scores", curses.A_BOLD); y=4
    if not scores: common.draw_center(stdscr, y, "No scores yet. Go set some!", 0)
    else:
        for game in ("flappy+","invaders+","snake+"):
            arr = scores.get(game, []); common.draw_center(stdscr, y, f"{game}", curses.A_UNDERLINE); y+=1
            for i,e in enumerate(arr, 1):
                common.draw_center(stdscr, y, f"  {i:>2}. {e['score']}", 0); y+=1
            y+=1
    common.draw_center(stdscr, y+1, "Press any key to return", 0); stdscr.getch()

def tweak_settings(stdscr, settings):
    items=[("Colors","colors",[("On",True),("Off",False)]),("Difficulty","difficulty",[("Easy","easy"),("Normal","normal"),("Hard","hard")]),("Tutorial on start","show_tutorial",[("Yes",True),("No",False)])]
    idx=0
    while True:
        stdscr.erase(); common.draw_center(stdscr,2,"⚙ Settings",curses.A_BOLD)
        for i,(label,key,choices) in enumerate(items):
            val=settings.get(key); txt=f"{label}: {val}"
            try: stdscr.addstr(5+i,4,("➤ " if i==idx else "  ")+txt, curses.A_REVERSE if i==idx else 0)
            except curses.error: pass
        common.draw_center(stdscr,12,"Left/Right to change • Enter to save • q to cancel",0)
        ch=stdscr.getch()
        if ch in (ord('q'),27): return settings
        if ch in (curses.KEY_UP,ord('k')): idx=(idx-1)%len(items)
        elif ch in (curses.KEY_DOWN,ord('j')): idx=(idx+1)%len(items)
        elif ch in (curses.KEY_LEFT,ord('h')):
            _,key,choices=items[idx]; vals=[v for _,v in choices]; cur=settings.get(key); settings[key]=vals[(vals.index(cur)-1)%len(vals)] if cur in vals else vals[0]
        elif ch in (curses.KEY_RIGHT,ord('l')):
            _,key,choices=items[idx]; vals=[v for _,v in choices]; cur=settings.get(key); settings[key]=vals[(vals.index(cur)+1)%len(vals)] if cur in vals else vals[0]
        elif ch in (10,13,curses.KEY_ENTER): common.save_settings(settings); return settings

def run(): curses.wrapper(menu)
