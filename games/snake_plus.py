import curses, time, random
from . import common

def play(settings=None):
    if settings is None: settings = common.load_settings()
    def main(stdscr):
        curses.curs_set(0)
        COLORS, C = common.safe_colors(settings.get("colors", True))
        stdscr.nodelay(True); stdscr.timeout(0)
        sh, sw = stdscr.getmaxyx()

        # difficulty: speed and growth
        if settings.get("difficulty") == "easy":
            tick_delay = 0.12; growth = 1
        elif settings.get("difficulty") == "hard":
            tick_delay = 0.07; growth = 3
        else:
            tick_delay = 0.1; growth = 2

        # playfield bounds
        top, left = 1, 2
        bottom, right = sh-2, sw-3

        # initial snake centered
        midy, midx = sh//2, sw//2
        snake = [[midy, midx+i] for i in range(0, -4, -1)]  # head at [0]
        direction = curses.KEY_RIGHT
        pending_growth = 0
        score = 0
        paused = False

        def place_food():
            while True:
                y = random.randint(top, bottom)
                x = random.randint(left, right)
                if [y,x] not in snake:
                    return [y,x]

        food = place_food()

        if settings.get("show_tutorial", True):
            show_help(stdscr, COLORS, C)

        last = time.time()
        accum = 0.0

        def draw():
            stdscr.erase()
            # border
            for x in range(left-1, right+2):
                try: stdscr.addch(top-1, x, '#'); stdscr.addch(bottom+1, x, '#')
                except curses.error: pass
            for y in range(top-1, bottom+2):
                try: stdscr.addch(y, left-1, '#'); stdscr.addch(y, right+1, '#')
                except curses.error: pass
            # hud
            try: stdscr.addstr(0, 1, f"Score:{score}  (p pause, h help, q quit)", C(7) if COLORS else 0)
            except curses.error: pass
            # food
            try: stdscr.addch(food[0], food[1], '*', C(4) if COLORS else 0)
            except curses.error: pass
            # snake
            for i,(y,x) in enumerate(snake):
                ch = 'O' if i==0 else 'o'
                col = 2 if i==0 else 3
                try: stdscr.addch(y, x, ch, C(col) if COLORS else 0)
                except curses.error: pass
            stdscr.refresh()

        while True:
            now = time.time()
            dt = now - last; last = now; accum += dt

            # INPUT
            key = stdscr.getch()
            if key == ord('q'): break
            if key == ord('p'): paused = not paused
            if key in (ord('h'), ord('?')): show_help(stdscr, COLORS, C)
            if key in (curses.KEY_LEFT, curses.KEY_RIGHT, curses.KEY_UP, curses.KEY_DOWN):
                opposite = {curses.KEY_LEFT:curses.KEY_RIGHT, curses.KEY_RIGHT:curses.KEY_LEFT, curses.KEY_UP:curses.KEY_DOWN, curses.KEY_DOWN:curses.KEY_UP}
                if key != opposite.get(direction, None):
                    direction = key

            if paused:
                try: stdscr.addstr(2, 2, "PAUSED", curses.A_REVERSE)
                except curses.error: pass
                stdscr.refresh(); time.sleep(0.05); continue

            # UPDATE at fixed rate
            if accum >= tick_delay:
                accum = 0.0
                # move head
                head = snake[0][:]
                if direction == curses.KEY_LEFT: head[1] -= 1
                elif direction == curses.KEY_RIGHT: head[1] += 1
                elif direction == curses.KEY_UP: head[0] -= 1
                elif direction == curses.KEY_DOWN: head[0] += 1

                # collisions
                if head[0] < top or head[0] > bottom or head[1] < left or head[1] > right or head in snake:
                    common.save_score("snake+", score)
                    game_over(stdscr, f"Game Over ({score})", COLORS, C); break

                snake.insert(0, head)

                # food
                if head == food:
                    score += 1; pending_growth += growth
                    food = place_food()
                else:
                    if pending_growth > 0:
                        pending_growth -= 1
                    else:
                        snake.pop()

            draw()
            time.sleep(0.01)

    curses.wrapper(main)

def show_help(stdscr, COLORS, C):
    stdscr.erase()
    lines = ["Snake+","arrows move   p=pause   h=help   q=quit","","Eat * to grow. Don't hit walls or yourself.","Press any key to start..."]
    y = 4
    for i,ln in enumerate(lines):
        try: stdscr.addstr(y+i, 4, ln, (C(6)|curses.A_BOLD) if (i==0 and COLORS) else (curses.A_BOLD if i==0 else 0))
        except curses.error: pass
    stdscr.refresh(); stdscr.getch()

def game_over(stdscr, text, COLORS, C):
    try: stdscr.addstr(2, 2, text, (C(5)|curses.A_BOLD) if COLORS else curses.A_BOLD)
    except curses.error: pass
    stdscr.addstr(4, 2, "Press any key to return...", 0); stdscr.refresh(); stdscr.getch()
