# 서재 (Seojae) — Colab 업로드 + Feather 소스 자동 배포 (v7)

## Feather 소스 주소 (한 번만 등록)
```
https://meme532.github.io/Seojaeapp/source.json
```
- **참고**: GitHub 저장소(`meme532/Seojaeapp`)가 **Public**이어야 Feather가 Release `.ipa`를 바로 내려받을 수 있습니다.
- 새 `.ipa` 빌드가 끝나면 `build-ipa.yml`이 자동으로 GitHub Release 생성 + `web/source.json` 갱신 → `deploy-pages.yml`이 GitHub Pages에 반영합니다.
- Feather에서 **소스 새로고침 → 서재 업데이트**만 누르면 끝납니다. (`com.seojae.novelwriter` 동일 → 기록 보존)
