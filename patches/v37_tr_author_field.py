from pathlib import Path

path = Path('web/index.html')
html = path.read_text(encoding='utf-8')

def replace_once(src, old, new, label):
    count = src.count(old)
    assert count == 1, f"{label}: expected 1 match, found {count}"
    return src.replace(old, new, 1)

# 1. Add 지은이 input right next to 작품 이름 (keeping 페이지 수 right below/beside cleanly)
html = replace_once(
    html,
    """        <div class="tr-form-row">
          <div class="field">
            <label for="tr-work-input">작품 이름</label>
            <input id="tr-work-input" type="text" placeholder="예: 채식주의자" />
          </div>
          <div class="field">
            <label for="tr-page-input">페이지 수</label>
            <input id="tr-page-input" type="text" inputmode="text" placeholder="예: 42 또는 102-104" />
          </div>
        </div>""",
    """        <div class="field">
          <label for="tr-work-input">작품 이름</label>
          <input id="tr-work-input" type="text" placeholder="예: 채식주의자" />
        </div>
        <div class="tr-form-row">
          <div class="field">
            <label for="tr-author-input">지은이</label>
            <input id="tr-author-input" type="text" placeholder="예: 한강" />
          </div>
          <div class="field">
            <label for="tr-page-input">페이지 수</label>
            <input id="tr-page-input" type="text" inputmode="text" placeholder="예: 42 또는 102-104" />
          </div>
        </div>""",
    'tr_modal_author_input'
)

# 2. Update search placeholder & filter to include author
html = replace_once(
    html,
    """placeholder="문장, 작품명, 이유, 배울 점 검색..." """,
    """placeholder="문장, 작품명, 지은이, 이유, 배울 점 검색..." """,
    'tr_search_placeholder'
)
html = replace_once(
    html,
    """          (item.workTitle || '').toLowerCase().includes(q) ||""",
    """          (item.workTitle || '').toLowerCase().includes(q) ||
          (item.author || '').toLowerCase().includes(q) ||""",
    'tr_search_author'
)

# 3. Render author on transcription cards right beside work title
html = replace_once(
    html,
    """          const workLabel = (item.workTitle || '').trim();""",
    """          const workLabel = (item.workTitle || '').trim();
          const authorLabel = (item.author || '').trim();""",
    'tr_card_author_var'
)
html = replace_once(
    html,
    """                  ${(workLabel || pageLabel) ? `<span style="opacity:0.45;">·</span>` : ''}
                  ${workLabel ? `<span class="tr-work">${escapeHtml(workLabel)}</span>` : ''}""",
    """                  ${(workLabel || authorLabel || pageLabel) ? `<span style="opacity:0.45;">·</span>` : ''}
                  ${workLabel ? `<span class="tr-work">${escapeHtml(workLabel)}</span>` : ''}
                  ${authorLabel ? `<span>${escapeHtml(authorLabel)}</span>` : ''}""",
    'tr_card_author_html'
)

# 4. Load & save author in modal
html = replace_once(
    html,
    """        document.getElementById('tr-work-input').value = item ? (item.workTitle || '') : '';""",
    """        document.getElementById('tr-work-input').value = item ? (item.workTitle || '') : '';
        document.getElementById('tr-author-input').value = item ? (item.author || '') : '';""",
    'open_tr_modal_author'
)
html = replace_once(
    html,
    """          const workTitle = document.getElementById('tr-work-input').value.trim();""",
    """          const workTitle = document.getElementById('tr-work-input').value.trim();
          const author = document.getElementById('tr-author-input').value.trim();""",
    'save_tr_read_author'
)
html = replace_once(
    html,
    """            if (idx >= 0) list[idx] = { ...list[idx], pageId, date, sentence, workTitle, page, reason, takeaway, updatedAt: now };
          } else {
            list.unshift({ id: uid('tr'), pageId, date, sentence, workTitle, page, reason, takeaway, createdAt: now, updatedAt: now });
          }""",
    """            if (idx >= 0) list[idx] = { ...list[idx], pageId, date, sentence, workTitle, author, page, reason, takeaway, updatedAt: now };
          } else {
            list.unshift({ id: uid('tr'), pageId, date, sentence, workTitle, author, page, reason, takeaway, createdAt: now, updatedAt: now });
          }""",
    'save_tr_store_author'
)

# 5. Bump version badge to v37
html = replace_once(html, "const APP_WEB_VERSION = 'v36';", "const APP_WEB_VERSION = 'v37';", 'ver_const')
html = replace_once(html, '>v36</span>', '>v37</span>', 'ver_badge')

path.write_text(html, encoding='utf-8')
print("v37 patch applied: author field added to Transcription Notes!")
