# 서재 v5 — PDF 내보내기(회차별 페이지 분리) · 순차 플롯 · GitHub Pages

## 이번 업데이트 내용
1. **PDF 내보내기 (`PDF` 버튼 / 플롯 탭 `플롯 PDF`):** 전체 화수, 화수 선택(체크박스), 플롯만 내보내기 지원. **새 화는 무조건 다음 페이지 첫머리**(`page-break-before: always`)에서 시작됩니다.
2. **순차 플롯 (`1 → 2 → 3 → 4…`):** 사건을 순서대로 나열하고, 각 사건 카드 안에서 **기/승/전/결을 바로 선택**하고 `↑`/`↓`로 순서를 바꿀 수 있습니다.
3. **Netlify → GitHub Pages 전환:** `.github/workflows/deploy-pages.yml` 추가.

## GitHub Pages 설정 방법 (딱 1번)
1. 저장소의 **`Settings` → `Pages`** 메뉴로 이동
2. **`Build and deployment` → `Source`**를 **`GitHub Actions`**로 선택
3. `.github/workflows/deploy-pages.yml` 파일을 추가하고 저장하면, **`https://<GitHub아이디>.github.io/<저장소이름>/`** 주소로 웹 버전이 자동 배포됩니다.
   *(참고: 아이패드 IPA는 기존처럼 `www/index.html`을 앱 안에 내장해 **오프라인에서도 작동**하도록 유지되어 있습니다.)*
