from pathlib import Path

path = Path('web/index.html')
html = path.read_text(encoding='utf-8')

def replace_once(src, old, new, label):
    count = src.count(old)
    assert count == 1, f"{label}: expected 1 match, found {count}"
    return src.replace(old, new, 1)

# 1. Fix flex-basis: 0% collapsing textarea height in column layout + add native field-sizing: content
html = replace_once(
    html,
    """.logline-bar { flex-direction: column; align-items: stretch; gap: 6px; padding: 12px 14px; }
      .logline-label { padding-top: 0; }""",
    """.logline-bar { flex-direction: column; align-items: stretch; gap: 6px; padding: 12px 14px; }
      .logline-label { padding-top: 0; }
      .logline-input { flex: 0 0 auto; width: 100%; height: auto; min-height: 28px; }""",
    'mobile_logline_flex_none'
)

html = replace_once(
    html,
    """    .logline-input { flex: 1; min-width: 0; width: 100%; background: transparent; border: none; border-bottom: 1px solid transparent; outline: none; font-size: 14px; line-height: 1.55; padding: 2px 0; resize: none; overflow: hidden; white-space: pre-wrap; word-break: keep-all; overflow-wrap: break-word; min-height: 24px; color: var(--text-primary); display: block; }""",
    """    .logline-input { flex: 1 1 auto; min-width: 0; width: 100%; background: transparent; border: none; border-bottom: 1px solid transparent; outline: none; font-size: 14px; line-height: 1.55; padding: 2px 0; resize: none; overflow: hidden; white-space: pre-wrap; word-break: keep-all; overflow-wrap: break-word; min-height: 28px; color: var(--text-primary); display: block; field-sizing: content; box-sizing: border-box; }""",
    'logline_field_sizing'
)

# 2. Only resize when visible (scrollHeight > 0), plus account for padding
html = replace_once(
    html,
    """      function autoResizeLogline() {
        const el = document.getElementById('story-logline-input');
        if (!el) return;
        el.style.height = 'auto';
        el.style.height = Math.max(24, el.scrollHeight) + 'px';
      }""",
    """      function autoResizeLogline() {
        const el = document.getElementById('story-logline-input');
        if (!el) return;
        if (el.offsetParent === null) return;
        el.style.height = 'auto';
        const sh = el.scrollHeight;
        if (sh > 0) el.style.height = Math.max(28, sh + 2) + 'px';
      }""",
    'auto_resize_guard_hidden'
)

# 3. Also run autoResizeLogline slightly after tab switch so WKWebView finishes layout
html = replace_once(
    html,
    """        if (tab === 'plot') { renderPlot(); requestAnimationFrame(autoResizeLogline); }""",
    """        if (tab === 'plot') { renderPlot(); requestAnimationFrame(autoResizeLogline); setTimeout(autoResizeLogline, 60); }""",
    'switch_tab_plot_resize_delay'
)

# 4. Bump version badge to v32
html = replace_once(html, "const APP_WEB_VERSION = 'v31';", "const APP_WEB_VERSION = 'v32';", 'ver_const')
html = replace_once(html, '>v31</span>', '>v32</span>', 'ver_badge')

path.write_text(html, encoding='utf-8')
print("v32 patch applied: logline textarea height fixed!")
