# Build targets

GitHub Actions의 공개 저장소용 Apple Silicon `macos-15` runner에서 `Bookminal-macos-arm64.tar.gz`를 생성합니다. 이 artifact는 현재 Python BOOKMINAL을 PyInstaller로 묶은 **macOS arm64 Mach-O**입니다.

현재 코드만으로는 iOS/a-Shell mini용 Mach-O를 만들 수 없습니다. iOS arm64는 iOS SDK와 네이티브 포팅이 필요합니다. a-Shell은 arm64 네이티브 바이너리 또는 WebAssembly를 실행할 수 있지만, macOS Mach-O를 그대로 실행할 수는 없습니다.

따라서 이 workflow의 macOS artifact는 Mac 또는 macOS VM에서 실행하는 용도입니다. a-Shell mini용 native artifact가 필요하면 다음 단계로 Python 의존성을 제거한 C/C++ 또는 Rust 네이티브 포트를 별도 타깃으로 작성해야 합니다. 맥이 없어도 이 포트는 GitHub Actions macOS runner에서 빌드할 수 있습니다.
