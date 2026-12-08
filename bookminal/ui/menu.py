from __future__ import annotations
import curses

def menu(stdscr,title,items,footer='↑↓ 이동  ENTER 선택  Q 종료'):
    selected=0
    while True:
        stdscr.erase(); h,w=stdscr.getmaxyx(); stdscr.addstr(1,max(0,(w-len(title))//2),title,curses.A_BOLD)
        for i,item in enumerate(items):
            text=f'[ {i+1} ] {item}'
            attr=curses.A_REVERSE if i==selected else curses.A_NORMAL
            if 4+i<h-2: stdscr.addstr(4+i, max(0,(w-len(text))//2), text[:max(1,w-1)], attr)
        if h>1: stdscr.addstr(h-1,1,footer[:max(1,w-2)])
        key=stdscr.getch()
        if key in (ord('q'),ord('Q'),27): return -1
        if key in (curses.KEY_UP,ord('k')): selected=(selected-1)%len(items)
        elif key in (curses.KEY_DOWN,ord('j')): selected=(selected+1)%len(items)
        elif key in (10,13,curses.KEY_ENTER): return selected
        elif ord('1')<=key<=ord('9') and key-ord('1')<len(items): return key-ord('1')
