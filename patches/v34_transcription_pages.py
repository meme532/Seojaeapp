from pathlib import Path

path = Path('web/index.html')
html = path.read_text(encoding='utf-8')

def replace_once(src, old, new, label):
    count = src.count(old)
    assert count == 1, f"{label}: expected 1 match, found {count}"
    return src.replace(old, new, 1)

# 1. CSS for transcription page tabs bar
html = replace_once(
    html,
    """    .tr-list { display: flex; flex-direction: column; gap: 14px; }""",
    """    .tr-pages-bar { display: flex; align-items: center; gap: 6px; overflow-x: auto; -webkit-overflow-scrolling: touch; padding: 2px 0 8px; margin-bottom: 6px; scrollbar-width: none; }
    .tr-pages-bar::-webkit-scrollbar { display: none; }
    .tr-page-pill { display: inline-flex; align-items: center; gap: 5px; padding: 6px 12px; border-radius: 999px; border: 1px solid var(--border); background-color: var(--bg-surface); color: var(--text-secondary); font-size: 12.5px; font-weight: 500; white-space: nowrap; flex-shrink: 0; cursor: pointer; transition: background-color 0.15s, border-color 0.15s, color 0.15s; }
    .tr-page-pill:hover { border-color: var(--accent); color: var(--text-primary); }
    .tr-page-pill.active { background-color: var(--accent); border-color: var(--accent); color: #FFFFFF; font-weight: 600; }
    .tr-page-count { font-size: 10.5px; opacity: 0.78; font-variant-numeric: tabular-nums; }
    .tr-page-add { border-style: dashed; color: var(--accent); }
    .tr-page-manage { display: inline-flex; align-items: center; gap: 4px; margin-left: auto; flex-shrink: 0; }
    .tr-list { display: flex; flex-direction: column; gap: 14px; }""",
    'tr_pages_css'
)

# 2. HTML: add page tabs strip in #view-transcription
html = replace_once(
    html,
    """          <div class="filter-bar">
            <div style="font-size:12.5px;color:var(--text-muted);" id="tr-count-label">총 0개</div>""",
    """          <div class="tr-pages-bar" id="tr-pages-bar">
            <div id="tr-page-tabs" style="display:flex;align-items:center;gap:6px;"></div>
            <button id="btn-tr-new-page" type="button" class="tr-page-pill tr-page-add">+ 새 페이지</button>
            <div class="tr-page-manage">
              <button id="btn-tr-edit-page" type="button" class="btn" style="padding:5px 9px;font-size:11.5px;">페이지 관리</button>
            </div>
          </div>
          <div class="filter-bar">
            <div style="font-size:12.5px;color:var(--text-muted);" id="tr-count-label">총 0개</div>""",
    'tr_pages_bar_html'
)

# 3. HTML: add page selector inside #tr-modal
html = replace_once(
    html,
    """        <div class="field">
          <label for="tr-date-input">날짜</label>
          <input id="tr-date-input" type="date" />
        </div>""",
    """        <div class="tr-form-row" style="grid-template-columns:1fr 1fr;">
          <div class="field">
            <label for="tr-page-select">필사노트 페이지</label>
            <select id="tr-page-select"></select>
          </div>
          <div class="field">
            <label for="tr-date-input">날짜</label>
            <input id="tr-date-input" type="date" />
          </div>
        </div>""",
    'tr_modal_page_select'
)

# 4. HTML: add #tr-page-modal for creating/renaming/deleting pages (no window.prompt!)
html = replace_once(
    html,
    """  <!-- TOAST -->""",
    """  <!-- ==================== TRANSCRIPTION PAGE MODAL ==================== -->
  <div id="tr-page-modal" class="modal-backdrop hidden">
    <div class="modal-card sm">
      <div class="modal-head">
        <h3 id="tr-page-modal-title" class="font-serif">새 필사노트 페이지</h3>
        <button id="btn-close-tr-page-modal" class="btn btn-icon" style="border:none;background:transparent;"><span class="ico" data-icon="x"></span></button>
      </div>
      <div class="modal-body">
        <input type="hidden" id="tr-page-edit-id" />
        <div class="field">
          <label for="tr-page-title-input">페이지 이름</label>
          <input id="tr-page-title-input" type="text" placeholder="예: 소설 문장, 시·산문, 2026 독서노트" />
        </div>
      </div>
      <div class="modal-foot" style="justify-content:space-between;">
        <button id="btn-delete-tr-page" type="button" class="btn btn-danger hidden">페이지 삭제</button>
        <div style="display:flex;gap:8px;margin-left:auto;">
          <button id="btn-cancel-tr-page" type="button" class="btn">취소</button>
          <button id="btn-save-tr-page" type="button" class="btn btn-accent">저장</button>
        </div>
      </div>
    </div>
  </div>

  <!-- TOAST -->""",
    'tr_page_modal_html'
)

# 5. JS: normalize transcriptionPages / activeTranscriptionPageId in default library & normalizeImportedData
html = replace_once(
    html,
    """          transcriptionNotes: [],""",
    """          transcriptionPages: [{ id: 'trp_default', title: '기본 노트', createdAt: Date.now() }],
          activeTranscriptionPageId: 'trp_default',
          transcriptionNotes: [],""",
    'default_lib_tr_pages'
)

html = replace_once(
    html,
    """            transcriptionNotes: Array.isArray(raw.transcriptionNotes) ? raw.transcriptionNotes : [],""",
    """            transcriptionPages: Array.isArray(raw.transcriptionPages) && raw.transcriptionPages.length > 0 ? raw.transcriptionPages : [{ id: 'trp_default', title: '기본 노트', createdAt: Date.now() }],
            activeTranscriptionPageId: raw.activeTranscriptionPageId || 'trp_default',
            transcriptionNotes: Array.isArray(raw.transcriptionNotes) ? raw.transcriptionNotes : [],""",
    'normalize_tr_pages'
)

# 6. JS: add ensureTrPages, renderTrPages, openTrPageModal, and scope filtering/rendering/saving to active page
html = replace_once(
    html,
    """      function getFilteredTranscriptions() {
        const list = ensureTrArray();
        const q = trSearchQuery.trim().toLowerCase();
        const sorted = [...list].sort((a, b) => {""",
    """      function ensureTrPages() {
        if (!Array.isArray(lib.transcriptionPages) || lib.transcriptionPages.length === 0) {
          lib.transcriptionPages = [{ id: 'trp_default', title: '기본 노트', createdAt: Date.now() }];
        }
        if (!lib.transcriptionPages.some(p => p.id === lib.activeTranscriptionPageId)) {
          lib.activeTranscriptionPageId = lib.transcriptionPages[0].id;
        }
        const fallbackId = lib.transcriptionPages[0].id;
        ensureTrArray().forEach(n => {
          if (!n.pageId || !lib.transcriptionPages.some(p => p.id === n.pageId)) {
            n.pageId = fallbackId;
          }
        });
        return lib.transcriptionPages;
      }

      function renderTrPagesBar() {
        const pages = ensureTrPages();
        const notes = ensureTrArray();
        const tabsEl = document.getElementById('tr-page-tabs');
        if (!tabsEl) return;
        tabsEl.innerHTML = pages.map(p => {
          const count = notes.filter(n => n.pageId === p.id).length;
          const active = p.id === lib.activeTranscriptionPageId;
          return `<button type="button" class="tr-page-pill ${active ? 'active' : ''}" data-tr-switch-page="${p.id}"><span>${escapeHtml(p.title || '이름 없음')}</span><span class="tr-page-count">${count}</span></button>`;
        }).join('');
        tabsEl.querySelectorAll('[data-tr-switch-page]').forEach(btn => {
          btn.addEventListener('click', () => {
            lib.activeTranscriptionPageId = btn.dataset.trSwitchPage;
            bulk.transcriptions.ids.clear();
            bulk.transcriptions.active = false;
            persistState(false, false);
            renderTranscriptions();
          });
        });
      }

      function openTrPageModal(pageId = null) {
        const pages = ensureTrPages();
        const p = pageId ? pages.find(x => x.id === pageId) : null;
        document.getElementById('tr-page-modal-title').textContent = p ? '필사노트 페이지 관리' : '새 필사노트 페이지';
        document.getElementById('tr-page-edit-id').value = p ? p.id : '';
        document.getElementById('tr-page-title-input').value = p ? (p.title || '') : '';
        document.getElementById('btn-delete-tr-page').classList.toggle('hidden', !p || pages.length <= 1);
        document.getElementById('tr-page-modal').classList.remove('hidden');
        setTimeout(() => document.getElementById('tr-page-title-input').focus(), 60);
      }

      function closeTrPageModal() {
        document.getElementById('tr-page-modal').classList.add('hidden');
      }

      function getFilteredTranscriptions() {
        ensureTrPages();
        const list = ensureTrArray().filter(n => n.pageId === lib.activeTranscriptionPageId);
        const q = trSearchQuery.trim().toLowerCase();
        const sorted = [...list].sort((a, b) => {""",
    'tr_pages_js_helpers'
)

html = replace_once(
    html,
    """      function renderTranscriptions() {
        const container = document.getElementById('tr-list-container');
        if (!container) return;
        const filtered = getFilteredTranscriptions();
        const trBulk = bulk.transcriptions;
        document.getElementById('tr-count-label').textContent = `총 ${ensureTrArray().length}개` + (trSearchQuery.trim() ? ` (검색 ${filtered.length}개)` : '');""",
    """      function renderTranscriptions() {
        const container = document.getElementById('tr-list-container');
        if (!container) return;
        renderTrPagesBar();
        const pageTotal = ensureTrArray().filter(n => n.pageId === lib.activeTranscriptionPageId).length;
        const filtered = getFilteredTranscriptions();
        const trBulk = bulk.transcriptions;
        document.getElementById('tr-count-label').textContent = `이 페이지 ${pageTotal}개` + (trSearchQuery.trim() ? ` (검색 ${filtered.length}개)` : '');""",
    'render_tr_scoped'
)

html = replace_once(
    html,
    """      function openTrModal(trId = null) {
        const list = ensureTrArray();
        const item = trId ? list.find(x => x.id === trId) : null;
        document.getElementById('tr-modal-title').textContent = item ? '필사 문장 수정' : '필사 문장 추가';
        document.getElementById('tr-edit-id').value = item ? item.id : '';""",
    """      function openTrModal(trId = null) {
        const pages = ensureTrPages();
        const list = ensureTrArray();
        const item = trId ? list.find(x => x.id === trId) : null;
        const sel = document.getElementById('tr-page-select');
        if (sel) {
          sel.innerHTML = pages.map(p => `<option value="${p.id}">${escapeHtml(p.title || '이름 없음')}</option>`).join('');
          sel.value = item ? (item.pageId || lib.activeTranscriptionPageId) : lib.activeTranscriptionPageId;
        }
        document.getElementById('tr-modal-title').textContent = item ? '필사 문장 수정' : '필사 문장 추가';
        document.getElementById('tr-edit-id').value = item ? item.id : '';""",
    'open_tr_modal_page_select'
)

html = replace_once(
    html,
    """          const id = document.getElementById('tr-edit-id').value;
          const date = document.getElementById('tr-date-input').value || todayYMD();""",
    """          const id = document.getElementById('tr-edit-id').value;
          ensureTrPages();
          const selEl = document.getElementById('tr-page-select');
          const pageId = (selEl && selEl.value) ? selEl.value : lib.activeTranscriptionPageId;
          const date = document.getElementById('tr-date-input').value || todayYMD();""",
    'save_tr_read_page_id'
)

html = replace_once(
    html,
    """            if (idx >= 0) list[idx] = { ...list[idx], date, sentence, workTitle, page, reason, takeaway, updatedAt: now };
          } else {
            list.unshift({ id: uid('tr'), date, sentence, workTitle, page, reason, takeaway, createdAt: now, updatedAt: now });
          }""",
    """            if (idx >= 0) list[idx] = { ...list[idx], pageId, date, sentence, workTitle, page, reason, takeaway, updatedAt: now };
          } else {
            list.unshift({ id: uid('tr'), pageId, date, sentence, workTitle, page, reason, takeaway, createdAt: now, updatedAt: now });
          }
          lib.activeTranscriptionPageId = pageId;""",
    'save_tr_store_page_id'
)

# 7. JS: bind tr-page modal buttons
html = replace_once(
    html,
    """        // Transcription notes
        document.getElementById('btn-new-tr').addEventListener('click', () => openTrModal());""",
    """        // Transcription pages
        document.getElementById('btn-tr-new-page').addEventListener('click', () => openTrPageModal(null));
        document.getElementById('btn-tr-edit-page').addEventListener('click', () => {
          ensureTrPages();
          openTrPageModal(lib.activeTranscriptionPageId);
        });
        document.getElementById('btn-close-tr-page-modal').addEventListener('click', closeTrPageModal);
        document.getElementById('btn-cancel-tr-page').addEventListener('click', closeTrPageModal);
        document.getElementById('tr-page-modal').addEventListener('click', e => { if (e.target.id === 'tr-page-modal') closeTrPageModal(); });
        document.getElementById('btn-save-tr-page').addEventListener('click', () => {
          const id = document.getElementById('tr-page-edit-id').value;
          const title = document.getElementById('tr-page-title-input').value.trim();
          if (!title) { showToast('페이지 이름을 입력해주세요'); return; }
          const pages = ensureTrPages();
          if (id) {
            const p = pages.find(x => x.id === id);
            if (p) p.title = title;
          } else {
            const newId = uid('trp');
            pages.push({ id: newId, title, createdAt: Date.now() });
            lib.activeTranscriptionPageId = newId;
          }
          persistState(true); closeTrPageModal(); renderTranscriptions();
          showToast(id ? '페이지 이름이 변경되었습니다' : '새 필사노트 페이지가 추가되었습니다');
        });
        document.getElementById('btn-delete-tr-page').addEventListener('click', () => {
          const id = document.getElementById('tr-page-edit-id').value;
          const pages = ensureTrPages();
          if (!id || pages.length <= 1) return;
          const p = pages.find(x => x.id === id);
          const count = ensureTrArray().filter(n => n.pageId === id).length;
          const msg = count > 0
            ? `'${p ? p.title : ''}' 페이지와 안의 문장 ${count}개를 모두 삭제할까요?`
            : `'${p ? p.title : ''}' 페이지를 삭제할까요?`;
          openConfirm('필사노트 페이지 삭제', msg, () => {
            lib.transcriptionPages = pages.filter(x => x.id !== id);
            lib.transcriptionNotes = ensureTrArray().filter(n => n.pageId !== id);
            lib.activeTranscriptionPageId = lib.transcriptionPages[0].id;
            persistState(true); closeTrPageModal(); renderTranscriptions();
            showToast('페이지가 삭제되었습니다');
          });
        });

        // Transcription notes
        document.getElementById('btn-new-tr').addEventListener('click', () => openTrModal());""",
    'bind_tr_page_events'
)

# 8. Bump version badge to v34
html = replace_once(html, "const APP_WEB_VERSION = 'v33';", "const APP_WEB_VERSION = 'v34';", 'ver_const')
html = replace_once(html, '>v33</span>', '>v34</span>', 'ver_badge')

path.write_text(html, encoding='utf-8')
print("v34 patch applied: multi-page transcription notebooks!")
