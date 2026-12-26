from pathlib import Path

path = Path('web/index.html')
html = path.read_text(encoding='utf-8')

def replace_once(src, old, new, label):
    count = src.count(old)
    assert count == 1, f"{label}: expected 1 match, found {count}"
    return src.replace(old, new, 1)

# 1. Disable iOS Safari/WKWebView auto-zoom on input focus
html = replace_once(
    html,
    '<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover" />',
    '<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no, viewport-fit=cover" />',
    'viewport_no_zoom'
)

# 2. Enforce 16px font-size on touch/mobile form controls & keep modals above keyboard via --vv-height
html = replace_once(
    html,
    '.modal-backdrop { position: fixed; inset: 0; background-color: var(--backdrop); z-index: 60; display: flex; align-items: center; justify-content: center; padding: 16px; }',
    """.modal-backdrop { position: fixed; inset: 0; background-color: var(--backdrop); z-index: 60; display: flex; align-items: center; justify-content: center; padding: 16px; }
    body.kb-open .modal-backdrop {
      top: var(--vv-top, 0px);
      bottom: auto;
      height: var(--vv-height, 100dvh);
      align-items: flex-start;
      padding-top: max(10px, env(safe-area-inset-top, 0px));
      padding-bottom: 10px;
    }
    body.kb-open .modal-card {
      max-height: calc(var(--vv-height, 100dvh) - 24px) !important;
    }
    @media (max-width: 820px), (pointer: coarse) {
      .field input[type="text"],
      .field input[type="number"],
      .field input[type="date"],
      .field input[type="password"],
      .field select,
      .field textarea,
      .search-input,
      .logline-input {
        font-size: 16px !important;
      }
    }""",
    'ios_modal_keyboard_css'
)

# 3. Bump visible web version to v31
html = replace_once(html, "const APP_WEB_VERSION = 'v30';", "const APP_WEB_VERSION = 'v31';", 'ver_const')
html = replace_once(html, '>v30</span>', '>v31</span>', 'ver_badge')

# 4. Track visualViewport height & scroll focused modal input into view above keyboard
kb_js = """bindIdeaAndTrEvents();
        (function setupIosModalKeyboardFix() {
          const vv = window.visualViewport;
          function syncViewport() {
            if (!vv) return;
            const h = vv.height;
            const offsetTop = vv.offsetTop || 0;
            const kbOpen = (window.innerHeight - h) > 120;
            document.documentElement.style.setProperty('--vv-height', Math.round(h) + 'px');
            document.documentElement.style.setProperty('--vv-top', Math.round(offsetTop) + 'px');
            document.body.classList.toggle('kb-open', kbOpen);
          }
          if (vv) {
            vv.addEventListener('resize', syncViewport);
            vv.addEventListener('scroll', syncViewport);
          }
          document.addEventListener('focusin', (e) => {
            const target = e.target;
            if (!target || !target.closest('.modal-body')) return;
            if (!/^(INPUT|TEXTAREA|SELECT)$/.test(target.tagName)) return;
            syncViewport();
            const scrollTarget = () => {
              try { target.scrollIntoView({ block: 'center', behavior: 'smooth' }); } catch (_) { target.scrollIntoView(); }
            };
            setTimeout(scrollTarget, 120);
            setTimeout(() => { syncViewport(); scrollTarget(); }, 340);
          });
          document.addEventListener('focusout', () => {
            setTimeout(() => {
              const active = document.activeElement;
              if (!active || !/^(INPUT|TEXTAREA|SELECT)$/.test(active.tagName)) {
                document.body.classList.remove('kb-open');
              }
            }, 150);
          });
        })();"""

html = replace_once(html, 'bindIdeaAndTrEvents();', kb_js, 'ios_modal_kb_js')

path.write_text(html, encoding='utf-8')
print("v31 patch applied: iOS modal auto-zoom disabled + keyboard scroll fix!")
