import streamlit as st, pandas as pd, numpy as np, requests, datetime
st.set_page_config(page_title="Stock Risk Checker", page_icon="📉", layout="wide")
st.title("📉 Stock Risk Checker")
st.caption("Kitna gir sakta hai, kitna badh sakta hai — purane data se. By Himanshu Singh, PGDM Securities Markets, NISM.")
POPULAR=["RELIANCE","TCS","HDFCBANK","INFY","SBIN","TATAMOTORS","ITC","LT","BHARTIARTL","MARUTI","SUNPHARMA","TITAN","ADANIENT","BAJFINANCE","HCLTECH","WIPRO","ONGC","NTPC","POWERGRID","COALINDIA"]
st.write("Koi bhi NSE stock ka symbol likho — jaise RELIANCE, ZOMATO, SUZLON, PAYTM. Company ka naam nahi, symbol.")
cols=st.columns(3); symbols=[]
defaults=["RELIANCE","TCS",""]
for i in range(3):
    s=cols[i].text_input(f"Stock {i+1} symbol", value=defaults[i], placeholder="jaise INFY").strip().upper()
    if s: symbols.append(s)
st.caption("Popular: " + ", ".join(POPULAR))
years=st.slider("Kitne saal ka data?",1,10,5)
@st.cache_data(ttl=3600)
def fetch(sym,years):
    end=int(datetime.datetime.now().timestamp()); start=end-years*365*86400
    res=None
    for suffix in (".NS",".BO",""):
        url=f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}{suffix}?period1={start}&period2={end}&interval=1d"
        r=requests.get(url,headers={"User-Agent":"Mozilla/5.0"},timeout=20)
        if r.status_code==200 and r.json().get("chart",{}).get("result"):
            res=r.json()["chart"]["result"][0]; break
    if res is None: raise ValueError(sym)
    df=pd.DataFrame({"Date":pd.to_datetime(res["timestamp"],unit="s"),"Close":res["indicators"]["quote"][0]["close"]}).dropna()
    return df
def stats(df):
    ret=df["Close"].pct_change().dropna()
    ann_ret=(df["Close"].iloc[-1]/df["Close"].iloc[0])**(252/len(df))-1
    vol=ret.std()*np.sqrt(252)
    peak=df["Close"].cummax(); dd=(df["Close"]/peak-1).min()
    worst=ret.nsmallest(5).mean(); best=ret.nlargest(5).mean()
    sharpe=(ann_ret-0.065)/vol if vol else 0
    return ann_ret,vol,dd,worst,best,sharpe
if symbols:
    rows=[]; chart=pd.DataFrame()
    for sym in symbols:
        try:
            df=fetch(sym,years); a,v,dd,w,b,sh=stats(df)
            rows.append({"Stock":sym,"Price ₹":round(df["Close"].iloc[-1],2),"Saal ka return %":round(a*100,1),"Risk (volatility) %":round(v*100,1),"Sabse badi girawat %":round(dd*100,1),"Bure din avg %":round(w*100,2),"Achhe din avg %":round(b*100,2),"Sharpe":round(sh,2)})
            chart[sym]=df.set_index("Date")["Close"]/df["Close"].iloc[0]*100
        except Exception as e:
            st.error(f"{sym} ka data nahi mila. Symbol check karo.")
    if rows:
        st.subheader("Compare karo")
        st.dataframe(pd.DataFrame(rows),use_container_width=True,hide_index=True)
        st.subheader("₹100 lagaya hota to?")
        st.line_chart(chart)
        st.info("Girawat = sabse upar se sabse neeche tak ki sabse badi girna. Volatility zyada matlab upar-neeche zyada. Ye salah nahi hai, sirf purana data hai.")
st.markdown("---\nMade by **Himanshu Singh** · PGDM Securities Markets, NISM · [LinkedIn](https://www.linkedin.com/in/himanshusingh1602/)")
