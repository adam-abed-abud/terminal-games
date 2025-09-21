import curses, time, random
from . import common

def play(settings=None):
    if settings is None: settings = common.load_settings()
    def main(stdscr):
        curses.curs_set(0)
        COLORS, C = common.safe_colors(settings.get("colors", True))
        stdscr.nodelay(True); stdscr.timeout(0)
        sh, sw = stdscr.getmaxyx()
        if settings.get("difficulty")=="easy": step_interval,fire=0.6,0.5
        elif settings.get("difficulty")=="hard": step_interval,fire=0.35,0.7
        else: step_interval,fire=0.5,0.6
        px=sw//2; lives=3; cooldown=0; bullets=[]; rows,cols=4,8
        aliens=[(2+r*2,6+c*4) for r in range(rows) for c in range(cols)]
        direction=1; step_t=0.0; wave=1; score=0; paused=False; last=time.time()
        if settings.get("show_tutorial", True): show_help(stdscr, COLORS, C)
        def hud():
            try: stdscr.addstr(0,1,f"Lives:{lives}  Score:{score}  Wave:{wave}"[:sw-2], C(7) if COLORS else 0)
            except curses.error: pass
        def draw():
            stdscr.erase()
            for y,x in aliens:
                if 1<y<sh-1:
                    try: stdscr.addstr(y,x,"{}", C(1) if COLORS else 0)
                    except curses.error: pass
            for y,x,dy,pl in bullets:
                ch='|' if pl else 'v'; col=4 if pl else 5
                try: stdscr.addch(int(y),int(x),ch, C(col) if COLORS else 0)
                except curses.error: pass
            try: stdscr.addstr(sh-2,px,'^', (C(2)|curses.A_BOLD) if COLORS else curses.A_BOLD)
            except curses.error: pass
            hud(); stdscr.refresh()
        def move_aliens():
            nonlocal direction, aliens
            if not aliens: return
            minx=min(x for _,x in aliens); maxx=max(x for _,x in aliens)
            dx=2 if direction==1 else -2
            moved=[(y,x+dx) for y,x in aliens]
            if (direction==1 and maxx+dx>=sw-3) or (direction==-1 and minx+dx<=2):
                direction*=-1; moved=[(y+1,x) for y,x in aliens]
            aliens=moved
            if any(y>=sh-2 for y,_ in aliens): lose_life()
        def lose_life():
            nonlocal lives, px, bullets
            lives-=1; bullets=[]; px=sw//2
            if lives<=0: common.save_score("invaders+",score); game_over(stdscr,"Game Over",COLORS,C); raise SystemExit
        def next_wave():
            nonlocal aliens, wave, step_interval
            wave+=1; new_cols=min(10,6+wave); new_rows=min(6,3+wave//2)
            aliens=[(2+r*2,4+c*4) for r in range(new_rows) for c in range(new_cols)]
            step_interval=max(0.2, step_interval-0.03)
        def fire_alien():
            if not aliens: return
            by_col={}
            for y,x in aliens: by_col[x]=max(by_col.get(x,0),y)
            col=random.choice(list(by_col.keys())); ay=by_col[col]; bullets.append([ay+1,col,+1,False])
        while True:
            now=time.time(); dt=min(0.05,now-last); last=now
            key=stdscr.getch()
            if key==ord('q'): break
            if key==ord('p'): paused=not paused
            if key in (ord('h'),ord('?')): show_help(stdscr, COLORS, C)
            if not paused:
                if key==curses.KEY_LEFT: px=max(2,px-1)
                if key==curses.KEY_RIGHT: px=min(sw-3,px+1)
                if key==ord(' ') and cooldown<=0: bullets.append([sh-3,px,-1,True]); cooldown=0.12
            else:
                try: stdscr.addstr(2,2,"PAUSED",curses.A_REVERSE)
                except curses.error: pass
                stdscr.refresh(); time.sleep(0.05); continue
            if cooldown>0: cooldown-=dt
            step_t+=dt
            if step_t>=step_interval:
                move_aliens(); step_t=0.0
                if random.random()<fire: fire_alien()
            for b in bullets: b[0]+=b[2]
            bullets[:]=[b for b in bullets if 1<b[0]<sh-1]
            rem_b=set(); rem_a=set()
            for i,(by,bx,dy,pl) in enumerate(bullets):
                if not pl: continue
                for j,(ay,ax) in enumerate(aliens):
                    if abs(by-ay)<=0 and abs(bx-ax)<=1:
                        rem_b.add(i); rem_a.add(j); score+=10; break
            for i in sorted(rem_b, reverse=True): bullets.pop(i)
            for j in sorted(rem_a, reverse=True): aliens.pop(j)
            for i,(by,bx,dy,pl) in enumerate(bullets[:]):
                if pl: continue
                if by==sh-2 and abs(bx-px)<=0: bullets.remove([by,bx,dy,pl]); lose_life()
            if not aliens: score+=100; next_wave()
            draw(); time.sleep(1.0/max(10, settings.get("fps",50)))
    try: curses.wrapper(main)
    except SystemExit: pass

def show_help(stdscr, COLORS, C):
    stdscr.erase()
    lines=["Space Invaders+","←/→ move   space=fire   p=pause   h=help   q=quit","","Shoot {} and avoid enemy fire (v). Waves get harder.","","Press any key to start..."]
    y=4
    for i,ln in enumerate(lines):
        try: stdscr.addstr(y+i,4,ln,(C(6)|curses.A_BOLD) if (i==0 and COLORS) else (curses.A_BOLD if i==0 else 0))
        except curses.error: pass
    stdscr.refresh(); stdscr.getch()

def game_over(stdscr, text, COLORS, C):
    try: stdscr.addstr(2,2,text,(C(5)|curses.A_BOLD) if COLORS else curses.A_BOLD)
    except curses.error: pass
    stdscr.addstr(4,2,"Press any key to return...",0); stdscr.refresh(); stdscr.getch()
