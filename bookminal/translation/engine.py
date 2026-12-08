from __future__ import annotations

from pathlib import Path
from typing import Callable


class ONNXTranslationEngine:
    """Lazy ONNX Runtime engine using an Optimum-exported seq2seq directory."""

    def __init__(self, model_dir: Path, threads: int = 1):
        self.model_dir = model_dir
        self.threads = max(1, threads)
        self._model = None
        self._tokenizer = None

    def _load(self) -> None:
        if self._model is not None:
            return
        try:
            import onnxruntime as ort
            from optimum.onnxruntime import ORTModelForSeq2SeqLM
            from transformers import AutoTokenizer
        except ImportError as exc:
            raise RuntimeError(
                "ONNX 번역 의존성이 없습니다. pip install 'bookminal[translation]'을 실행하세요."
            ) from exc
        options = ort.SessionOptions()
        options.intra_op_num_threads = self.threads
        options.inter_op_num_threads = 1
        options.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
        self._tokenizer = AutoTokenizer.from_pretrained(self.model_dir, local_files_only=True)
        self._model = ORTModelForSeq2SeqLM.from_pretrained(
            self.model_dir,
            provider="CPUExecutionProvider",
            session_options=options,
            local_files_only=True,
        )

    def translate(self, text: str, cancel: Callable[[], bool] | None = None) -> str:
        if cancel and cancel():
            raise InterruptedError("translation cancelled")
        self._load()
        encoded = self._tokenizer(text, return_tensors="pt", truncation=True)
        output = self._model.generate(**encoded, max_new_tokens=512, num_beams=2)
        if cancel and cancel():
            raise InterruptedError("translation cancelled")
        return self._tokenizer.decode(output[0], skip_special_tokens=True).strip()

    def unload(self) -> None:
        self._model = None
        self._tokenizer = None
