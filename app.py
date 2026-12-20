"""Streamlit interface and local notebook entry point."""
import os
import importlib.abc
import importlib.util
import json
from pathlib import Path
import runpy
import sys

ROOT = Path(__file__).resolve().parent
BOOKS = sorted((ROOT / "notebooks").glob("0[1234567]_*.ipynb"))
SOURCES = {}
ORIGINS = {}
for book in BOOKS:
    for cell in json.loads(book.read_text(encoding="utf8"))["cells"]:
        if cell["cell_type"] != "code":
            continue
        header, _, body = "".join(cell["source"]).partition("\n")
        if header.startswith("%%project "):
            key = header.split()[1]
            if key in SOURCES or not key.isidentifier():
                raise ValueError(key)
            SOURCES[key] = body
            ORIGINS[key] = book


def register(shell):
    def project(line, cell):
        name = line.strip()
        if name not in SOURCES:
            raise KeyError(name)
        compile(cell, str(ORIGINS[name]), "exec")
        SOURCES[name] = cell
    shell.register_magic_function(project, "cell", "project")


class NotebookLoader(importlib.abc.MetaPathFinder, importlib.abc.Loader):
    notebook_root = ROOT

    def find_spec(self, fullname, path=None, target=None):
        if path is None and fullname in SOURCES:
            return importlib.util.spec_from_file_location(fullname, ROOT / (fullname + ".py"), loader=self)

    def get_code(self, fullname):
        return compile(SOURCES[fullname], str(ORIGINS[fullname]) + "#" + fullname, "exec")

    def exec_module(self, module):
        exec(self.get_code(module.__name__), module.__dict__)


if not any(getattr(f, "notebook_root", None) == ROOT for f in sys.meta_path):
    sys.meta_path.insert(0, NotebookLoader())


def command_args(args):
    if tuple(args[:2]) == ("-m", "unittest"):
        return ["app.py", "--tests", *args[2:]]
    if args[0].endswith(".py"):
        return ["app.py", "--run", Path(args[0]).stem, *args[1:]]
    return args


def check_modules():
    if len(BOOKS) != 7 or not SOURCES:
        raise RuntimeError("Expected seven implementation notebooks")
    for name in SOURCES:
        NotebookLoader().get_code(name)
    print("Compiled", len(SOURCES), "modules from", len(BOOKS), "notebooks")


def launch(args):
    import subprocess
    import webbrowser
    python = ROOT / ".venv311/Scripts/python.exe"
    if not python.exists() or sys.prefix != sys.base_prefix or Path(sys.executable).resolve() == python.resolve():
        python = Path(sys.executable)
    if "--demo" not in args and (python != Path(sys.executable) or all(
            importlib.util.find_spec(m) for m in ("streamlit", "torch", "pandas", "sklearn", "transformers"))):
        raise SystemExit(subprocess.call([str(python), "-B", "-m", "streamlit", "run",
            str(ROOT / "app.py"), "--server.address", "127.0.0.1",
            "--browser.gatherUsageStats", "false", "--", "--ui", *args]))
    if "--demo" not in args:
        print("Live inference unavailable. Run notebooks/setup/Install.cmd for dependencies.")
    if "--annotation" in args:
        raise SystemExit("Annotation requires the full environment.")
    page = ROOT / "outputs/Demo.html"
    print("Saved results only:", page)
    webbrowser.open(page.as_uri())


def dispatch():
    os.chdir(ROOT)
    sys.dont_write_bytecode = True
    args = sys.argv[1:]
    if "streamlit" not in sys.modules and sys.prefix == sys.base_prefix and Path(sys.executable).resolve() != (ROOT / ".venv311/Scripts/python.exe").resolve() and (ROOT / ".venv311/Scripts/python.exe").exists():
        import subprocess
        raise SystemExit(subprocess.call([str(ROOT / ".venv311/Scripts/python.exe"), "-B", str(ROOT / "app.py"), *args]))
    if args[:1] == ["--check"]:
        check_modules()
    elif args[:1] == ["--tests"]:
        import unittest
        sys.argv = [sys.argv[0]]  # Streamlit AppTest shares the test runner process.
        unittest.main(module=None, argv=["unittest", *args[1:]])
    elif args[:1] == ["--run"]:
        if len(args) < 2 or not args[1].isidentifier() or args[1] not in SOURCES:
            raise SystemExit("Use app.py --run MODULE [arguments]")
        module = args[1]
        module_args = args[2:]
        if module == "benchmark_live":
            os.environ["CUDA_VISIBLE_DEVICES"] = "-1"
        if module == "suite":
            modes = {"--resume": "resume", "--force-retrain": "force"}
            selected = [modes[a] for a in module_args if a in modes]
            module_args = [a for a in module_args if a not in modes]
            if len(selected) > 1 or len(module_args) > 1 or any(
                    a not in {"v3", "v2", "True", "False"} for a in module_args):
                raise SystemExit("Use app.py --run suite [--resume | --force-retrain] [v3 | v2 | True | False]")
            os.environ["TRAIN_MODE"] = selected[0] if selected else os.environ.get("TRAIN_MODE", "resume")
        sys.argv = [module, *module_args]
        runpy.run_module(module, run_name="__main__", alter_sys=True)
    elif "--ui" not in args and "streamlit" not in sys.modules:
        launch(args)
    elif "--annotation" in args:
        import streamlit as st
        try:
            render_annotation()
        except (ValueError, KeyError, TypeError) as e:
            st.error(str(e))
    else:
        main()



import html

EXAMPLES = [
    "el movie كانت gamda gedan",
    "مش حلو خالص this service",
    "ana 3ayez refund دلوقتي",
    "التطبيق شغال. Great update!",
    "el akl kan fazee3 w el service 7aga weskha",
    "Best delivery ever, شكرا ليكم",
]

LANG_COLORS = dict(AR="#11967f", EN="#4a6cf0", OTHER="#8a93a6")
LANG_NAMES = dict(AR="Arabic", EN="English", OTHER="Other / entity")
SENT_COLORS = dict(positive="#17805a", negative="#c23b3b", neutral="#5d6677")

CSS = """
:root{--ar:#11967f;--en:#4a6cf0;--ot:#8a93a6;--line:rgba(128,128,128,.30);--soft:rgba(128,128,128,.09);--switch:#d98a00}
.block-container{padding-top:3.6rem;max-width:1100px}
footer{visibility:hidden}
.stDeployButton{display:none}
.stTextArea textarea{unicode-bidi:plaintext;text-align:start;font-size:1.08rem;line-height:1.75;
  font-family:"Segoe UI",Tahoma,"Noto Sans Arabic",system-ui,sans-serif}
.cs-brand{font-size:1.25rem;font-weight:700;letter-spacing:-.01em;margin-bottom:2px}
.cs-brand-sub{font-size:.85rem;opacity:.65;margin-bottom:14px}
.cs-hero{display:flex;flex-wrap:wrap;gap:16px 26px;align-items:center;justify-content:space-between;
  padding:4px 0 16px;margin-bottom:6px;border-bottom:1px solid var(--line)}
.cs-hero-text{flex:1 1 340px;min-width:260px}
.cs-title{font-size:2.35rem;font-weight:750;letter-spacing:-.025em;line-height:1.1}
.cs-sub{font-size:1.02rem;opacity:.75;margin-top:10px;max-width:34em;line-height:1.55}
.cs-demo{flex:0 1 auto;border:1px solid var(--line);border-radius:4px 14px 4px 14px;padding:14px 16px 10px}
.cs-demo-cap{font-size:.78rem;opacity:.6;margin-top:8px}
.cs-h{font-size:1.12rem;font-weight:650;margin:6px 0 8px}
.cs-hint{font-size:.88rem;opacity:.65;margin:2px 0 10px}
.cs-strip{display:flex;flex-wrap:wrap;gap:10px 4px;align-items:stretch;direction:ltr}
.cs-tok{display:flex;flex-direction:column;align-items:center;gap:3px;padding:7px 11px 6px;
  border-radius:6px;background:var(--soft);border-bottom:3px solid var(--tc)}
.cs-w{font-size:1.2rem;line-height:1.35;font-family:"Segoe UI",Tahoma,"Noto Sans Arabic",system-ui,sans-serif}
.cs-t{font-size:.72rem;font-weight:600;opacity:.8;white-space:nowrap}
.cs-t::before{content:"";display:inline-block;width:7px;height:7px;border-radius:50%;background:var(--tc);margin-right:5px}
.cs-sw{width:0;border-left:2px dashed var(--switch);margin:2px 5px}
.cs-legend{font-size:.82rem;opacity:.75;margin-top:10px}
.cs-legend b{font-weight:650}
.cs-mix{display:flex;height:8px;border-radius:99px;overflow:hidden;margin:12px 0 6px;background:var(--soft)}
.cs-stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));border:1px solid var(--line);
  border-radius:10px;margin:6px 0 12px;overflow:hidden}
.cs-stat{padding:14px 18px;border-left:1px solid var(--line)}
.cs-stat:first-child{border-left:none}
.cs-k{display:block;font-size:.82rem;opacity:.65;margin-bottom:6px}
.cs-v{display:block;font-size:1.5rem;font-weight:700;letter-spacing:-.01em;line-height:1.2}
.cs-badge{display:inline-block;color:#fff;font-weight:650;font-size:1.05rem;padding:3px 14px;border-radius:99px}
.cs-prow{display:grid;grid-template-columns:78px 1fr 56px;gap:10px;align-items:center;margin:9px 0;font-size:.92rem}
.cs-pt{height:9px;border-radius:99px;background:var(--soft);overflow:hidden}
.cs-pf{height:100%;border-radius:99px}
.cs-pv{text-align:right;font-variant-numeric:tabular-nums;opacity:.85}
.cs-norm{border-inline-start:3px solid var(--en);padding:8px 14px;font-size:1.15rem;line-height:1.7;
  background:var(--soft);border-radius:0 6px 6px 0;unicode-bidi:plaintext;text-align:start}
.cs-verdict{border:1px solid var(--line);border-radius:8px;padding:10px 14px;margin:6px 0 14px;font-size:.95rem}
.cs-tok{max-width:100%;position:relative}
.cs-w,.cs-norm{overflow-wrap:anywhere}
.cs-tok.cs-break{margin-left:12px}
.cs-break:before{content:"";position:absolute;left:-9px;top:3px;bottom:3px;border-left:2px dashed var(--switch)}
.cs-demo-cap{font-weight:650;opacity:.8;letter-spacing:.03em;margin:0 0 8px}
.st-key-examples [data-testid="stHorizontalBlock"]{gap:.55rem}
.st-key-examples button{min-height:2.6rem;padding:.32rem .55rem;width:100%}
.st-key-examples [data-testid="stVerticalBlock"]{gap:.5rem}
@media(max-width:760px){
.cs-hero{gap:10px;margin-bottom:0;padding-bottom:8px}
.cs-title{font-size:1.75rem}.cs-sub{font-size:.92rem;margin-top:6px}
.cs-demo{display:none}.cs-stats{grid-template-columns:repeat(2,minmax(0,1fr))}
.cs-stat{padding:10px}.cs-v{font-size:1.15rem}.cs-badge{font-size:.93rem;padding:3px 7px}
.cs-tok{padding:5px 7px}.cs-w{font-size:1.05rem}
.st-key-examples [data-testid="stHorizontalBlock"],.st-key-actions [data-testid="stHorizontalBlock"]{flex-wrap:nowrap!important;gap:.45rem}
.st-key-examples [data-testid="stColumn"],.st-key-actions [data-testid="stColumn"]{min-width:0!important;flex:1 1 0!important;width:auto!important}
.st-key-examples button{min-height:4rem;padding:.25rem}
.st-key-examples button p{font-size:.8rem;line-height:1.25}
}

:root{--accent:#0f766e;--accent-2:#0b5f58}
[data-testid="stHeaderActionElements"]{display:none}
[data-testid="stSidebar"]{border-right:1px solid var(--line)}
[data-testid="stSidebar"] [data-testid="stSidebarUserContent"]{padding-top:1.4rem}
[data-testid="stBaseButton-primary"],button[kind="primary"]{background:var(--accent);border:1px solid var(--accent);
  color:#fff;font-weight:650;border-radius:8px}
[data-testid="stBaseButton-primary"]:hover,button[kind="primary"]:hover{background:var(--accent-2);border-color:var(--accent-2);color:#fff}
[data-testid="stBaseButton-primary"]:disabled,button[kind="primary"]:disabled{opacity:.4}
[data-testid="stBaseButton-secondary"],button[kind="secondary"]{border:1px solid var(--line);border-radius:8px}
.stTextArea textarea,.stTextInput input{border-radius:10px}
[data-testid="stExpander"]{border:1px solid var(--line);border-radius:10px;background:transparent;margin-bottom:.4rem}
[data-testid="stExpander"] summary{font-weight:600}
[data-testid="stDataFrame"]{border:1px solid var(--line);border-radius:10px;overflow:hidden}
[data-testid="stAlert"]{border-radius:10px}
.stTabs [data-baseweb="tab-list"]{gap:4px;border-bottom:1px solid var(--line)}
.stTabs [data-baseweb="tab"]{font-weight:600;padding:8px 16px}
[data-testid="stCaptionContainer"]{line-height:1.5}
h2,h3{letter-spacing:-.01em;font-weight:700}
.cs-h{display:flex;align-items:center;gap:9px;margin:14px 0 10px}
.cs-h::before{content:"";width:4px;height:1.05em;border-radius:2px;background:var(--accent)}
.cs-h.sub{font-size:1rem;margin:10px 0 6px}
.cs-page{padding:2px 0 16px;margin-bottom:14px;border-bottom:1px solid var(--line)}
.cs-page-title{font-size:1.9rem;font-weight:750;letter-spacing:-.02em;line-height:1.15}
.cs-page-sub{font-size:.98rem;opacity:.72;margin-top:6px;max-width:44em;line-height:1.55}
.cs-side-meta{font-size:.8rem;opacity:.65}
"""


def _fmt(x, spec, default="n/a"):
    try:
        return format(float(x), spec)
    except (TypeError, ValueError):
        return default


def _token_strip(words, labels, switches=(), confidence=None):
    parts = []
    for i, (w, l) in enumerate(zip(words, labels)):
        boundary = " cs-break" if i in switches else ""
        color = LANG_COLORS.get(l, LANG_COLORS["OTHER"])
        tip = ""
        if confidence is not None and i < len(confidence):
            tip = ' title="confidence ' + _fmt(confidence[i], ".0%") + '"'
        parts.append(
            f'<span class="cs-tok{boundary}" style="--tc:{color}"{tip}><span class="cs-w" dir="auto">'
            f'{html.escape(str(w))}</span><span class="cs-t">{html.escape(str(l))}</span></span>'
        )
    return '<div class="cs-strip">' + "".join(parts) + "</div>"


def _mix_bar(labels):
    total = max(len(labels), 1)
    counts = {k: labels.count(k) for k in dict.fromkeys(labels)}
    bar = "".join(
        f'<span style="width:{100 * n / total:.1f}%;background:{LANG_COLORS.get(k, LANG_COLORS["OTHER"])}"></span>'
        for k, n in counts.items()
    )
    legend = " &nbsp; ".join(
        f'<b>{html.escape(LANG_NAMES.get(k, k))}</b> {n}' for k, n in counts.items()
    )
    return f'<div class="cs-mix">{bar}</div><div class="cs-legend">{legend}</div>'


def _prob_bars(r, SENT):
    rows = []
    for k in SENT:
        p = max(0.0, min(1.0, float(r[k])))
        c = SENT_COLORS.get(k, "#4a6cf0")
        rows.append(
            f'<div class="cs-prow"><span>{html.escape(str(k).title())}</span>'
            f'<div class="cs-pt"><div class="cs-pf" style="width:{p*100:.1f}%;background:{c}"></div></div>'
            f'<span class="cs-pv">{p:.1%}</span></div>'
        )
    return "".join(rows)


def _stats(r, SENT):
    top = str(r["sentiment"])
    c = SENT_COLORS.get(top, "#4a6cf0")
    conf = max(float(r[k]) for k in SENT)
    switches = len(r["switches"]) if "switches" in r else None
    cells = [
        ("Sentiment", f'<span class="cs-badge" style="background:{c}">{html.escape(top.title())}</span>'),
        ("Top score", _fmt(conf, ".1%")),
        ("Language switches", "n/a" if switches is None else str(switches)),
        ("Time per row", _fmt(r.get("ms"), ".0f") + (" ms" if r.get("ms") is not None else "")),
    ]
    return '<div class="cs-stats">' + "".join(
        f'<div class="cs-stat"><span class="cs-k">{k}</span><span class="cs-v">{v}</span></div>' for k, v in cells
    ) + "</div>"


def _panel(st, pd, r, SENT):
    st.caption("Inference device · " + r["device"])
    st.markdown(_stats(r, SENT), unsafe_allow_html=True)
    if "words" in r:
        st.markdown('<div class="cs-h">Word-level language</div>', unsafe_allow_html=True)
        st.markdown(
            _token_strip(r["words"], r["labels"], set(r["switches"]), r.get("confidence")),
            unsafe_allow_html=True,
        )
        st.markdown(_mix_bar(list(r["labels"])), unsafe_allow_html=True)
        st.caption("Dashed line marks a predicted switch. Hover a word for its confidence.")
    left, right = st.columns([3, 2], gap="large")
    with left:
        st.markdown('<div class="cs-h">Normalized text</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="cs-norm">{html.escape(str(r["normalized"]))}</div>', unsafe_allow_html=True)
    with right:
        st.markdown('<div class="cs-h">Sentiment scores</div>', unsafe_allow_html=True)
        st.markdown(_prob_bars(r, SENT), unsafe_allow_html=True)
    if "words" in r:
        with st.expander("Token table"):
            st.dataframe(
                pd.DataFrame(dict(token=r["words"], language=r["labels"], confidence=r["confidence"])),
                hide_index=True,
            )


PAGES = {
    "App assistant": "Ask about running the app, the models or the results. Answers come from the local guide and show their sources.",
    "Research": "Evaluation tables, robustness studies and error analysis behind the project.",
    "Team annotation": "Collect, label and compare the team sample that is used as an independent test set.",
}


def _page_header(st, title):
    st.markdown(
        '<div class="cs-page"><div class="cs-page-title">' + html.escape(title) + "</div>"
        '<div class="cs-page-sub">' + html.escape(PAGES.get(title, "")) + "</div></div>",
        unsafe_allow_html=True,
    )


def _hero(st):
    demo = _token_strip(["el", "movie", "كانت", "gamda", "gedan"], ["AR", "EN", "AR", "AR", "AR"], {1, 2})
    st.markdown(
        '<div class="cs-hero"><div class="cs-hero-text"><div class="cs-title">CodeSwitch AI</div>'
        '<div class="cs-sub">Tag every word as Arabic or English, normalize Franco spelling, and read the '
        "sentiment of social media text that mixes languages and scripts.</div></div>"
        f'<div class="cs-demo"><div class="cs-demo-cap">Example annotation (illustrative labels only)</div>{demo}</div></div>',
        unsafe_allow_html=True,
    )


def render():
    import torch
    from dashboard import preview, pd, st, SENT, compare, NAMES, parse, tokenize_v2
    from engine import checkpoint, PAIRED

    st.session_state.setdefault("input_text", EXAMPLES[0])
    st.session_state.setdefault("recent", [])

    st.session_state.setdefault("upload_version", 0)

    def invalidate_results():
        st.session_state.pop("results", None)

    def use(t):
        invalidate_results()
        st.session_state.upload_version += 1
        st.session_state["input_text"] = t

    _hero(st)
    st.markdown('<div class="cs-h">Test any sentence</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="cs-hint">Write Arabic, English, Franco or a mix. Right-to-left text is handled automatically.</div>',
        unsafe_allow_html=True,
    )
    text = st.text_area(
        "Mixed-language text",
        key="input_text",
        on_change=invalidate_results,
        height=120,
        max_chars=5000,
        placeholder="Example: el movie كانت gamda gedan",
    )
    st.caption("Examples")
    with st.container(key="examples"):
        cols = st.columns(2)
        for i, ex in enumerate(EXAMPLES):
            cols[i % 2].button(ex, key=f"ex{i}", on_click=use, args=(ex,), width="stretch")

    available = [
        n
        for n in ("scratch", "separate", "multi", *[k for k in NAMES if k not in ("scratch", "separate", "multi")])
        if all(checkpoint(n, t).is_file() for t in (("tag", "sent") if n in PAIRED else ("joint",)))
    ]
    names = st.multiselect(
        "Compare models",
        available,
        default=[n for n in ["scratch"] if n in available] or available[:1],
        format_func=NAMES.get,
        on_change=invalidate_results,
        help="Pick several models to see where they agree and disagree.",
    )
    with st.expander("Batch analysis from a file"):
        st.caption("Upload a UTF-8 TXT file, or a CSV with a text column. The file replaces the typed sentence.")
        upload = st.file_uploader(
            "Optional batch • UTF-8 TXT or CSV with text column (replaces typed input)",
            type=["txt", "csv"],
            key=f"batch_{st.session_state.upload_version}",
            on_change=invalidate_results,
            label_visibility="collapsed",
        )
    if not upload:
        with st.expander("Tokenizer preview"):
            st.caption("Experimental v3 preview. Each checkpoint keeps the preprocessing it was trained with.")
            st.text(" ".join(map(preview, tokenize_v2(text)[:100])))

    with st.container(key="actions"):
        a, b = st.columns([2, 1])
        go = a.button("Analyze", key="analyze", type="primary", width="stretch",
                      disabled=not (text.strip() or upload) or not names)
        b.button("Clear", key="clear", width="stretch", on_click=use, args=("",))
    if not names:
        st.info("Choose at least one model to analyze.")
    if upload:
        st.caption("Using uploaded file. Clear or choose an example to return to text.")
    if go:
        st.session_state.pop("results", None)
        try:
            if not names:
                raise ValueError("Choose at least one model.")
            lines = parse(upload.name, upload.getvalue()) if upload else [text]
            with st.spinner("Running trained models…"):
                st.session_state.results = [r for name in names for r in compare(name, lines)]
            if not upload and text.strip():
                st.session_state.recent = ([text] + [t for t in st.session_state.recent if t != text])[:8]
        except torch.cuda.OutOfMemoryError:
            st.error("GPU memory is full. Close other GPU applications and retry with a smaller batch.")
        except (ValueError, OSError, UnicodeError) as ex:
            st.error(str(ex))

    if st.session_state.recent:
        with st.sidebar:
            st.divider()
            st.markdown("**Recent sentences**")
            for i, t in enumerate(st.session_state.recent):
                st.button(t if len(t) < 34 else t[:32] + "…", key=f"recent{i}", on_click=use, args=(t,))

    if "results" not in st.session_state:
        return
    st.divider()
    d = pd.DataFrame(st.session_state.results)
    rows = list(d.row.unique())
    devices = ", ".join(d.device.unique())
    st.sidebar.caption("Last analysis · " + devices)
    if len(rows) > 1:
        st.markdown('<div class="cs-h">Batch overview</div>', unsafe_allow_html=True)
        st.caption(f"{len(rows)} rows analyzed with {d.model.nunique()} model(s).")
        st.bar_chart(d.groupby(["model", "sentiment"]).size().unstack(fill_value=0))
    with st.expander("All results table", expanded=len(rows) > 1):
        summary = d[["row", "model", "device", "sentiment", *SENT, "ms", "truncated"]].copy()
        summary["model"] = summary.model.map(NAMES)
        st.dataframe(summary, hide_index=True)
        st.caption("Milliseconds per row exclude model loading. Scores are uncalibrated. Up to 100 tokens and 256 XLM-R pieces.")
        safe = d.copy()
        safe["normalized"] = safe.normalized.map(lambda x: "'" + x if x.startswith(("=", "+", "-", "@")) else x)
        st.download_button("Download CSV", safe.to_csv(index=False).encode("utf-8-sig"), "analysis.csv")
    if d.truncated.any():
        st.warning("Some inputs were truncated.")

    row = st.selectbox("Inspect row", rows) if len(rows) > 1 else rows[0]
    current = [r for r in st.session_state.results if r["row"] == row]
    st.markdown('<div class="cs-h">Result</div>', unsafe_allow_html=True)
    if len(current) > 1:
        verdicts = {NAMES[r["model"]]: str(r["sentiment"]) for r in current}
        if len(set(verdicts.values())) == 1:
            msg = f"All {len(current)} models agree: <b>{html.escape(next(iter(verdicts.values())).title())}</b>."
        else:
            msg = "Models disagree: " + ", ".join(f"{html.escape(k)} says <b>{html.escape(v.title())}</b>" for k, v in verdicts.items()) + "."
        st.markdown(f'<div class="cs-verdict">{msg}</div>', unsafe_allow_html=True)
        st.bar_chart(pd.DataFrame(current).set_index("model")[SENT], stack=False)
        tagged = [r for r in current if "labels" in r]
        if len(tagged) > 1 and all(r["words"] == tagged[0]["words"] for r in tagged):
            aligned = pd.DataFrame({NAMES[r["model"]]: r["labels"] for r in tagged})
            aligned.insert(0, "Disagree", aligned.nunique(axis=1) > 1)
            aligned.insert(0, "Token", tagged[0]["words"])
            with st.expander("Token by token agreement"):
                st.dataframe(aligned, hide_index=True)
        elif len(tagged) > 1:
            st.info("Different token boundaries. Inspect each model separately.")
        tabs = st.tabs([NAMES[r["model"]] for r in current])
        for tab, r in zip(tabs, current):
            with tab:
                _panel(st, pd, r, SENT)
    else:
        st.caption("Model: " + NAMES[current[0]["model"]])
        _panel(st, pd, current[0], SENT)


def render_assistant():
    from rag import answer, contextual, re
    import streamlit as st

    st.markdown('<div class="cs-h">Ask the assistant</div>', unsafe_allow_html=True)
    st.caption(
        "Runs locally with Qwen 2.5, TF-IDF and multilingual E5 (when installed) over APP_HELP.md."
    )
    for role, text in st.session_state.get("history", []):
        st.chat_message(role).write(text)
    opt_left, opt_right = st.columns(2, gap="large")
    with opt_left:
        retrieval = st.selectbox("Retrieval method", ["hybrid", "tfidf", "semantic"],
                                 format_func={"hybrid": "Hybrid (recommended)", "tfidf": "TF-IDF", "semantic": "Semantic E5"}.get)
    with opt_right:
        st.write("")
        compose = st.checkbox("Qwen synthesis and evidence check (slower)")
    q = st.text_input("Ask about running the app, the models or the results", max_chars=300, key="assistant_query",
                      placeholder="Example: How do I compare two models?")
    submitted = st.button("Ask", key="ask_assistant", type="primary")
    if submitted and q.strip():
        st.chat_message("user").write(q)
        with st.spinner("Searching the local guide…"):
            try:
                reply, hits, status = answer(
                    contextual(q, st.session_state.get("topic", "")), compose, method=retrieval
                )
            except (FileNotFoundError, OSError, ValueError) as exc:
                st.error(f"Assistant unavailable: {exc}. Verify the local E5 and Qwen model files.")
                return
            st.session_state["topic"] = (
                hits[0][0]["title"].split(" / ")[int(bool(re.search("[ء-ي]", q)))]
                if hits
                else ""
            )
        st.chat_message("assistant").write(reply)
        st.session_state["history"] = (
            st.session_state.get("history", []) + [("user", q), ("assistant", reply)]
        )[-12:]
        st.caption(f"Retrieval: {retrieval}. {status}")
        with st.expander("Retrieved sources", expanded=True):
            for entry, score in hits:
                st.write("APP_HELP.md — " + entry["title"] + f" ({score:.3f})")
                st.write(entry["ar"] if re.search("[ء-ي]", q) else entry["en"])


def render_annotation():
    from annotate_team import validate, TAGS, Counter, tokenize, re, SENT, compare, export
    import streamlit as st
    import pandas as pd

    st.set_page_config(page_title="Team annotation", layout="wide")
    st.markdown("<style>" + CSS + "</style>", unsafe_allow_html=True)
    _page_header(st, "Team annotation")
    mode = st.radio(
        "Stage", ["Collect", "Label", "Compare", "AI draft"], horizontal=True
    )
    folder = Path("data/team")
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "samples.jsonl"

    def read(p):
        return (
            [
                json.loads(line)
                for line in p.read_text(encoding="utf8").splitlines()
                if line.strip()
            ]
            if p.exists()
            else []
        )

    samples = read(path)

    def save(p, rows):
        tmp = p.with_suffix(".tmp")
        tmp.write_bytes(export(rows))
        tmp.replace(p)

    if mode == "AI draft":
        st.warning("Automatic suggestions for review only. Finish your independent labeling before opening the draft.")
        draft = read(folder / "AI_DRAFT.jsonl")
        if not draft:
            st.info("The draft has not been loaded.")
            st.stop()
        st.write("Number of samples", len(draft))
        st.write(dict(Counter(a["sentiment"] for a in draft)))
        by_id = {r["sample_id"]: r for r in draft}
        sid = st.selectbox("Sample ID", list(by_id))
        rec = by_id[sid]
        st.write(rec["text"])
        st.write("Suggested label", rec["sentiment"])
        st.dataframe(
            pd.DataFrame(
                {field: rec[field] for field in ["tokens", "normalized", "tags"]}
            ),
            hide_index=True,
        )
        st.caption(rec["source_ref"])
        st.download_button("Download AI draft", export(draft), "AI_DRAFT.jsonl")
        st.stop()
    if mode == "Collect":
        st.caption(
            "Use public text only. Remove personal names, handles and private numbers before saving."
        )
        with st.form("new", clear_on_submit=False):
            ref = st.text_input("Internal source code")
            text = st.text_area("One comment")
            if st.form_submit_button("Save sample"):
                if re.search(r"@|https?://|\d{7,}", text):
                    st.error("Check privacy: remove identifiers and links.")
                    st.stop()
                row = dict(
                    sample_id=f"S{len(samples)+1:04}",
                    source_ref=ref,
                    tokens=tokenize(text),
                    split="team_test",
                )
                validate(samples + [row])
                samples.append(row)
                save(path, samples)
                st.success(row["sample_id"])
        st.write("Number of samples", len(samples))
        if samples:
            st.download_button(
                "Download samples without labels", export(samples), "samples.jsonl"
            )
    elif mode == "Label":
        upload = st.file_uploader("Samples file (if you work from a different machine)", type="jsonl")
        if upload:
            samples = [
                json.loads(x) for x in upload.getvalue().splitlines() if x.strip()
            ]
            validate(samples)
        if any("tags" in row or "sentiment" in row for row in samples):
            st.error("Upload samples.jsonl without labels.")
            st.stop()
        if not samples:
            st.info("Start by collecting samples, or upload the samples file.")
            st.stop()
        name = st.text_input(
            "Annotator code (English letters and digits), or FINAL after resolving disagreements"
        )
        if not re.fullmatch("[A-Za-z0-9_-]{1,32}", name):
            st.stop()
        if name.upper() == "AI_DRAFT":
            st.error("Choose an independent member code.")
            st.stop()
        dest = folder / ("labels_" + name + ".jsonl")
        done = {r["sample_id"]: r for r in read(dest)}
        by_id = {r["sample_id"]: r for r in samples}
        if any(
            k not in by_id or by_id[k]["tokens"] != r["tokens"] for k, r in done.items()
        ):
            st.error("This code is already used for a different sample set.")
            st.stop()
        sid = st.selectbox("Sample", list(by_id))
        row = by_id[sid]
        words = row["tokens"]
        prior = done.get(sid, {})
        st.write(" ".join(words))
        with st.form(name + sid):
            frame = pd.DataFrame(
                dict(
                    token=words,
                    language=prior.get("tags", [""] * len(words)),
                    normalized=prior.get("normalized", words),
                )
            )
            edited = st.data_editor(
                frame,
                disabled=["token"],
                column_config={
                    "language": st.column_config.SelectboxColumn(
                        options=TAGS, required=True
                    )
                },
                key=name + sid + "grid",
            )
            sent = st.radio(
                "Sentiment",
                SENT,
                index=SENT.index(prior["sentiment"]) if prior else None,
                horizontal=True,
                key=name + sid + "sent",
            )
            dialect = st.text_input(
                "Dialect",
                value=prior.get("dialect", "unknown"),
                key=name + sid + "dialect",
            )
            if st.form_submit_button("Save labels"):
                if (
                    not sent
                    or not edited.language.isin(TAGS).all()
                    or not all(
                        isinstance(w, str) and w.strip() for w in edited.normalized
                    )
                ):
                    st.error("Complete the word labels, sentiment and normalization.")
                else:
                    done[sid] = dict(
                        row,
                        annotator=name,
                        tags=edited.language.tolist(),
                        normalized=edited.normalized.tolist(),
                        sentiment=sent,
                        dialect=dialect,
                    )
                    save(dest, list(done.values()))
                    st.success("Saved.")
        st.write(len(done), "/", len(samples))
        if len(done) == len(samples):
            st.download_button(
                "Download labels", export(list(done.values())), dest.name
            )
    else:
        files = st.file_uploader(
            "Upload two files from different annotators", type="jsonl", accept_multiple_files=True
        )
        if len(files) == 2:
            scores, diff = compare(
                *[
                    [json.loads(x) for x in f.getvalue().splitlines() if x.strip()]
                    for f in files
                ]
            )
            st.write("Cohen’s kappa", scores)
            st.write("Number of disagreements", len(diff))
            if diff:
                st.dataframe(diff)
            st.download_button(
                "Download comparison result",
                json.dumps(
                    dict(kappa=scores, differences=diff), ensure_ascii=False
                ).encode(),
                "agreement.json",
            )



def main():
    """Interactive local demo. Run with python -m streamlit run app.py"""

    from pathlib import Path
    import streamlit as st
    import torch
    from data_utils import batch, normalize, tokenize, TAGS, SENT
    from models import Scratch, Pretrained
    from franco import normalize_v2, tokenize_v2

    st.set_page_config(page_title="CodeSwitch AI", page_icon="🗣️", layout="wide")
    st.markdown("<style>" + CSS + "</style>", unsafe_allow_html=True)
    BASE = "pretrained/xlm-roberta-base"
    torch.set_num_threads(2)
    st.sidebar.markdown(
        '<div class="cs-brand">CodeSwitch AI</div>'
        '<div class="cs-brand-sub">Arabic, English and Franco</div>',
        unsafe_allow_html=True,
    )
    section = st.sidebar.radio("Workspace", ["Analyze", "App assistant", "Research"])
    if section != "Analyze":
        st.session_state.pop("results", None)
    st.sidebar.divider()
    st.sidebar.caption("Neural models: " + (torch.cuda.get_device_name(0) + " (CUDA)" if torch.cuda.is_available() else "CPU"))
    st.sidebar.caption("TF-IDF: CPU")
    if section != "Analyze":
        _page_header(st, section)
    if section == "App assistant":
        render_assistant()
        st.stop()
    if section == "Research":
        import pandas as pd

        root = Path("outputs/research")
        results = Path("outputs/option1")
        if (results / "scores.csv").exists():
            st.subheader("Option 1 · Matched test results")
            scores = pd.read_csv(results / "scores.csv")
            st.caption("Macro-F1 on common word positions and the same sentiment test sentences. Full uses normalization and character features.")
            st.dataframe(scores.round(4), hide_index=True)
            with st.expander("Where do the models fail?"):
                st.caption("Switches use reference tags. Sentence boundaries and dialect cues are estimates. Small groups have fewer than 30 examples.")
                for task in ("tokens", "sentiment"):
                    st.markdown('<div class="cs-h sub">' + task.title() + " errors and examples</div>", unsafe_allow_html=True)
                    st.dataframe(pd.read_csv(results / (task+"_errors.csv")).round(4),hide_index=True)
                    st.dataframe(pd.read_csv(results / (task+"_examples.csv")),hide_index=True)
        st.subheader("Sentiment robustness")
        with st.expander("Statistical tests, transfer and performance"):
            for file in [
                "matched_scores",
                "retrieval_methods",
                "arabizi_independent",
                "research/paired",
                "zero_shot",
                "cost",
                "additional",
                "suite/scores",
                "guide_holdout",
            ]:
                path = Path("outputs", file + ".csv")
                if path.exists():
                    st.markdown('<div class="cs-h sub">' + file.replace("_", " ").replace("/", " / ").capitalize() + "</div>", unsafe_allow_html=True)
                    st.dataframe(pd.read_csv(path), hide_index=True)
            st.caption(
                "Paired bootstrap intervals refer to macro-F1. McNemar tests classification correctness. Timing varies by machine."
            )

        if (root / "expanded.csv").exists():
            d = pd.read_csv(root / "expanded.csv")
            metric = st.radio("Measure", ["macro_f1", "flip", "errors"], horizontal=True)
            st.line_chart(d.pivot_table(index="rate", columns="model", values=metric))
            st.caption(
                "Fraction of eligible words replaced • mean across three seeds • 350 ASTD tweets"
            )
            st.download_button("Download runs", d.to_csv(index=False), "runs.csv")
            with st.expander("Tunisian transfer • binary vs three classes"):
                st.dataframe(pd.read_csv(root / "transfer.csv"), hide_index=True)

        st.caption(
            "TUNIZI • Fourati et al. • https://github.com/chaymafourati/TUNIZI-Sentiment-Analysis-Tunisian-Arabizi-Dataset"
        )
        with st.expander("External Franco evaluation • 300 comments"):
            import json

            examples = [
                json.loads(line)
                for line in Path("data/franco_external.jsonl")
                .read_text(encoding="utf8")
                .splitlines()
            ]
            st.dataframe(
                pd.DataFrame(
                    [
                        {
                            "Source row": r["line"],
                            "Text": " ".join(r["tokens"]),
                            "Reference": r["sentiment"],
                        }
                        for r in examples
                    ]
                ),
                hide_index=True,
            )
        st.caption(
            "Rates refer to eligible dictionary words. Replacements may change meaning. Three seeds per rate. Source labels are retained."
        )
        if (root / "robustness.png").exists():
            st.image(str(root / "robustness.png"))
        for filename in ("robustness", "sentiment_dialects", "switch_errors"):
            file = root / (filename + ".csv")
            if file.exists():
                st.markdown('<div class="cs-h sub">' + filename.replace("_", " ").capitalize() + "</div>", unsafe_allow_html=True)
                st.dataframe(pd.read_csv(file), hide_index=True)
        st.caption(
            "TUNIZI has positive and negative references only. Neutral predictions count as misses. Egyptian cues and punctuation boundaries are estimates."
        )
        st.stop()




    render()


if __name__ == "__main__":
    dispatch()

