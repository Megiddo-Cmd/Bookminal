# BOOKMINAL 로컬 번역 모듈

번역 기능은 선택 사항이며 모델 가중치는 저장소에 포함하지 않습니다. 모델을 설치하지 않아도 EPUB 파서와 기본 독서 기능은 동작해야 합니다.

## 후보 결론

- `Helsinki-NLP/opus-mt-ko-en`: 한국어→영어 기본 후보. 모델 카드 라이선스는 Apache-2.0이며 Tatoeba 평가 수치가 공개되어 있습니다.
- `Helsinki-NLP/opus-mt-tc-big-en-ko`: 영어→한국어 후보. CC-BY-4.0 고지가 필요합니다. 책 번역 품질은 실제 EPUB 샘플로 별도 평가해야 합니다.
- `facebook/m2m100_418M`: MIT이며 101개 언어를 지원하지만 단방향 OPUS-MT보다 크고 CPU/RAM 비용이 커 기본 모델에서 제외했습니다.
- `facebook/nllb-200-distilled-600M`: CC-BY-NC-4.0이고 연구용·비상업 조건이 있어 상업 배포 기본값으로 제외했습니다. 문서 번역 비권장도 모델 카드에 명시되어 있습니다.
- Argos Translate: 오프라인 패키지 설치와 CPU 기본값이 장점이지만, 이번 모듈의 1차 엔진은 요구사항에 맞춰 ONNX Runtime/Optimum으로 구현했습니다. 향후 대체 백엔드로 연결할 수 있습니다.

## 모델 설치

다운로드는 사용자가 명시적으로 수행해야 합니다. 현재 모듈은 네트워크를 호출하지 않습니다.

1. `pip install -e '.[translation]'`
2. 모델을 Optimum으로 ONNX 변환합니다. 예: `optimum-cli export onnx --model Helsinki-NLP/opus-mt-ko-en --task text2text-generation-with-past ~/.local/share/bookminal/models/opus-mt-ko-en`
3. 변환 결과 디렉터리에 `config.json`, tokenizer 파일, ONNX 파일을 둡니다.
4. 설치 후 BOOKMINAL의 모델 관리 화면에서 상태를 확인합니다.

## 통합 단축키 계약

기존 reader가 문단 텍스트를 `TranslationService.translate()`에 넘기면 됩니다.

- `Y`: 현재 문단 번역
- `Shift+Y`: 원문/번역 표시 전환
- `A`: 원문+번역 동시 표시
- `L`: source/target language 설정
- `M`: 모델 목록·설치 경로·제거·상태

번역 중 취소는 `cancel()` 콜백이 `True`를 반환하도록 reader 작업을 중단시키면 됩니다. 결과는 SQLite에 모델 ID·언어·원문 해시와 함께 캐시됩니다. 엔진은 첫 번역 때만 로드되고 `unload()`로 메모리에서 해제됩니다.
