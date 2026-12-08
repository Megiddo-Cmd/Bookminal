from __future__ import annotations
import curses
from time import monotonic
from ..core.epub import EPUBBook
from ..core.parser import xhtml_to_text
from ..core.pagination import Paginator
from ..translation import TranslationService, TranslationCancelled

def reader_screen(stdscr,db,row,translation=None):
    book_id,path,title,author,last_opened,progress,chapter,page=row
    with EPUBBook(path) as book:
        current=max(0,min(chapter,len(book.chapters)-1)); pages=[]; pos=page; started=monotonic(); translated=None; show_translation=False; dual=False
        service=translation or TranslationService(); installed=service.models.installed(); model_id=installed[0]['id'] if installed else None
        def load():
            nonlocal pages,pos,translated
            pages=Paginator(max(20,stdscr.getmaxyx()[1]-4),max(4,stdscr.getmaxyx()[0]-6)).paginate(xhtml_to_text(book.chapter_xhtml(book.chapters[current])))
            pos=max(0,min(pos,len(pages)-1)); translated=None
        load()
        while True:
            h,w=stdscr.getmaxyx(); stdscr.erase(); p=pages[pos]; lines=list(p.lines)
            if show_translation or dual:
                if translated is None and model_id:
                    try: translated=service.translate('\n'.join(lines),model_id,'en','ko')
                    except Exception: translated='[번역 실패 또는 설치된 모델 없음]'
                trans_lines=(translated or '[모델을 M 메뉴에서 설치하세요]').splitlines()
                lines=trans_lines if show_translation and not dual else (lines+['','── TRANSLATION ──']+trans_lines)
            head=f'{title} | {book.chapters[current].title} | {pos+1}/{len(pages)}'; stdscr.addstr(0,1,head[:w-2],curses.A_BOLD)
            for i,line in enumerate(lines):
                if i+2<h-2: stdscr.addstr(i+2,2,line[:w-4])
            stdscr.addstr(h-1,1,'←→/SPACE 페이지  T 목차  B 북마크  F 검색  Y 번역  A 동시표시  L 언어  ESC 뒤로'[:w-2])
            key=stdscr.getch()
            if key==27:
                db.update_position(book_id,current,pos,len(book.chapters)); db.add_history(book_id,current,pos,int(monotonic()-started)); service.unload(); return
            if key in (curses.KEY_RIGHT,ord(' ')):
                if pos+1<len(pages): pos+=1
                elif current+1<len(book.chapters): current+=1; pos=0; load()
            elif key==curses.KEY_LEFT:
                if pos>0: pos-=1
                elif current>0: current-=1; load(); pos=len(pages)-1
            elif key in (ord('b'),ord('B')): db.add_bookmark(book_id,current,pos)
            elif key==ord('Y'): show_translation=not show_translation; dual=False
            elif key==ord('A'): dual=not dual; show_translation=False
            elif key in (ord('t'),ord('T')):
                current=(current+1)%len(book.chapters); pos=0; load()
            elif key==ord('l'):
                pass
            elif key in (ord('+'),ord('=')): load()
