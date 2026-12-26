from pathlib import Path

path = Path('web/index.html')
html = path.read_text(encoding='utf-8')

def replace_once(src, old, new, label):
    count = src.count(old)
    assert count == 1, f"{label}: expected 1 match, found {count}"
    return src.replace(old, new, 1)

# Pin nav-tabs to exact center using 3-column grid on desktop/iPad
html = replace_once(
    html,
    """      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      z-index: 30;
    }
    .topbar-left { display: flex; align-items: center; gap: 8px; min-width: 0; }""",
    """      display: grid;
      grid-template-columns: minmax(0, 1fr) auto minmax(0, 1fr);
      align-items: center;
      gap: 8px;
      z-index: 30;
    }
    .topbar-left { display: flex; align-items: center; gap: 8px; min-width: 0; justify-self: start; max-width: 100%; overflow: hidden; }""",
    'topbar_grid'
)

html = replace_once(
    html,
    """    .brand-sub { font-size: 11px; color: var(--text-muted); white-space: nowrap; }""",
    """    .brand-sub { font-size: 11px; color: var(--text-muted); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }""",
    'brand_sub_ellipsis'
)

html = replace_once(
    html,
    """    .topbar-right { display: flex; align-items: center; gap: 6px; flex-shrink: 0; }""",
    """    .topbar-right { display: flex; align-items: center; gap: 6px; flex-shrink: 0; justify-self: end; }""",
    'topbar_right_end'
)

# Keep flex-wrap layout on mobile (<= 680px)
html = replace_once(
    html,
    """      .topbar {
        flex-wrap: wrap;""",
    """      .topbar {
        display: flex;
        justify-content: space-between;
        flex-wrap: wrap;""",
    'mobile_topbar_flex'
)

path.write_text(html, encoding='utf-8')
print("v29 patch applied: topbar nav-tabs pinned!")
