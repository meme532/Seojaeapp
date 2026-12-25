# 서재 (Seojae) — 오프라인 + 무빌드 자동 업데이트 (v3)

이제 **`web/index.html`만 바꿀 때는 `.ipa`를 다시 빌드하거나 재설치할 필요가 없습니다.**

## 동작 방식 (완전 오프라인 + 자동 업데이트)
1. **항상 오프라인 가능**: 앱을 열면 기기 내부에 저장된 최신 `index.html`(없으면 앱에 기본 번들된 `web/index.html`)을 즉시 불러옵니다. 비행기 모드·오프라인에서도 빈 화면 없이 바로 집필할 수 있습니다.
2. **온라인 시 자동 업데이트**: 앱을 켜거나 백그라운드에서 돌아올 때 `https://meme532.github.io/Seojaeapp/index.html`의 변경 여부를 조용히 확인합니다.
   - 새 버전이 감지되면 정상 HTML인지 검증(`seojae_library_v2` 포함 여부)한 뒤 기기 내부(`Application Support/seojae_web/index.html`)에 자동 저장합니다.
   - 하단에 **「새 버전이 다운로드되었습니다. · 지금 적용」** 배너가 뜨며, 누르는 즉시 새 화면이 적용됩니다.
   - 파일 앱(`나의 iPad → 서재 → seojae_library.json`) 폴더는 깔끔하게 백업 파일만 남도록 분리되어 있습니다.
3. **워크플로 분리로 빌드 시간 절약**
   - `web/**` 파일 수정 시: **`deploy-pages.yml`만 몇 초 만에 실행** (느린 macOS `.ipa` 빌드 건너뜀)
   - `Sources/**`, `project.yml`, 앱 아이콘 수정 시: **`build-ipa.yml`만 실행** → 새 `.ipa`를 Feather로 덮어쓰기 설치

## 첫 1회 설치 방법
1. 이 ZIP의 압축을 풀고 `meme532/Seojaeapp` 저장소 내용을 교체 업로드합니다.
2. 이번에 **딱 한 번** 새로 빌드된 `Seojae-unsigned-ipa`를 Feather로 **기존 앱 위에 덮어쓰기 설치**합니다. (Bundle ID `com.seojae.novelwriter` 동일 → 기록 유지)
3. 이후부터는 `web/index.html`만 GitHub에 올려도 앱이 알아서 받아옵니다.
