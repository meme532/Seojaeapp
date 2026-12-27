from pathlib import Path

path = Path('web/index.html')
html = path.read_text(encoding='utf-8')

def replace_once(src, old, new, label):
    count = src.count(old)
    assert count == 1, f"{label}: expected 1 match, found {count}"
    return src.replace(old, new, 1)

# 1. Increase bottom padding for native status bar clearance when typing
html = replace_once(
    html,
    """    body.native-statusbar-active .manuscript-scroll { padding-bottom: 76px; }""",
    """    body.native-statusbar-active .manuscript-scroll { padding-bottom: 148px; }""",
    'native_statusbar_bottom_pad'
)

# 2. Keep short modals centered above keyboard instead of pinned/clipped at top
html = replace_once(
    html,
    """    body.kb-open .modal-backdrop {
      top: var(--vv-top, 0px);
      bottom: auto;
      height: var(--vv-height, 100dvh);
      align-items: flex-start;
      padding-top: max(10px, env(safe-area-inset-top, 0px));
      padding-bottom: 10px;
    }""",
    """    body.kb-open .modal-backdrop {
      top: var(--vv-top, 0px);
      bottom: auto;
      height: var(--vv-height, 100dvh);
      align-items: center;
      padding-top: max(10px, env(safe-area-inset-top, 0px));
      padding-bottom: 10px;
    }""",
    'kb_modal_center'
)

# 3. Replace aggressive scrollIntoView({block:'center'}) with minimal .modal-body scroll ONLY when clipped
html = replace_once(
    html,
    """          document.addEventListener('focusin', (e) => {
            const target = e.target;
            if (!target || !target.closest('.modal-body')) return;
            if (!/^(INPUT|TEXTAREA|SELECT)$/.test(target.tagName)) return;
            syncViewport();
            const scrollTarget = () => {
              try { target.scrollIntoView({ block: 'center', behavior: 'smooth' }); } catch (_) { target.scrollIntoView(); }
            };
            setTimeout(scrollTarget, 120);
            setTimeout(() => { syncViewport(); scrollTarget(); }, 340);
          });""",
    """          function revealInModalBody(target) {
            const modalBody = target && target.closest('.modal-body');
            if (!modalBody) return;
            const bodyRect = modalBody.getBoundingClientRect();
            const tRect = target.getBoundingClientRect();
            const pad = 16;
            if (tRect.bottom > bodyRect.bottom - pad) {
              modalBody.scrollTop += (tRect.bottom - (bodyRect.bottom - pad));
            } else if (tRect.top < bodyRect.top + pad) {
              modalBody.scrollTop -= ((bodyRect.top + pad) - tRect.top);
            }
          }
          document.addEventListener('focusin', (e) => {
            const target = e.target;
            if (!target || !target.closest('.modal-body')) return;
            if (!/^(INPUT|TEXTAREA|SELECT)$/.test(target.tagName)) return;
            syncViewport();
            setTimeout(() => { syncViewport(); revealInModalBody(target); }, 160);
            setTimeout(() => { syncViewport(); revealInModalBody(target); }, 380);
          });

          // Keep hardware/software keyboard caret inside visible .manuscript-scroll above bottom bar
          function keepEditorCaretVisible() {
            const editor = document.getElementById('manuscript-editor');
            const scroller = document.querySelector('.manuscript-scroll');
            if (!editor || !scroller) return;
            const sel = window.getSelection();
            if (!sel || sel.rangeCount === 0) return;
            const range = sel.getRangeAt(0);
            if (!editor.contains(range.startContainer)) return;

            let rect = null;
            const rects = range.getClientRects();
            if (rects && rects.length > 0) {
              rect = rects[rects.length - 1];
            } else {
              const r = range.cloneRange();
              r.collapse(true);
              const marker = document.createElement('span');
              marker.appendChild(document.createTextNode('\\u200b'));
              r.insertNode(marker);
              rect = marker.getBoundingClientRect();
              const parent = marker.parentNode;
              if (parent) {
                parent.removeChild(marker);
                parent.normalize();
              }
            }
            if (!rect || (rect.top === 0 && rect.bottom === 0)) return;

            const sRect = scroller.getBoundingClientRect();
            const statusReserve = document.body.classList.contains('native-statusbar-active') ? 96 : 64;
            const visibleBottom = sRect.bottom - statusReserve;
            const visibleTop = sRect.top + 24;

            if (rect.bottom > visibleBottom) {
              scroller.scrollTop += (rect.bottom - visibleBottom);
            } else if (rect.top < visibleTop) {
              scroller.scrollTop -= (visibleTop - rect.top);
            }
          }
          let caretRaf = null;
          function scheduleKeepCaret() {
            if (caretRaf) cancelAnimationFrame(caretRaf);
            caretRaf = requestAnimationFrame(() => {
              caretRaf = null;
              keepEditorCaretVisible();
            });
          }
          const edEl = document.getElementById('manuscript-editor');
          if (edEl) {
            edEl.addEventListener('input', scheduleKeepCaret);
            edEl.addEventListener('compositionend', scheduleKeepCaret);
            edEl.addEventListener('keyup', (e) => {
              if (['Enter', 'ArrowDown', 'ArrowUp', 'ArrowLeft', 'ArrowRight', 'Backspace', 'PageDown', 'PageUp', 'End', 'Home'].includes(e.key)) {
                scheduleKeepCaret();
              }
            });
          }""",
    'minimal_modal_scroll_and_caret_keep'
)

# 4. Bump version badge to v38
html = replace_once(html, "const APP_WEB_VERSION = 'v37';", "const APP_WEB_VERSION = 'v38';", 'ver_const')
html = replace_once(html, '>v37</span>', '>v38</span>', 'ver_badge')

path.write_text(html, encoding='utf-8')
print("v38 patch applied: caret keep-visible + minimal modal scroll!")
