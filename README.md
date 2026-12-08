# BOOKMINAL

**A Quiet Place for Digital Reading.**

EPUB 전용 터미널 독서 애플리케이션입니다. GUI나 마우스 없이 키보드로 도서관, 독서, 북마크, 검색, 통계, 설정을 사용할 수 있습니다.

## 실행

```bash
python3 -m pip install -e .
bookminal tui
# 또는
python3 -m bookminal tui
```

주요 CLI:

```text
bookminal add novel.epub
bookminal library
bookminal open novel.epub
bookminal search "keyword"
bookminal stats
bookminal version
```

독서 화면 단축키는 `←/→`, `Space`, `B`, `T`, `Y`, `A`, `Esc`이며 메인 메뉴는 방향키와 Enter를 사용합니다. 데이터는 `~/.local/share/bookminal/bookminal.sqlite3`에 저장됩니다.

## 구현 범위

EPUB 2/3 컨테이너, OPF metadata와 spine, XHTML 텍스트 추출, 자동 페이지네이션, curses 기반 TUI, 도서 등록·중복 감지, 검색·정렬, 독서 위치·북마크·기록, 통계, 테마, 로컬 번역 연결을 구현했습니다. 번역 모델 가중치는 포함하지 않으며 사용자가 별도로 설치한 ONNX 모델만 사용합니다.

`docs/translation.md`에는 모델 라이선스와 수동 설치 절차가 있습니다. 모델이 없어도 기본 EPUB 독서는 정상 동작합니다.
