import curses, time, random
from . import common

def play(settings=None):
    if settings is None: settings = common.load_settings()
    def main(stdscr):
        curses.curs_set(0)
        COLORS, C = common.safe_colors(settings.get("colors", True))
        stdscr.nodelay(True); stdscr.timeout(0)
        sh, sw = stdscr.getmaxyx(); ground_y = sh-2
        if settings.get("difficulty")=="easy": gravity,imp,spawn,gap,speed=0.22,-3.8,28,6,0.9
        elif settings.get("difficulty")=="hard": gravity,imp,spawn,gap,speed=0.28,-3.2,22,4,1.2
        else: gravity,imp,spawn,gap,speed=0.25,-3.5,26,5,1.0
        x=max(5,sw//6); y=sh//2; vel=0.0; shield=0; trail=[]; pipes=[]; powerups=[]
        score=0; tick=0; paused=False; next_power=120
        stars_far=[[random.randint(1,ground_y-1),random.randint(0,sw-1)] for _ in range(30)]
        stars_near=[[random.randint(1,ground_y-1),random.randint(0,sw-1)] for _ in range(15)]
        if settings.get("show_tutorial", True): show_help(stdscr, COLORS, C)
        def hud():
            t=f"Score:{score}  Speed:{speed:.1f}  Gap:{gap}  {'[SHIELD]' if shield>0 else ''}"
            try: stdscr.addstr(0,1,t[:sw-2], C(7) if COLORS else 0)
            except curses.error: pass
        def spawn_pipe():
            gy=random.randint(4,ground_y-4); pipes.append({"x":float(sw-2),"gap_y":gy,"gap_h":gap})
        last=time.time()
        while True:
            now=time.time(); dt=min(0.05,now-last); last=now
            ch=stdscr.getch()
            if ch==ord('q'): break
            if ch==ord('p'): paused=not paused
            if ch in (ord('h'),ord('?')): show_help(stdscr, COLORS, C)
            if ch==ord(' ') and not paused: vel=imp
            if paused:
                try: stdscr.addstr(2,2,"PAUSED",curses.A_REVERSE)
                except curses.error: pass
                stdscr.refresh(); time.sleep(0.05); continue
            vel+=gravity; y+=vel; trail.append((int(y),int(x)-1)); trail[:]=trail[-12:]
            if tick%spawn==0: spawn_pipe()
            if tick%next_power==0: powerups.append([random.randint(2,ground_y-2), float(sw-2)])
            for p in pipes: p["x"]-=speed
            pipes[:]=[p for p in pipes if p["x"]>0]
            for pu in powerups: pu[1]-=speed
            powerups[:]=[pu for pu in powerups if pu[1]>0]
            if tick and tick%80==0: speed=min(2.8,speed+0.1)
            if tick and tick%120==0 and gap>3: gap-=1
            if tick and tick%200==0 and spawn>18: spawn-=1
            for p in pipes:
                if int(p["x"])==int(x): score+=1
            for pu in powerups[:]:
                if int(pu[1])==int(x) and int(pu[0])==int(y): shield=min(60,shield+40); powerups.remove(pu)
            hit=(y>=ground_y or y<=1)
            if not hit:
                for p in pipes:
                    if int(p["x"])==int(x):
                        gtop=p["gap_y"]-p["gap_h"]//2; gb= p["gap_y"]+p["gap_h"]//2
                        if not (gtop<=int(y)<=gb): hit=True; break
            if hit:
                if shield>0: shield-=20
                else: common.save_score("flappy+",score); game_over(stdscr, f"Game Over ({int(score)})", COLORS, C); break
            stdscr.erase()
            for yx in stars_far:
                try: stdscr.addch(int(yx[0]),int(yx[1]),'.', C(1) if COLORS else 0)
                except curses.error: pass
            for yx in stars_near:
                try: stdscr.addch(int(yx[0]),int(yx[1]),'*', C(1) if COLORS else 0)
                except curses.error: pass
            for p in pipes:
                px=int(p["x"]); gy,gh=p["gap_y"],p["gap_h"]
                for yy in range(1,ground_y):
                    if not (gy-gh//2<=yy<=gy+gh//2):
                        try: stdscr.addch(yy,px,'|', C(2) if COLORS else 0)
                        except curses.error: pass
            for xx in range(sw):
                try: stdscr.addch(ground_y,xx,'_')
                except curses.error: pass
            for py,px in powerups:
                try: stdscr.addch(int(py),int(px),'§', C(4) if COLORS else 0)
                except curses.error: pass
            for ty,tx in trail[-6:]:
                try: stdscr.addch(int(ty),int(tx),'.', C(3) if COLORS else 0)
                except curses.error: pass
            chp='@' if shield==0 else 'Ø'
            try: stdscr.addch(int(y),int(x),chp, curses.A_BOLD|(C(3) if COLORS else 0))
            except curses.error: pass
            hud(); stdscr.refresh(); tick+=1; time.sleep(1.0/max(10, settings.get("fps",50)))
    curses.wrapper(main)

def show_help(stdscr, COLORS, C):
    stdscr.erase()
    lines=["Flappy Process+","space=flap   p=pause   h=help   q=quit","","Avoid the pipes, grab § for a temporary shield.","Score +1 per pipe. Difficulty ramps.","","Press any key to start..."]
    y=4
    for i,ln in enumerate(lines):
        try: stdscr.addstr(y+i, 4, ln, (C(6)|curses.A_BOLD) if (i==0 and COLORS) else (curses.A_BOLD if i==0 else 0))
        except curses.error: pass
    stdscr.refresh(); stdscr.getch()

def game_over(stdscr, text, COLORS, C):
    try: stdscr.addstr(2,2,text, (C(5)|curses.A_BOLD) if COLORS else curses.A_BOLD)
    except curses.error: pass
    stdscr.addstr(4,2,"Press any key to return...",0); stdscr.refresh(); stdscr.getch()
