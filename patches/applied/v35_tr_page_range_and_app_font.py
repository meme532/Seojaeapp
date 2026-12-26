from pathlib import Path

path = Path('web/index.html')
html = path.read_text(encoding='utf-8')

def replace_once(src, old, new, label):
    count = src.count(old)
    assert count == 1, f"{label}: expected 1 match, found {count}"
    return src.replace(old, new, 1)

# 1. Fix tr-page-input so users can enter ranges like 102-104 or 102-104p or 102, 105
html = replace_once(
    html,
    """<input id="tr-page-input" type="text" inputmode="numeric" placeholder="예: 42" />""",
    """<input id="tr-page-input" type="text" inputmode="text" placeholder="예: 42 또는 102-104" />""",
    'tr_page_input_text'
)

# Widen page input column slightly for ranges
html = replace_once(
    html,
    """    .tr-form-row { display: grid; grid-template-columns: 1fr 120px; gap: 10px; }""",
    """    .tr-form-row { display: grid; grid-template-columns: 1fr 142px; gap: 10px; }""",
    'tr_form_row_desktop'
)
html = replace_once(
    html,
    """      .tr-form-row { grid-template-columns: 1fr 96px; }""",
    """      .tr-form-row { grid-template-columns: 1fr 124px; }""",
    'tr_form_row_mobile'
)

# Smart page label display (avoid double "p. 102-104p")
html = replace_once(
    html,
    """                  ${pageLabel ? `<span>p. ${escapeHtml(pageLabel)}</span>` : ''}""",
    """                  ${pageLabel ? `<span>${escapeHtml(/(^p\\.?\\s*|p\\.?$|쪽$)/i.test(pageLabel) ? pageLabel : 'p. ' + pageLabel)}</span>` : ''}""",
    'tr_page_label_smart'
)

# 2. App-wide font CSS variables
html = replace_once(
    html,
    """      font-family: 'Noto Sans KR', 'Apple SD Gothic Neo', 'Malgun Gothic', system-ui, -apple-system, sans-serif;""",
    """      font-family: var(--app-font, 'Noto Sans KR', 'Apple SD Gothic Neo', 'Malgun Gothic', system-ui, -apple-system, sans-serif);""",
    'body_app_font_var'
)
html = replace_once(
    html,
    """    .font-serif { font-family: 'Gowun Batang', 'Noto Serif KR', 'AppleMyungjo', Georgia, serif; }""",
    """    .font-serif { font-family: var(--app-serif-font, 'Gowun Batang', 'Noto Serif KR', 'AppleMyungjo', Georgia, serif); }""",
    'serif_app_font_var'
)

# 3. Add "앱 전체에 같은 글꼴 적용" toggle inside #type-popover
html = replace_once(
    html,
    """          </div>
        </div>
        <div class="pop-divider">
          <div>
            <div class="slider-label"><span>글자 크기</span><strong id="val-font-size">17px</strong></div>""",
    """          </div>
          <label class="toggle-row" style="margin-top:8px;">
            <span>앱 전체에 같은 글꼴 적용</span>
            <input id="toggle-app-font" type="checkbox" />
          </label>
        </div>
        <div class="pop-divider">
          <div>
            <div class="slider-label"><span>글자 크기</span><strong id="val-font-size">17px</strong></div>""",
    'type_popover_app_font_toggle'
)

# 4. Apply --app-font & --app-serif-font in applyTypographySettings()
html = replace_once(
    html,
    """        root.setProperty('--editor-font', s.fontFamily);""",
    """        root.setProperty('--editor-font', s.fontFamily);
        if (s.applyFontToApp) {
          root.setProperty('--app-font', s.fontFamily);
          root.setProperty('--app-serif-font', s.fontFamily);
        } else {
          root.removeProperty('--app-font');
          root.removeProperty('--app-serif-font');
        }
        const appFontToggle = document.getElementById('toggle-app-font');
        if (appFontToggle) appFontToggle.checked = !!s.applyFontToApp;""",
    'apply_app_font_js'
)

# 5. Bind toggle-app-font listener right after toggle-indent
html = replace_once(
    html,
    """        document.getElementById('toggle-indent').addEventListener('change', e => {""",
    """        document.getElementById('toggle-app-font').addEventListener('change', e => {
          lib.settings.applyFontToApp = e.target.checked;
          applyTypographySettings();
          persistState(true, false);
        });
        document.getElementById('toggle-indent').addEventListener('change', e => {""",
    'bind_toggle_app_font'
)

# 6. Bump version badge to v35
html = replace_once(html, "const APP_WEB_VERSION = 'v34';", "const APP_WEB_VERSION = 'v35';", 'ver_const')
html = replace_once(html, '>v34</span>', '>v35</span>', 'ver_badge')

path.write_text(html, encoding='utf-8')
print("v35 patch applied: tr page ranges + app-wide font toggle!")
