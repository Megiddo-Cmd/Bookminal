from __future__ import annotations
import curses
THEMES={'classic':(curses.COLOR_GREEN,curses.COLOR_BLACK),'midnight':(curses.COLOR_CYAN,curses.COLOR_BLACK),'sepia':(curses.COLOR_YELLOW,curses.COLOR_BLACK),'paper':(curses.COLOR_BLACK,curses.COLOR_WHITE),'crt':(curses.COLOR_GREEN,curses.COLOR_BLACK),'amber':(curses.COLOR_YELLOW,curses.COLOR_BLACK)}
def setup(theme='midnight'):
    curses.start_color(); curses.use_default_colors()
    fg,bg=THEMES.get(theme,THEMES['midnight'])
    curses.init_pair(1,fg,bg); curses.init_pair(2,curses.COLOR_BLACK if bg==curses.COLOR_WHITE else curses.COLOR_WHITE,bg); curses.init_pair(3,curses.COLOR_RED,bg)
    return curses.color_pair(1),curses.color_pair(2),curses.color_pair(3)
