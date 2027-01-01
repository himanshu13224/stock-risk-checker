import streamlit as st, pandas as pd, numpy as np, requests, datetime

st.set_page_config(page_title="Stock Risk Checker", page_icon="📉", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800;900&family=JetBrains+Mono:wght@500;700&display=swap');
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
.stApp {
  background:
    radial-gradient(900px 420px at 12% -10%, rgba(45,212,191,.28), transparent 60%),
    radial-gradient(800px 380px at 92% -6%, rgba(167,139,250,.26), transparent 60%),
    radial-gradient(700px 500px at 50% 115%, rgba(245,158,11,.14), transparent 60%),
    #05070d;
  color: #eef4ff;
}
.stApp::before {
  content: ""; position: fixed; inset: 0; pointer-events: none;
  background:
    linear-gradient(rgba(255,255,255,.035) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255,255,255,.035) 1px, transparent 1px);
  background-size: 36px 36px;
  mask-image: radial-gradient(ellipse at 50% 0%, black 30%, transparent 78%);
}
.block-container { max-width: 1180px; padding-top: 1.2rem; position: relative; }
#MainMenu, footer, header { visibility: hidden; }
.ticker { overflow: hidden; white-space: nowrap; border-bottom: 1px solid rgba(255,255,255,.1);
  padding-bottom: 10px; font-family: 'JetBrains Mono', monospace; font-size: 12px; color: #9fb3c8; }
.ticker span { display: inline-block; animation: tick 26s linear infinite; }
@keyframes tick { to { transform: translateX(-50%); } }
.up { color: #34d399; } .dn { color: #fb7185; }
.hero { padding: 26px 4px 8px; }
.kicker { font-size: 11px; letter-spacing: .22em; text-transform: uppercase; color: #5eead4; font-weight: 700; }
.hero h1 { font-size: clamp(40px, 6vw, 68px); font-weight: 900; letter-spacing: -.035em; line-height: 1.02; margin: 8px 0; color: #eef4ff; }
.hero h1 i { font-style: normal; background: linear-gradient(90deg,#2dd4bf,#a78bfa,#fbbf24);
  -webkit-background-clip: text; background-clip: text; color: transparent; }
.hero p { color: #a9bcd3; font-size: 16px; max-width: 640px; line-height: 1.55; }
.chips { display: flex; gap: 8px; flex-wrap: wrap; margin: 14px 0 4px; }
.chip { font-size: 12px; padding: 6px 11px; border-radius: 999px; color: #99f6e4;
  background: rgba(45,212,191,.1); border: 1px solid rgba(45,212,191,.35); }
.chip.v { color: #ddd6fe; background: rgba(167,139,250,.12); border-color: rgba(167,139,250,.4); }
.chip.a { color: #fde68a; background: rgba(245,158,11,.1); border-color: rgba(245,158,11,.4); }
div[data-testid="stTextInput"] div[data-baseweb="input"],
div[data-testid="stTextInput"] div[data-baseweb="base-input"] {
  background: rgba(0,0,0,.55) !important; border: 1px solid rgba(94,234,212,.4) !important;
  border-radius: 14px !important;
}
div[data-testid="stTextInput"] input {
  background: transparent !important; color: #eef4ff !important;
  font-family: 'JetBrains Mono', monospace; font-size: 17px; font-weight: 700;
  letter-spacing: .06em; padding: 12px 14px;
}
div[data-testid="stTextInput"] input::placeholder { color: #5f748e !important; }
div[data-testid="stTextInput"] div[data-baseweb="input"]:focus-within {
  border-color: #2dd4bf !important; box-shadow: 0 0 0 3px rgba(45,212,191,.22) !important; }
div[data-testid="stTextInput"] label, div[data-testid="stSlider"] label {
  color: #93a7bf !important; font-size: 11px !important; letter-spacing: .16em; text-transform: uppercase; font-weight: 700; }
div[data-testid="stSlider"] [role="slider"] { background: #2dd4bf !important; box-shadow: 0 0 14px rgba(45,212,191,.7); }
.card { background: linear-gradient(160deg, rgba(255,255,255,.09), rgba(255,255,255,.03));
  border: 1px solid rgba(255,255,255,.12); border-radius: 20px; padding: 18px;
  box-shadow: 0 18px 44px rgba(0,0,0,.4); transition: transform .25s, border-color .25s; height: 100%; }
.card:hover { transform: translateY(-4px); border-color: rgba(45,212,191,.55); }
.card .sym { font-family: 'JetBrains Mono', monospace; font-size: 13px; letter-spacing: .14em; color: #5eead4; font-weight: 700; }
.card .price { font-size: 34px; font-weight: 900; letter-spacing: -.02em; margin: 4px 0 2px; }
.card .tag { display: inline-block; font-size: 11px; font-weight: 700; padding: 4px 10px; border-radius: 999px; margin: 6px 0 12px; }
.tag.good { color: #6ee7b7; background: rgba(52,211,153,.12); border: 1px solid rgba(52,211,153,.4); }
.tag.mid  { color: #fde68a; background: rgba(245,158,11,.12); border: 1px solid rgba(245,158,11,.4); }
.tag.risky{ color: #fda4af; background: rgba(251,113,133,.12); border: 1px solid rgba(251,113,133,.4); }
.mgrid { display: grid; grid-template-columns: 1fr 1fr; gap: 9px; }
.m { background: rgba(0,0,0,.32); border: 1px solid rgba(255,255,255,.08); border-radius: 13px; padding: 10px; }
.m .lab { font-size: 9.5px; letter-spacing: .15em; text-transform: uppercase; color: #93a7bf; }
.m b { display: block; font-size: 18px; margin-top: 3px; }
.pos { color: #34d399; } .neg { color: #fb7185; } .amber { color: #fbbf24; } .vio { color: #c4b5fd; }
h2, h3 { color: #eef4ff !important; letter-spacing: -.02em; }
div[data-testid="stDataFrame"] { border: 1px solid rgba(255,255,255,.12); border-radius: 16px; overflow: hidden; }
div[data-testid="stAlert"] { border-radius: 16px; }
.foot { color: #7e93ad; font-size: 13px; padding: 18px 0 8px; border-top: 1px solid rgba(255,255,255,.1); margin-top: 26px; }
.foot a { color: #5eead4; text-decoration: none; }
.popular { font-family: 'JetBrains Mono', monospace; font-size: 11.5px; color: #7e93ad; line-height: 1.7; }
</style>
""", unsafe_allow_html=True)

TICKER = ("NIFTY <b class='up'>▲</b> &nbsp;·&nbsp; BANKNIFTY &nbsp;·&nbsp; INDIA VIX &nbsp;·&nbsp; "
          "RELIANCE &nbsp;·&nbsp; TCS &nbsp;·&nbsp; HDFCBANK &nbsp;·&nbsp; INFY &nbsp;·&nbsp; SBIN &nbsp;·&nbsp; "
          "TATAMOTORS &nbsp;·&nbsp; TITAN &nbsp;·&nbsp; ADANIENT &nbsp;·&nbsp; BAJFINANCE &nbsp;·&nbsp; "
          "Kitna gir sakta hai, kitna badh sakta hai — purane data se &nbsp;·&nbsp; ")
st.markdown(f"<div class='ticker'><span>{TICKER * 2}</span></div>", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
  <div class="kicker">Risk desk · NSE / BSE</div>
  <h1>Stock <i>Risk</i> Checker</h1>
  <p>Koi bhi stock daalo. Dekho uska return, risk, sabse badi girawat aur Sharpe —
     3 stock ek saath compare karke. Salah nahi, sirf purana data, saaf shabdon me.</p>
  <div class="chips">
    <span class="chip">Koi bhi NSE symbol</span>
    <span class="chip v">3 stock compare</span>
    <span class="chip a">Sabse badi girawat</span>
    <span class="chip">₹100 growth graph</span>
  </div>
</div>
""", unsafe_allow_html=True)

POPULAR = ["RELIANCE", "TCS", "HDFCBANK", "INFY", "SBIN", "TATAMOTORS", "ITC", "LT",
           "BHARTIARTL", "MARUTI", "SUNPHARMA", "TITAN", "ADANIENT", "BAJFINANCE",
           "HCLTECH", "WIPRO", "ONGC", "NTPC", "POWERGRID", "COALINDIA"]

cols = st.columns(3)
symbols = []
defaults = ["RELIANCE", "TCS", ""]
for i in range(3):
    s = cols[i].text_input(f"Stock {i+1} symbol", value=defaults[i],
                           placeholder="jaise ZOMATO, SUZLON, PAYTM").strip().upper()
    if s:
        symbols.append(s)
st.markdown(f"<div class='popular'>Popular: {' · '.join(POPULAR)}</div>", unsafe_allow_html=True)
years = st.slider("Kitne saal ka data?", 1, 10, 5)


@st.cache_data(ttl=3600)
def fetch(sym, years):
    end = int(datetime.datetime.now().timestamp())
    start = end - years * 365 * 86400
    res = None
    for suffix in (".NS", ".BO", ""):
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}{suffix}?period1={start}&period2={end}&interval=1d"
        r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=20)
        if r.status_code == 200 and r.json().get("chart", {}).get("result"):
            res = r.json()["chart"]["result"][0]
            break
    if res is None:
        raise ValueError(sym)
    df = pd.DataFrame({
        "Date": pd.to_datetime(res["timestamp"], unit="s"),
        "Close": res["indicators"]["quote"][0]["close"],
    }).dropna()
    return df


def stats(df):
    ret = df["Close"].pct_change().dropna()
    ann_ret = (df["Close"].iloc[-1] / df["Close"].iloc[0]) ** (252 / len(df)) - 1
    vol = ret.std() * np.sqrt(252)
    peak = df["Close"].cummax()
    dd = (df["Close"] / peak - 1).min()
    worst = ret.nsmallest(5).mean()
    best = ret.nlargest(5).mean()
    sharpe = (ann_ret - 0.065) / vol if vol else 0
    return ann_ret, vol, dd, worst, best, sharpe


def risk_tag(vol, dd):
    if vol < 0.22 and dd > -0.35:
        return "good", "Risk kam raha hai"
    if vol < 0.35 and dd > -0.55:
        return "mid", "Risk beech ka hai"
    return "risky", "Risk zyada raha hai"


if symbols:
    rows, cards, chart = [], [], pd.DataFrame()
    for sym in symbols:
        try:
            df = fetch(sym, years)
            a, v, dd, w, b, sh = stats(df)
            price = df["Close"].iloc[-1]
            rows.append({
                "Stock": sym, "Price ₹": round(price, 2),
                "Saal ka return %": round(a * 100, 1),
                "Risk (volatility) %": round(v * 100, 1),
                "Sabse badi girawat %": round(dd * 100, 1),
                "Bure din avg %": round(w * 100, 2),
                "Achhe din avg %": round(b * 100, 2),
                "Sharpe": round(sh, 2),
            })
            cards.append((sym, price, a, v, dd, w, b, sh))
            chart[sym] = df.set_index("Date")["Close"] / df["Close"].iloc[0] * 100
        except Exception:
            st.error(f"{sym} ka data nahi mila. Symbol check karo — company ka naam nahi, NSE symbol likho.")

    if cards:
        st.subheader("Ek nazar me")
        ccols = st.columns(len(cards))
        for col, (sym, price, a, v, dd, w, b, sh) in zip(ccols, cards):
            cls, tag = risk_tag(v, dd)
            ret_cls = "pos" if a >= 0 else "neg"
            col.markdown(f"""
            <div class="card">
              <div class="sym">{sym}</div>
              <div class="price">₹{price:,.2f}</div>
              <span class="tag {cls}">{tag}</span>
              <div class="mgrid">
                <div class="m"><span class="lab">Saal ka return</span><b class="{ret_cls}">{a*100:+.1f}%</b></div>
                <div class="m"><span class="lab">Risk (volatility)</span><b class="amber">{v*100:.1f}%</b></div>
                <div class="m"><span class="lab">Sabse badi girawat</span><b class="neg">{dd*100:.1f}%</b></div>
                <div class="m"><span class="lab">Sharpe</span><b class="vio">{sh:.2f}</b></div>
                <div class="m"><span class="lab">Bure din avg</span><b class="neg">{w*100:.2f}%</b></div>
                <div class="m"><span class="lab">Achhe din avg</span><b class="pos">+{b*100:.2f}%</b></div>
              </div>
            </div>
            """, unsafe_allow_html=True)

        st.subheader("Compare karo")
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

        st.subheader("₹100 lagaya hota to?")
        st.line_chart(chart, color=["#2dd4bf", "#a78bfa", "#fbbf24"][:len(chart.columns)])
        st.info("Girawat = sabse upar se sabse neeche tak ki sabse badi girna. "
                "Volatility zyada matlab upar-neeche zyada. Sharpe zyada matlab risk ke hisaab se return behtar raha. "
                "Ye salah nahi hai, sirf purana data hai.")

st.markdown("""
<div class="foot">Made by <b>Himanshu Singh</b> · PGDM Securities Markets, NISM ·
<a href="https://www.linkedin.com/in/himanshusingh1602/">LinkedIn</a></div>
""", unsafe_allow_html=True)
