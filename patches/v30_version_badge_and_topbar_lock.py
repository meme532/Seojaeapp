from pathlib import Path

path = Path('web/index.html')
html = path.read_text(encoding='utf-8')

def replace_once(src, old, new, label):
    count = src.count(old)
    assert count == 1, f"{label}: expected 1 match, found {count}"
    return src.replace(old, new, 1)

# 1. Harden .topbar-left / .brand-btn / #save-status against WKWebView width jitter
html = replace_once(
    html,
    """    .topbar-left { display: flex; align-items: center; gap: 8px; min-width: 0; justify-self: start; max-width: 100%; overflow: hidden; }""",
    """    .topbar-left { display: flex; align-items: center; gap: 8px; min-width: 0; width: 100%; justify-self: start; max-width: 100%; overflow: hidden; }""",
    'topbar_left_width'
)

html = replace_once(
    html,
    """    .brand-sub { font-size: 11px; color: var(--text-muted); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }""",
    """    .brand-sub { display: block; font-size: 11px; color: var(--text-muted); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 100%; }
    .app-ver-badge { display: inline-flex; align-items: center; font-size: 10px; font-weight: 600; color: var(--text-muted); background-color: var(--bg-panel); border: 1px solid var(--border); border-radius: 6px; padding: 1px 5px; line-height: 1.3; flex-shrink: 0; font-variant-numeric: tabular-nums; }""",
    'brand_sub_and_ver_badge_css'
)

# 2. Prevent brand-btn inner flex text container from pushing grid column
html = replace_once(
    html,
    """          <span style="min-width:0;display:flex;flex-direction:column;">
            <span id="project-title-display" class="brand-title font-serif">안개 낀 항구의 시계공</span>
            <span id="save-status" class="brand-sub hide-xs">자동 저장됨</span>
          </span>""",
    """          <span style="min-width:0;display:flex;flex-direction:column;overflow:hidden;">
            <span style="display:flex;align-items:center;gap:5px;min-width:0;">
              <span id="project-title-display" class="brand-title font-serif">안개 낀 항구의 시계공</span>
              <span id="app-web-version" class="app-ver-badge" title="현재 웹 버전">v30</span>
            </span>
            <span id="save-status" class="brand-sub hide-xs">자동 저장됨</span>
          </span>""",
    'topbar_version_badge'
)

# 3. Ensure mobile topbar-left doesn't keep width: 100%
html = replace_once(
    html,
    """      .topbar-left { flex: 1 1 auto; min-width: 0; gap: 4px; }""",
    """      .topbar-left { flex: 1 1 auto; width: auto; min-width: 0; gap: 4px; }""",
    'mobile_topbar_left_width'
)

# 4. Also add a version constant in JS
html = replace_once(
    html,
    """      const LIB_STORAGE_KEY = 'seojae_library_v2';""",
    """      const APP_WEB_VERSION = 'v30';
      const LIB_STORAGE_KEY = 'seojae_library_v2';""",
    'js_version_const'
)

path.write_text(html, encoding='utf-8')
print("v30 patch applied: version badge v30 + topbar jitter hardened!")
