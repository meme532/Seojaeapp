from pathlib import Path

path = Path('web/index.html')
html = path.read_text(encoding='utf-8')

def replace_once(src, old, new, label):
    count = src.count(old)
    assert count == 1, f"{label}: expected 1 match, found {count}"
    return src.replace(old, new, 1)

# 1. CSS for .auto-grow textareas
html = replace_once(
    html,
    """    .app-ver-badge {""",
    """    textarea.auto-grow {
      resize: none;
      overflow: hidden;
      min-height: 38px;
      line-height: 1.5;
      white-space: pre-wrap;
      word-break: keep-all;
      overflow-wrap: break-word;
      field-sizing: content;
      box-sizing: border-box;
    }
    .app-ver-badge {""",
    'auto_grow_css'
)

# 2. Convert long descriptive modal inputs to auto-growing textareas
replacements = [
    ('<input id="char-meta" type="text" placeholder="예: 29세 · 회중시계 수리공" />',
     '<textarea id="char-meta" rows="1" class="auto-grow" placeholder="예: 29세 · 회중시계 수리공"></textarea>', 'char_meta'),
    ('<input id="char-tagline" type="text" placeholder="이 인물을 가장 잘 보여주는 한 문장" />',
     '<textarea id="char-tagline" rows="1" class="auto-grow" placeholder="이 인물을 가장 잘 보여주는 한 문장"></textarea>', 'char_tagline'),
    ('<input id="char-traits" type="text" placeholder="예: 신중함, 관찰력, 고집스러움" />',
     '<textarea id="char-traits" rows="1" class="auto-grow" placeholder="예: 신중함, 관찰력, 고집스러움"></textarea>', 'char_traits'),
    ('<input id="plot-title" type="text" placeholder="예: 12시 정각에 멈춘 회중시계 발견" />',
     '<textarea id="plot-title" rows="1" class="auto-grow" placeholder="예: 12시 정각에 멈춘 회중시계 발견"></textarea>', 'plot_title'),
    ('<input id="idea-title-input" type="text" placeholder="예: 3화 엔딩 반전 대사" />',
     '<textarea id="idea-title-input" rows="1" class="auto-grow" placeholder="예: 3화 엔딩 반전 대사"></textarea>', 'idea_title'),
]
for old, new, label in replacements:
    html = replace_once(html, old, new, label)

# 3. Also auto-grow existing multi-line .auto-grow textareas on input & when modals open
auto_grow_js = """        document.addEventListener('input', (e) => {
          const t = e.target;
          if (t && t.classList && t.classList.contains('auto-grow')) {
            t.style.height = 'auto';
            if (t.scrollHeight > 0) t.style.height = Math.max(38, t.scrollHeight + 2) + 'px';
          }
        });
        function refreshAutoGrow(root) {
          (root || document).querySelectorAll('textarea.auto-grow').forEach(t => {
            if (t.offsetParent === null) return;
            t.style.height = 'auto';
            if (t.scrollHeight > 0) t.style.height = Math.max(38, t.scrollHeight + 2) + 'px';
          });
        }
        window.__seojaeRefreshAutoGrow = refreshAutoGrow;"""

html = replace_once(
    html,
    "          document.addEventListener('focusin', (e) => {",
    auto_grow_js + "\n          document.addEventListener('focusin', (e) => {",
    'auto_grow_js_hook'
)

# Refresh auto-grow when opening char/plot/idea modals
html = replace_once(
    html,
    "document.getElementById('char-modal').classList.remove('hidden');",
    "document.getElementById('char-modal').classList.remove('hidden');\n        setTimeout(() => window.__seojaeRefreshAutoGrow && window.__seojaeRefreshAutoGrow(document.getElementById('char-modal')), 30);",
    'refresh_char_modal'
)
html = replace_once(
    html,
    "document.getElementById('plot-modal').classList.remove('hidden');",
    "document.getElementById('plot-modal').classList.remove('hidden');\n        setTimeout(() => window.__seojaeRefreshAutoGrow && window.__seojaeRefreshAutoGrow(document.getElementById('plot-modal')), 30);",
    'refresh_plot_modal'
)
html = replace_once(
    html,
    "document.getElementById('idea-modal').classList.remove('hidden');",
    "document.getElementById('idea-modal').classList.remove('hidden');\n        setTimeout(() => window.__seojaeRefreshAutoGrow && window.__seojaeRefreshAutoGrow(document.getElementById('idea-modal')), 30);",
    'refresh_idea_modal'
)

# 4. Bump version badge to v33
html = replace_once(html, "const APP_WEB_VERSION = 'v32';", "const APP_WEB_VERSION = 'v33';", 'ver_const')
html = replace_once(html, '>v32</span>', '>v33</span>', 'ver_badge')

path.write_text(html, encoding='utf-8')
print("v33 patch applied: auto-growing modal inputs!")
