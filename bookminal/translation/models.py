from __future__ import annotations

import json
import shutil
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable


@dataclass(frozen=True)
class ModelSpec:
    id: str
    name: str
    source: str
    target: str
    repository: str
    license: str
    size_hint: str
    languages: str
    notes: str = ""


# Metadata only: no model weights are bundled or downloaded by BOOKMINAL.
BUILTIN_MODELS = (
    ModelSpec(
        id="opus-mt-ko-en",
        name="OPUS-MT Korean → English",
        source="ko", target="en",
        repository="Helsinki-NLP/opus-mt-ko-en",
        license="Apache-2.0", size_hint="약 300 MB (원본 체크포인트 기준)",
        languages="한국어, 영어",
        notes="Tatoeba-test BLEU 41.3 / chr-F 0.588 (모델 카드 수치). ONNX 변환본을 설치해야 함.",
    ),
    ModelSpec(
        id="opus-mt-tc-big-en-ko",
        name="OPUS-MT TC Big English → Korean",
        source="en", target="ko",
        repository="Helsinki-NLP/opus-mt-tc-big-en-ko",
        license="CC-BY-4.0", size_hint="약 800 MB 내외 (변환·정밀도에 따라 변동)",
        languages="영어, 한국어",
        notes="TC Big 계열. 라이선스 고지와 모델 카드 조건을 제품 배포물에 포함해야 함.",
    ),
)


class ModelManager:
    """Manage user-installed model directories without network side effects."""

    def __init__(self, root: Path | None = None):
        self.root = root or Path.home() / ".local" / "share" / "bookminal" / "models"
        self.root.mkdir(parents=True, exist_ok=True)

    def list_specs(self) -> tuple[ModelSpec, ...]:
        return BUILTIN_MODELS

    def installed(self) -> list[dict]:
        result = []
        for path in sorted(self.root.iterdir()):
            if not path.is_dir():
                continue
            manifest = path / "bookminal-model.json"
            data = {}
            if manifest.exists():
                try:
                    data = json.loads(manifest.read_text(encoding="utf-8"))
                except (OSError, json.JSONDecodeError):
                    data = {}
            result.append({"id": path.name, "path": str(path), **data})
        return result

    def model_path(self, model_id: str) -> Path:
        path = self.root / model_id
        if not path.is_dir():
            raise FileNotFoundError(
                f"모델이 설치되지 않았습니다: {model_id}. "
                f"모델 파일을 {path} 에 수동 설치하세요."
            )
        required = ("config.json",)
        missing = [name for name in required if not (path / name).exists()]
        if missing:
            raise ValueError(f"모델 디렉터리가 불완전합니다({', '.join(missing)}): {path}")
        return path

    def remove(self, model_id: str) -> None:
        path = self.root / model_id
        if path.exists():
            shutil.rmtree(path)

    def write_manifest(self, model_id: str, **extra) -> Path:
        path = self.root / model_id
        path.mkdir(parents=True, exist_ok=True)
        manifest = path / "bookminal-model.json"
        manifest.write_text(json.dumps({"id": model_id, **extra}, ensure_ascii=False, indent=2), encoding="utf-8")
        return manifest
