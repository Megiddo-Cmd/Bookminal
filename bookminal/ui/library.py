from __future__ import annotations
import curses
from pathlib import Path
from ..core.epub import EPUBBook, EPUBError

def library_screen(stdscr,db,open_reader):
    sort='recent'; keyword=''; selected=0
    while True:
        rows=db.books(sort,keyword); h,w=stdscr.getmaxyx(); stdscr.erase(); stdscr.addstr(1,2,'MY LIBRARY',curses.A_BOLD); stdscr.addstr(2,2,f'검색: {keyword or "-"}  정렬: {sort}   [/] 검색  S 정렬  A 추가  ESC 뒤로')
        for i,row in enumerate(rows[:max(1,h-5)]):
            text=f'{row[2]} — {row[3]}  {row[5]:.0%}'
            if i==selected: text='> '+text
            stdscr.addstr(4+i,2,text[:max(1,w-3)],curses.A_REVERSE if i==selected else 0)
        key=stdscr.getch()
        if key==27: return
        if key in (curses.KEY_UP,ord('k')) and rows: selected=max(0,selected-1)
        elif key in (curses.KEY_DOWN,ord('j')) and rows: selected=min(len(rows)-1,selected+1)
        elif key in (10,13,curses.KEY_ENTER) and rows: open_reader(rows[selected])
        elif key in (ord('s'),ord('S')): sort={'recent':'title','title':'author','author':'recent'}[sort]; selected=0
        elif key in (ord('a'),ord('A')):
            curses.echo(); stdscr.addstr(h-2,2,'EPUB 경로: '); path=stdscr.getstr().decode(); curses.noecho()
            try:
                with EPUBBook(Path(path)) as book: db.add_book(str(book.path),book.metadata.title,book.metadata.creator)
            except (EPUBError,OSError): pass
        elif key==ord('/'):
            curses.echo(); stdscr.addstr(h-2,2,'검색어: '); keyword=stdscr.getstr().decode(); curses.noecho(); selected=0
