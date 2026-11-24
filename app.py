
import io, re, html
from urllib.parse import quote, urlparse, urljoin
import requests, streamlit as st
from bs4 import BeautifulSoup
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.enums import TA_LEFT

st.set_page_config(page_title="Free Business Research Agent", page_icon="🔎")
st.title("🔎 Business Research Agent")
st.caption("Free local AI via Ollama • public web research • downloadable PDF")
UA={"User-Agent":"Mozilla/5.0 (compatible; ResearchBrief/1.0)"}
def search(q):
    try:
        r=requests.get("https://www.google.com/search",params={"q":q},headers=UA,timeout=12)
        r.raise_for_status()
        soup=BeautifulSoup(r.text,"html.parser")
        found=[]
        for a in soup.select("a"):
            href=a.get("href","")
            if href.startswith("/url?q="): href=href.split("/url?q=",1)[1].split("&",1)[0]
            if href.startswith("http") and "google." not in urlparse(href).netloc and len(a.get_text(" ",strip=True))>15:
                found.append((a.get_text(" ",strip=True)[:140],href))
        return list(dict(((u,(t,u)) for t,u in found)).values())[:6]
    except requests.RequestException:
        return []
def page(url):
    try:
        r=requests.get(url,headers=UA,timeout=12)
        r.raise_for_status()
        if "text/html" not in r.headers.get("Content-Type","text/html"): return ""
        s=BeautifulSoup(r.text[:600000],"html.parser")
        for t in s(["script","style","nav","footer","header"]): t.decompose()
        return " ".join(s.stripped_strings)[:3500]
    except requests.RequestException:
        return ""
def analyze(company, sources):
    evidence="\n\n".join(f"Source {i+1}: {u}\n{txt}" for i,(u,txt) in enumerate(sources))
    prompt=f"""Write a concise, professional business research report on {company}.
Only assert factual claims supported by the supplied evidence. Distinguish assumptions and unknowns.
Use these sections: Overview; Products or services; Customers; Online presence; Three growth opportunities; Verification gaps; Sources.
For each growth opportunity explain the rationale and label it as a recommendation, not a verified company fact.
Cite source numbers [1], [2] in factual claims. Do not invent financials or social accounts.
Evidence:\n{evidence[:13500]}"""
    resp=requests.post("http://localhost:11434/api/generate",
        json={"model":"llama3.2","prompt":prompt,"stream":False,"options":{"temperature":0.2}},
        timeout=240)
    resp.raise_for_status()
    return resp.json().get("response","No response received.")
def pdf_bytes(report):
    buf=io.BytesIO()
    doc=SimpleDocTemplate(buf,pagesize=(595,842),rightMargin=42,leftMargin=42,topMargin=42,bottomMargin=42)
    styles=getSampleStyleSheet()
    story=[]
    for line in report.splitlines():
        line=line.strip()
        if not line: story.append(Spacer(1,8));continue
        safe=html.escape(line)
        if line.startswith("#"):
            story.append(Paragraph(safe.lstrip("# "),styles["Heading2"]))
        else:
            story.append(Paragraph(safe,styles["BodyText"]))
            story.append(Spacer(1,5))
    doc.build(story)
    return buf.getvalue()
company=st.text_input("Company name",placeholder="e.g. Nike")
website=st.text_input("Official website (optional but recommended)",placeholder="https://www.nike.com")
if st.button("Research company",type="primary"):
    if not company.strip(): st.error("Enter a company name.")
    else:
        with st.spinner("Collecting public evidence and asking local Ollama..."):
            links=[]
            if website.strip():
                u=website.strip()
                if not u.startswith(("http://","https://")):u="https://"+u
                links.append(("Official website (user supplied)",u))
            links+=search(company+" company official website products customers")
            links+=search(company+" business company about products")
            seen=set(); sources=[]
            for title,url in links:
                if url in seen: continue
                seen.add(url)
                txt=page(url)
                if txt: sources.append((url,txt))
                if len(sources)>=5:break
            if not sources:
                st.error("Could not retrieve public webpages. Enter a working official website and retry.")
            else:
                try:
                    report=analyze(company,sources)
                    st.session_state["report"]=report
                    st.session_state["company"]=company
                    st.session_state["sources"]=sources
                except requests.RequestException as e:
                    st.error("Ollama is not reachable or the model is missing. Run `ollama pull llama3.2` and ensure Ollama is running. Details: "+str(e))
if st.session_state.get("report"):
    st.markdown(st.session_state["report"])
    st.download_button("Download PDF",pdf_bytes(st.session_state["report"]),"business_research_report.pdf","application/pdf")
    with st.expander("Web sources retrieved"):
        for url,txt in st.session_state["sources"]:st.write(url)
    st.warning("Review all citations and claims before submitting. Public search and page extraction can be incomplete.")
