# 서재 (초고속 XcodeGen + 순수 SwiftUI IPA 빌드)

Node.js·npm·Capacitor를 모두 제거하고, 첨부하신 `kakuyomu-reader-ipa.zip`과 동일한 **`XcodeGen + SwiftUI + WKWebView`** 구조로 재구성했습니다.

## 장점
- **훨씬 빠른 빌드** (npm/Capacitor/CocoaPods 생략)
- **커스텀 앱 아이콘 100% 반영** (`Sources/Assets.xcassets/AppIcon.appiconset/AppIcon-1024.png`)
- **오프라인 100% 작동** (`web/index.html` 앱 내장)
- **아이패드 `파일` 앱 실시간 자동 저장** (`나의 iPad → 서재 → seojae_library.json`)
- **PDF 내보내기 네이티브 인쇄 시트 연동** (새 화마다 무조건 다음 페이지 시작)
- **순차 플롯 (`1 → 2 → 3 → 4…`)** + 사건별 기/승/전/결 선택
- **GitHub Pages 자동 배포** (`deploy-pages.yml` → `web/` 폴더)

## 주의사항
기존 Capacitor 파일(`package.json`, `capacitor.config.json`, `www/`)이 남아 있는 저장소에 그대로 섞어 쓰지 마시고, **새 저장소**를 만들어 올리시거나 기존 파일을 비운 뒤 이 압축 파일 내용을 올려주세요!
*(Bundle ID는 기존과 동일한 `com.seojae.novelwriter`라 Feather로 덮어쓰기 설치해도 됩니다.)*
