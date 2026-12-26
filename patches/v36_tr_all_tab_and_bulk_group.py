from pathlib import Path

path = Path('web/index.html')
html = path.read_text(encoding='utf-8')

def replace_once(src, old, new, label):
    count = src.count(old)
    assert count == 1, f"{label}: expected 1 match, found {count}"
    return src.replace(old, new, 1)

# 1. CSS for group badge on ALL tab & bulk move bar wrapping nicely on mobile
html = replace_once(
    html,
    """    .tr-list { display: flex; flex-direction: column; gap: 14px; }""",
    """    .tr-group-badge { display: inline-flex; align-items: center; padding: 1px 7px; border-radius: 999px; background-color: var(--accent-soft); color: var(--accent); font-size: 10.5px; font-weight: 600; white-space: nowrap; }
    .tr-bulk-actions { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }
    .tr-bulk-move-wrap { display: inline-flex; align-items: center; gap: 4px; }
    .tr-bulk-move-select { height: 30px; padding: 0 8px; border-radius: 8px; border: 1px solid var(--border); background-color: var(--bg-surface); color: var(--text-primary); font-size: 12px; max-width: 140px; }
    .tr-list { display: flex; flex-direction: column; gap: 14px; }""",
    'tr_v36_css'
)

# 2. Update bulk bar HTML with group move select + button & rename button label to 항목 선택
html = replace_once(
    html,
    """              <button id="btn-tr-select-mode" class="btn" style="padding:8px 11px;font-size:12px;">선택 삭제</button>""",
    """              <button id="btn-tr-select-mode" class="btn" style="padding:8px 11px;font-size:12px;">항목 선택</button>""",
    'tr_select_btn_label_html'
)

html = replace_once(
    html,
    """          <div id="tr-bulk-bar" class="bulk-bar hidden">
            <span id="tr-bulk-count" style="font-weight:600;color:var(--accent);">0개 선택됨</span>
            <div style="display:flex;gap:6px;">
              <button id="btn-tr-select-all" type="button" class="btn">전체 선택</button>
              <button id="btn-tr-unselect-all" type="button" class="btn">해제</button>
              <button id="btn-tr-delete-bulk" type="button" class="btn btn-danger-solid">선택 삭제</button>
            </div>
          </div>""",
    """          <div id="tr-bulk-bar" class="bulk-bar hidden" style="flex-wrap:wrap;gap:8px;">
            <span id="tr-bulk-count" style="font-weight:600;color:var(--accent);">0개 선택됨</span>
            <div class="tr-bulk-actions">
              <div class="tr-bulk-move-wrap">
                <select id="tr-bulk-move-select" class="tr-bulk-move-select" aria-label="이동할 그룹 선택"></select>
                <button id="btn-tr-move-bulk" type="button" class="btn btn-soft" style="padding:5px 10px;font-size:12px;">그룹 이동</button>
              </div>
              <button id="btn-tr-select-all" type="button" class="btn">전체 선택</button>
              <button id="btn-tr-unselect-all" type="button" class="btn">해제</button>
              <button id="btn-tr-delete-bulk" type="button" class="btn btn-danger-solid">선택 삭제</button>
            </div>
          </div>""",
    'tr_bulk_bar_html'
)

# 3. Allow activeTranscriptionPageId === 'ALL' in ensureTrPages()
html = replace_once(
    html,
    """        if (!lib.transcriptionPages.some(p => p.id === lib.activeTranscriptionPageId)) {
          lib.activeTranscriptionPageId = lib.transcriptionPages[0].id;
        }""",
    """        if (lib.activeTranscriptionPageId !== 'ALL' && !lib.transcriptionPages.some(p => p.id === lib.activeTranscriptionPageId)) {
          lib.activeTranscriptionPageId = 'ALL';
        }""",
    'ensure_tr_pages_allow_all'
)

# 4. Prepend 전체 tab in renderTrPagesBar() & sync bulk move dropdown
html = replace_once(
    html,
    """        tabsEl.innerHTML = pages.map(p => {
          const count = notes.filter(n => n.pageId === p.id).length;
          const active = p.id === lib.activeTranscriptionPageId;
          return `<button type="button" class="tr-page-pill ${active ? 'active' : ''}" data-tr-switch-page="${p.id}"><span>${escapeHtml(p.title || '이름 없음')}</span><span class="tr-page-count">${count}</span></button>`;
        }).join('');""",
    """        const allActive = lib.activeTranscriptionPageId === 'ALL';
        const allTabHtml = `<button type="button" class="tr-page-pill ${allActive ? 'active' : ''}" data-tr-switch-page="ALL"><span>전체</span><span class="tr-page-count">${notes.length}</span></button>`;
        tabsEl.innerHTML = allTabHtml + pages.map(p => {
          const count = notes.filter(n => n.pageId === p.id).length;
          const active = p.id === lib.activeTranscriptionPageId;
          return `<button type="button" class="tr-page-pill ${active ? 'active' : ''}" data-tr-switch-page="${p.id}"><span>${escapeHtml(p.title || '이름 없음')}</span><span class="tr-page-count">${count}</span></button>`;
        }).join('');
        const moveSel = document.getElementById('tr-bulk-move-select');
        if (moveSel) {
          const prev = moveSel.value;
          moveSel.innerHTML = pages.map(p => `<option value="${p.id}">${escapeHtml(p.title || '이름 없음')}</option>`).join('');
          if (pages.some(p => p.id === prev)) moveSel.value = prev;
          else if (lib.activeTranscriptionPageId !== 'ALL') moveSel.value = lib.activeTranscriptionPageId;
        }""",
    'render_tr_pages_all_tab'
)

# 5. Update getFilteredTranscriptions() to return all notes when active tab is 'ALL'
html = replace_once(
    html,
    """        const list = ensureTrArray().filter(n => n.pageId === lib.activeTranscriptionPageId);""",
    """        const list = lib.activeTranscriptionPageId === 'ALL'
          ? ensureTrArray()
          : ensureTrArray().filter(n => n.pageId === lib.activeTranscriptionPageId);""",
    'filter_tr_all_tab'
)

# 6. Update renderTranscriptions() count label, button label, and group badge on ALL tab
html = replace_once(
    html,
    """        const pageTotal = ensureTrArray().filter(n => n.pageId === lib.activeTranscriptionPageId).length;
        const filtered = getFilteredTranscriptions();
        const trBulk = bulk.transcriptions;
        document.getElementById('tr-count-label').textContent = `이 페이지 ${pageTotal}개` + (trSearchQuery.trim() ? ` (검색 ${filtered.length}개)` : '');
        document.getElementById('tr-bulk-bar').classList.toggle('hidden', !trBulk.active);
        document.getElementById('btn-tr-select-mode').textContent = trBulk.active ? '완료' : '선택 삭제';""",
    """        const isAll = lib.activeTranscriptionPageId === 'ALL';
        const pages = ensureTrPages();
        const pageMap = Object.fromEntries(pages.map(p => [p.id, p.title || '이름 없음']));
        const pageTotal = isAll
          ? ensureTrArray().length
          : ensureTrArray().filter(n => n.pageId === lib.activeTranscriptionPageId).length;
        const filtered = getFilteredTranscriptions();
        const trBulk = bulk.transcriptions;
        document.getElementById('tr-count-label').textContent = (isAll ? `전체 ${pageTotal}개` : `이 그룹 ${pageTotal}개`) + (trSearchQuery.trim() ? ` (검색 ${filtered.length}개)` : '');
        document.getElementById('tr-bulk-bar').classList.toggle('hidden', !trBulk.active);
        document.getElementById('btn-tr-select-mode').textContent = trBulk.active ? '완료' : '항목 선택';""",
    'render_tr_count_and_btn'
)

html = replace_once(
    html,
    """                  <span>${escapeHtml(item.date || '')}</span>
                  ${(workLabel || pageLabel) ? `<span style="opacity:0.45;">·</span>` : ''}""",
    """                  ${isAll ? `<span class="tr-group-badge">${escapeHtml(pageMap[item.pageId] || '기본 노트')}</span>` : ''}
                  <span>${escapeHtml(item.date || '')}</span>
                  ${(workLabel || pageLabel) ? `<span style="opacity:0.45;">·</span>` : ''}""",
    'render_tr_group_badge'
)

# 7. Default new note page to first group when on ALL tab
html = replace_once(
    html,
    """          sel.value = item ? (item.pageId || lib.activeTranscriptionPageId) : lib.activeTranscriptionPageId;""",
    """          const defaultPageId = lib.activeTranscriptionPageId === 'ALL' ? pages[0].id : lib.activeTranscriptionPageId;
          sel.value = item ? (item.pageId || defaultPageId) : defaultPageId;""",
    'open_tr_modal_default_page'
)

html = replace_once(
    html,
    """          const pageId = (selEl && selEl.value) ? selEl.value : lib.activeTranscriptionPageId;""",
    """          const fallbackPid = lib.activeTranscriptionPageId === 'ALL' ? ensureTrPages()[0].id : lib.activeTranscriptionPageId;
          const pageId = (selEl && selEl.value) ? selEl.value : fallbackPid;""",
    'save_tr_fallback_page'
)

html = replace_once(
    html,
    """          lib.activeTranscriptionPageId = pageId;""",
    """          if (lib.activeTranscriptionPageId !== 'ALL') lib.activeTranscriptionPageId = pageId;""",
    'save_tr_keep_all_tab'
)

# 8. Guard "페이지 관리" button when on ALL tab & add bulk group move handler
html = replace_once(
    html,
    """        document.getElementById('btn-tr-edit-page').addEventListener('click', () => {
          ensureTrPages();
          openTrPageModal(lib.activeTranscriptionPageId);
        });""",
    """        document.getElementById('btn-tr-edit-page').addEventListener('click', () => {
          ensureTrPages();
          if (lib.activeTranscriptionPageId === 'ALL') {
            showToast('관리할 그룹(페이지) 탭을 먼저 선택해주세요');
            return;
          }
          openTrPageModal(lib.activeTranscriptionPageId);
        });""",
    'guard_edit_page_on_all'
)

html = replace_once(
    html,
    """        document.getElementById('btn-tr-delete-bulk').addEventListener('click', () => {""",
    """        document.getElementById('btn-tr-move-bulk').addEventListener('click', () => {
          const count = bulk.transcriptions.ids.size;
          if (!count) { showToast('이동할 문장을 먼저 선택해주세요'); return; }
          const moveSel = document.getElementById('tr-bulk-move-select');
          const targetId = moveSel ? moveSel.value : '';
          const pages = ensureTrPages();
          const targetPage = pages.find(p => p.id === targetId);
          if (!targetPage) return;
          ensureTrArray().forEach(n => {
            if (bulk.transcriptions.ids.has(n.id)) {
              n.pageId = targetId;
              n.updatedAt = Date.now();
            }
          });
          bulk.transcriptions.ids.clear();
          bulk.transcriptions.active = false;
          persistState(true);
          renderTranscriptions();
          showToast(`${count}개 문장을 '${targetPage.title}' 그룹으로 이동했습니다`);
        });
        document.getElementById('btn-tr-delete-bulk').addEventListener('click', () => {""",
    'bind_tr_bulk_move'
)

# 9. Bump version badge to v36
html = replace_once(html, "const APP_WEB_VERSION = 'v35';", "const APP_WEB_VERSION = 'v36';", 'ver_const')
html = replace_once(html, '>v35</span>', '>v36</span>', 'ver_badge')

path.write_text(html, encoding='utf-8')
print("v36 patch applied: ALL tab + bulk group assignment!")
