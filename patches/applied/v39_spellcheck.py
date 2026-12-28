from pathlib import Path

path = Path('web/index.html')
html = path.read_text(encoding='utf-8')

def replace_once(src, old, new, label):
    count = src.count(old)
    assert count == 1, f"{label}: expected 1 match, found {count}"
    return src.replace(old, new, 1)

# 1. CSS for spellcheck modal cards
html = replace_once(
    html,
    """    .tr-list { display: flex; flex-direction: column; gap: 14px; }""",
    """    .sp-list { display: flex; flex-direction: column; gap: 10px; }
    .sp-item { background-color: var(--bg-app); border: 1px solid var(--border); border-radius: 12px; padding: 12px 13px; display: flex; flex-direction: column; gap: 7px; }
    .sp-item-top { display: flex; align-items: center; justify-content: space-between; gap: 8px; flex-wrap: wrap; }
    .sp-diff { font-size: 13.5px; font-weight: 600; display: inline-flex; align-items: center; gap: 6px; flex-wrap: wrap; }
    .sp-wrong { color: #B91C1C; text-decoration: line-through; background-color: rgba(185,28,28,0.08); padding: 1px 6px; border-radius: 6px; }
    .sp-right { color: #15803D; background-color: rgba(21,128,61,0.10); padding: 1px 6px; border-radius: 6px; }
    .sp-reason { font-size: 11.5px; color: var(--text-muted); line-height: 1.45; }
    .sp-context { font-size: 12.5px; color: var(--text-secondary); line-height: 1.55; background-color: var(--bg-surface); border: 1px solid var(--border); border-radius: 8px; padding: 7px 10px; word-break: keep-all; overflow-wrap: break-word; }
    .sp-context mark { background-color: rgba(234,179,8,0.28); color: var(--text-primary); border-radius: 4px; padding: 0 2px; font-weight: 600; }
    .sp-actions { display: flex; align-items: center; gap: 6px; flex-shrink: 0; }
    .sp-banner { display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap; background-color: var(--bg-elevated); border: 1px solid var(--border); border-radius: 10px; padding: 10px 12px; font-size: 12px; color: var(--text-secondary); }
    .tr-list { display: flex; flex-direction: column; gap: 14px; }""",
    'spellcheck_css'
)

# 2. Add "맞춤법" button right beside "서식 정리" in .editor-toolbar
html = replace_once(
    html,
    """              <button id="btn-clean-format" class="btn" title="줄바꿈·공백·특수기호를 현재 서식으로 깔끔하게 정리">
                <span class="ico ico-sm" data-icon="sparkles" style="color:var(--accent);"></span>
                <span>서식 정리</span>
              </button>""",
    """              <button id="btn-clean-format" class="btn" title="줄바꿈·공백·특수기호를 현재 서식으로 깔끔하게 정리">
                <span class="ico ico-sm" data-icon="sparkles" style="color:var(--accent);"></span>
                <span>서식 정리</span>
              </button>
              <button id="btn-open-spellcheck" class="btn" title="자주 틀리는 맞춤법·띄어쓰기·문장부호 점검">
                <span class="ico ico-sm" data-icon="check" style="color:var(--accent);"></span>
                <span>맞춤법</span>
              </button>""",
    'toolbar_spellcheck_btn'
)

# 3. Add #spellcheck-modal HTML
html = replace_once(
    html,
    """  <!-- TOAST -->""",
    """  <!-- ==================== SPELLCHECK MODAL ==================== -->
  <div id="spellcheck-modal" class="modal-backdrop hidden">
    <div class="modal-card md" style="max-width:600px;">
      <div class="modal-head">
        <div style="display:flex;align-items:center;gap:8px;">
          <h3 class="font-serif">맞춤법 · 표기 점검</h3>
          <span id="sp-count-badge" class="badge badge-accent">0건</span>
        </div>
        <button id="btn-close-spellcheck" class="btn btn-icon" style="border:none;background:transparent;"><span class="ico" data-icon="x"></span></button>
      </div>
      <div class="modal-body">
        <div class="sp-banner">
          <span>오프라인 내장 규칙으로 빠른 점검이 됩니다. 정밀 검사가 필요하면 아래 버튼으로 원고를 복사해 외부 검사기를 여세요.</span>
          <button id="btn-sp-external" type="button" class="btn btn-soft" style="padding:5px 10px;font-size:11.5px;white-space:nowrap;">복사 후 부산대 검사기 열기</button>
        </div>
        <div id="sp-results-container" class="sp-list"></div>
      </div>
      <div class="modal-foot" style="justify-content:space-between;">
        <button id="btn-sp-rescan" type="button" class="btn">다시 점검</button>
        <div style="display:flex;gap:8px;margin-left:auto;">
          <button id="btn-sp-apply-all" type="button" class="btn btn-accent">전체 일괄 적용</button>
          <button id="btn-sp-done" type="button" class="btn">닫기</button>
        </div>
      </div>
    </div>
  </div>

  <!-- TOAST -->""",
    'spellcheck_modal_html'
)

# 4. Add spellcheck engine + event bindings
sp_js = """        // ---- BUILT-IN KOREAN SPELLCHECK & SPACING CHECKER ----
        const SPELL_RULES = [
          { re: /몇일/g, rep: '며칠', reason: "'몇 일'이 아닌 '며칠'이 표준어입니다." },
          { re: /오랫만/g, rep: '오랜만', reason: "'오래간만'의 준말은 '오랜만'입니다." },
          { re: /왠만(?=[하해히])/g, rep: '웬만', reason: "'어지간한 정도'를 뜻할 때는 '웬만'입니다." },
          { re: /왠일/g, rep: '웬일', reason: "'어찌 된 일'은 '웬일'이 맞습니다." },
          { re: /웬지/g, rep: '왠지', reason: "'왜인지'의 준말은 '왠지'입니다." },
          { re: /어떻해/g, rep: '어떡해', reason: "'어떻게 해'의 준말은 '어떡해'입니다." },
          { re: /설레임/g, rep: '설렘', reason: "'설레다'의 명사형은 '설렘'입니다." },
          { re: /설레였/g, rep: '설렜', reason: "'설레었다'의 준말은 '설렜'입니다." },
          { re: /어의없/g, rep: '어이없', reason: "'어이없다'가 표준어입니다." },
          { re: /금새/g, rep: '금세', reason: "'금시에'의 준말은 '금세'입니다." },
          { re: /희안/g, rep: '희한', reason: "'희한하다'가 표준어입니다." },
          { re: /역활/g, rep: '역할', reason: "'역할'이 맞는 표기입니다." },
          { re: /일부로/g, rep: '일부러', reason: "'일부러'가 표준어입니다." },
          { re: /우연치/g, rep: '우연히', reason: "'우연히'가 자연스럽고 올바른 표기입니다." },
          { re: /예기(?=[하했합해들나오])/g, rep: '얘기', reason: "'이야기'의 준말은 '얘기'입니다." },
          { re: /됐(?=[어다지네고며면니나요])/g, rep: '됐', skipSame: true, reason: '' },
          { re: /됬/g, rep: '됐', reason: "'되었'의 준말은 '됐'입니다." },
          { re: /되요(?=[\\s.,!?"'”’]|$)/g, rep: '돼요', reason: "'되어요'의 준말은 '돼요'입니다." },
          { re: /안되([는요다지네고며면어니나]?)/g, rep: (m, g1) => (g1 === '어' || g1 === '요') ? '안 돼' + (g1 === '요' ? '요' : '') : '안 되' + g1, reason: "'안 되-'는 띄어 쓰고, '되어'의 준말은 '돼'입니다." },
          { re: /않되/g, rep: '안 되', reason: "부정 부사 '안'과 띄어 써서 '안 되'로 표기합니다." },
          { re: /않돼/g, rep: '안 돼', reason: "부정 부사 '안'과 띄어 써서 '안 돼'로 표기합니다." },
          { re: /바래요/g, rep: '바라요', reason: "기본형 '바라다'에 따른 활용은 '바라요'입니다." },
          { re: /바랬/g, rep: '바랐', reason: "기본형 '바라다'의 과거형은 '바랐'입니다." },
          { re: /바래서/g, rep: '바라서', reason: "기본형 '바라다'에 따른 활용은 '바라서'입니다." },
          { re: /거에요/g, rep: '거예요', reason: "'것이에요'의 준말은 '거예요'입니다." },
          { re: /할께/g, rep: '할게', reason: "어미 '-ㄹ게'는 된소리로 적지 않습니다." },
          { re: /갈께/g, rep: '갈게', reason: "어미 '-ㄹ게'는 된소리로 적지 않습니다." },
          { re: /볼께/g, rep: '볼게', reason: "어미 '-ㄹ게'는 된소리로 적지 않습니다." },
          { re: /줄께/g, rep: '줄게', reason: "어미 '-ㄹ게'는 된소리로 적지 않습니다." },
          { re: /될께/g, rep: '될게', reason: "어미 '-ㄹ게'는 된소리로 적지 않습니다." },
          { re: /올께/g, rep: '올게', reason: "어미 '-ㄹ게'는 된소리로 적지 않습니다." },
          { re: /알께/g, rep: '알게', reason: "어미 '-ㄹ게'는 된소리로 적지 않습니다." },
          { re: /([가-힣]+)(할수|갈수|볼수|될수|올수|줄수|알수|살수|먹을수|있을수|없을수)있/g, rep: (m, a, b) => a + b.slice(0, -1) + ' 수 있', reason: "의존명사 '수'는 앞뒤로 띄어 씁니다." },
          { re: /(할|갈|볼|될|올|줄|알|살|먹을|있을|없을|못할|안할)수(있|없)/g, rep: '$1 수 $2', reason: "의존명사 '수'는 앞뒤로 띄어 씁니다." },
          { re: /것같/g, rep: '것 같', reason: "의존명사 '것'과 형용사 '같다'는 띄어 씁니다." },
          { re: /줄알/g, rep: '줄 알', reason: "의존명사 '줄'과 동사 '알다'는 띄어 씁니다." },
          { re: /한번도/g, rep: '한 번도', reason: "횟수를 뜻하는 '번'은 띄어 씁니다." },
          { re: /어느세/g, rep: '어느새', reason: "'어느새'가 표준어입니다." },
          { re: /([가-힣]) {2,}(?=[가-힣"'“‘])/g, rep: '$1 ', reason: '연속된 공백을 하나로 정리합니다.' },
          { re: / ([.,!?])/g, rep: '$1', reason: '문장부호 앞 불필요한 공백입니다.' }
        ].filter(r => !r.skipSame);

        let spIssues = [];

        function scanSpellIssues(text) {
          const issues = [];
          const seen = new Set();
          SPELL_RULES.forEach(rule => {
            const re = new RegExp(rule.re.source, rule.re.flags);
            let m;
            while ((m = re.exec(text)) !== null) {
              const orig = m[0];
              const rep = typeof rule.rep === 'function' ? orig.replace(new RegExp(rule.re.source, ''), rule.rep) : orig.replace(new RegExp(rule.re.source, ''), rule.rep);
              if (orig === rep) continue;
              const start = m.index;
              const end = start + orig.length;
              const key = `${start}:${end}:${rep}`;
              if (seen.has(key)) continue;
              seen.add(key);
              const ctxStart = Math.max(0, start - 16);
              const ctxEnd = Math.min(text.length, end + 16);
              issues.push({ id: uid('sp'), start, end, orig, rep, reason: rule.reason, ctxBefore: text.slice(ctxStart, start), ctxAfter: text.slice(end, ctxEnd) });
              if (issues.length >= 120) return issues;
            }
          });
          issues.sort((a, b) => a.start - b.start);
          return issues;
        }

        function renderSpellIssues() {
          const box = document.getElementById('sp-results-container');
          const badge = document.getElementById('sp-count-badge');
          const applyAllBtn = document.getElementById('btn-sp-apply-all');
          if (!box || !badge) return;
          badge.textContent = `${spIssues.length}건`;
          if (applyAllBtn) applyAllBtn.disabled = spIssues.length === 0;
          if (spIssues.length === 0) {
            box.innerHTML = `<div class="memo-empty">내장 규칙 기준으로 발견된 맞춤법·띄어쓰기 오류가 없습니다!</div>`;
            return;
          }
          box.innerHTML = spIssues.map(it => `
            <div class="sp-item" data-sp-id="${it.id}">
              <div class="sp-item-top">
                <div class="sp-diff">
                  <span class="sp-wrong">${escapeHtml(it.orig)}</span>
                  <span style="color:var(--text-muted);">→</span>
                  <span class="sp-right">${escapeHtml(it.rep)}</span>
                </div>
                <div class="sp-actions">
                  <button type="button" class="btn" data-sp-ignore="${it.id}" style="padding:4px 8px;font-size:11.5px;">무시</button>
                  <button type="button" class="btn btn-accent" data-sp-apply="${it.id}" style="padding:4px 9px;font-size:11.5px;">적용</button>
                </div>
              </div>
              <div class="sp-context">${escapeHtml(it.ctxBefore)}<mark>${escapeHtml(it.orig)}</mark>${escapeHtml(it.ctxAfter)}</div>
              <div class="sp-reason">${escapeHtml(it.reason)}</div>
            </div>
          `).join('');
        }

        function runSpellcheckModal() {
          const text = getEditorPlainText();
          spIssues = scanSpellIssues(text);
          renderSpellIssues();
          document.getElementById('spellcheck-modal').classList.remove('hidden');
        }

        function applySpellReplacements(targets) {
          const ch = getActiveChapter();
          if (!ch || !targets.length) return;
          let text = getEditorPlainText();
          const sorted = [...targets].sort((a, b) => b.start - a.start);
          let applied = 0;
          sorted.forEach(it => {
            if (text.slice(it.start, it.end) === it.orig) {
              text = text.slice(0, it.start) + it.rep + text.slice(it.end);
              applied++;
            }
          });
          if (applied > 0) {
            ch.content = text;
            editor.innerHTML = textToParagraphHtml(ch.content);
            touchNovel(); refreshEmptyLineClasses(); updateStats(); persistState(true);
            showToast(`${applied}건의 표기를 수정했습니다`);
          }
          spIssues = scanSpellIssues(getEditorPlainText());
          renderSpellIssues();
        }

        document.getElementById('btn-open-spellcheck').addEventListener('click', runSpellcheckModal);
        document.getElementById('btn-close-spellcheck').addEventListener('click', () => document.getElementById('spellcheck-modal').classList.add('hidden'));
        document.getElementById('btn-sp-done').addEventListener('click', () => document.getElementById('spellcheck-modal').classList.add('hidden'));
        document.getElementById('spellcheck-modal').addEventListener('click', e => { if (e.target.id === 'spellcheck-modal') document.getElementById('spellcheck-modal').classList.add('hidden'); });
        document.getElementById('btn-sp-rescan').addEventListener('click', () => {
          spIssues = scanSpellIssues(getEditorPlainText());
          renderSpellIssues();
          showToast('다시 점검했습니다');
        });
        document.getElementById('btn-sp-apply-all').addEventListener('click', () => applySpellReplacements(spIssues));
        document.getElementById('btn-sp-external').addEventListener('click', () => {
          copyPlainText(getEditorPlainText(), '원고를 복사했습니다. 검사기에 붙여넣어 주세요');
          window.open('https://nara-speller.co.kr/speller/', '_blank', 'noopener');
        });
        document.getElementById('sp-results-container').addEventListener('click', e => {
          const ignBtn = e.target.closest('[data-sp-ignore]');
          if (ignBtn) {
            spIssues = spIssues.filter(x => x.id !== ignBtn.dataset.spIgnore);
            renderSpellIssues();
            return;
          }
          const appBtn = e.target.closest('[data-sp-apply]');
          if (appBtn) {
            const target = spIssues.find(x => x.id === appBtn.dataset.spApply);
            if (target) applySpellReplacements([target]);
          }
        });

        document.getElementById('btn-clean-format').addEventListener('click', () => {"""

html = replace_once(
    html,
    """        document.getElementById('btn-clean-format').addEventListener('click', () => {""",
    sp_js,
    'spellcheck_js'
)

# 5. Bump version badge to v39
html = replace_once(html, "const APP_WEB_VERSION = 'v38';", "const APP_WEB_VERSION = 'v39';", 'ver_const')
html = replace_once(html, '>v38</span>', '>v39</span>', 'ver_badge')

path.write_text(html, encoding='utf-8')
print("v39 patch applied: built-in Korean spellcheck + external shortcut!")
