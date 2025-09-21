import os, json, time, curses

SCORE_PATH = os.path.expanduser("~/.dev-arcade-scores.json")
CONF_PATH  = os.path.expanduser("~/.dev-arcade-config.json")

DEFAULTS = {"colors": True, "difficulty": "normal", "show_tutorial": True, "fps": 50}

def load_settings():
    try:
        data = json.load(open(CONF_PATH)) if os.path.exists(CONF_PATH) else {}
    except Exception:
        data = {}
    out = DEFAULTS.copy(); out.update({k:v for k,v in data.items() if k in DEFAULTS}); return out

def save_settings(cfg):
    try: json.dump(cfg, open(CONF_PATH,"w"), indent=2)
    except Exception: pass

def save_score(game, score):
    try:
        data = json.load(open(SCORE_PATH)) if os.path.exists(SCORE_PATH) else {}
        data.setdefault(game, []); data[game].append({"score": int(score), "ts": int(time.time())})
        data[game] = sorted(data[game], key=lambda x: x["score"], reverse=True)[:10]
        json.dump(data, open(SCORE_PATH,"w"), indent=2)
    except Exception: pass

def read_scores():
    try: return json.load(open(SCORE_PATH)) if os.path.exists(SCORE_PATH) else {}
    except Exception: return {}

def safe_colors(enable_colors=True):
    if not enable_colors or not curses.has_colors(): return (False, lambda n:0)
    try:
        curses.start_color()
        try: curses.use_default_colors(); bg = -1
        except Exception: bg = 0
        palette = {1:curses.COLOR_CYAN,2:curses.COLOR_GREEN,3:curses.COLOR_YELLOW,4:curses.COLOR_MAGENTA,5:curses.COLOR_RED,6:curses.COLOR_BLUE,7:curses.COLOR_WHITE}
        for idx, fg in palette.items():
            try: curses.init_pair(idx, fg, bg)
            except Exception: curses.init_pair(idx, fg, 0)
        return (True, lambda n: curses.color_pair(n))
    except Exception:
        return (False, lambda n:0)

def draw_center(stdscr, y, text, attr=0):
    h, w = stdscr.getmaxyx(); x = max(0, (w-len(text))//2)
    try: stdscr.addstr(y, x, text[:max(0,w-1)], attr)
    except curses.error: pass
