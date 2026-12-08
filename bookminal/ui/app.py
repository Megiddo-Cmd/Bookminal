from __future__ import annotations
import curses
from .themes import setup
from .menu import menu
from .library import library_screen
from .reader import reader_screen
from ..config import APP_NAME,VERSION,DEFAULTS
from ..storage.database import Database

def run(stdscr,db=None):
    db=db or Database(); setup(db.setting('theme',DEFAULTS['theme'])); stdscr.keypad(True)
    def open_book(row): reader_screen(stdscr,db,row)
    while True:
        choice=menu(stdscr,f'{APP_NAME}  A Quiet Place for Digital Reading',["Continue Reading","My Library","Reading History","Bookmarks","Search","Settings","Help"])
        if choice<0: return
        if choice==0:
            rows=db.books();
            if rows: open_book(rows[0])
        elif choice==1: library_screen(stdscr,db,open_book)
        elif choice==2: show_stats(stdscr,db)
        elif choice==3: show_bookmarks(stdscr,db)
        elif choice==4: library_screen(stdscr,db,open_book)
        elif choice==5: settings(stdscr,db)
        elif choice==6: help_screen(stdscr)

def wait(stdscr): stdscr.getch()
def show_stats(stdscr,db):
    stdscr.erase(); s=db.stats(); stdscr.addstr(2,2,f"도서: {s['books']}  북마크: {s['bookmarks']}  독서 시간: {s['seconds']}초"); stdscr.addstr(4,2,'아무 키나 누르면 돌아갑니다'); wait(stdscr)
def show_bookmarks(stdscr,db):
    stdscr.erase(); stdscr.addstr(1,2,'BOOKMARKS',curses.A_BOLD)
    for i,b in enumerate(db.bookmarks()[:max(1,stdscr.getmaxyx()[0]-4)]): stdscr.addstr(3+i,2,f'책 {b[1]} / 챕터 {b[2]+1} / 페이지 {b[3]+1}')
    wait(stdscr)
def settings(stdscr,db):
    themes=['classic','midnight','sepia','paper','crt','amber']; current=db.setting('theme','midnight'); idx=themes.index(current) if current in themes else 0
    choice=menu(stdscr,'SETTINGS',[f'Theme: {current}','Animations: {db.setting("animations","off")}','Line spacing: {db.setting("line_spacing","1")}'])
    if choice==0: db.set_setting('theme',themes[(idx+1)%len(themes)])
def help_screen(stdscr):
    stdscr.erase(); stdscr.addstr(2,2,'BOOKMINAL HELP'); stdscr.addstr(4,2,'ENTER 선택 | 방향키 이동 | Q 종료 | ESC 뒤로'); wait(stdscr)
