# 서재 (Seojae) — 고속 빌드 + 오프라인 자동 업데이트 (v4)

참고하신 `kakuyomu-reader-ipa.zip`의 고속 빌드 구성을 적용하고, 지원 종료된 `macos-14` 오류를 수정했습니다.

## v4 변경 사항
- **러너 오류 수정**: 2026년 11월 지원 종료된 `macos-14` → **`macos-15-intel`**로 변경 (참고 앱과 동일, 안정적·대기 단축)
- **XcodeGen 초고속 설치 (~2초)**: 느린 `brew install xcodegen` 대신 GitHub 릴리스 프리빌드 바이너리를 직접 내려받아 설치
- **Xcode 빌드 최적화**: `ARCHS=arm64`, `COMPILER_INDEX_STORE_ENABLE=NO` 추가로 불필요한 인덱싱 제거
- **연속 푸시 취소**: `concurrency` 설정으로 대기 중인 이전 빌드를 자동 취소
- **기존 기능 유지**: 오프라인 기본 내장 + 온라인 시 `https://meme532.github.io/Seojaeapp/index.html` 자동 업데이트, `web/` 수정 시 `.ipa` 재빌드 건너뜀, 일괄 삭제, GitHub Private Gist 기기 간 연동, `파일 앱 → 나의 iPad → 서재 → seojae_library.json` 백업, 동일 Bundle ID(`com.seojae.novelwriter`) 기록 보존
