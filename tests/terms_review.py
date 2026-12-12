"""Public policies only. Never fetch financial series."""
import html,re,sys,urllib.request
def read(url):
    raw=urllib.request.urlopen(url,timeout=16).read().decode('utf8','ignore')
    text=html.unescape(re.sub('<[^>]*>',' ',re.sub('(?is)<(script|style).*?</\\1>','',raw)))
    return ' '.join(text.split())
def notice(s):
    print('::notice::'+s.replace('%','%25'))
if len(sys.argv)==1:
    text=read('https://fred.stlouisfed.org/legal/')
    # Review all sections, report headings and relevant clauses only.
    notice(str(len(text))+' '+str(re.findall(r'(?:[IVX]+\.|Additional Terms|Updated|Effective Date|Last Modified).{0,85}',text)))
    for match in list(re.finditer('(?i)archiving|storing|caching|redistribution|incorporation into|permitted use|additional terms of use for the fred',text))[:25]:
        print(match.start(),text[match.start()-120:match.end()+200])
    blocks=re.findall(r'(?i).{0,380}(?:archiving|storing|caching|redistribution|incorporation into|additional terms of use for the fred).{0,490}',text)
    for i in range(0,min(27,len(blocks)),3):notice(' '.join(blocks[i:i+3]))
else:
    for url in ['https://home.treasury.gov/footer/website-policies-and-notices','https://home.treasury.gov/footer/privacy-act-and-privacy-impact-assessments','https://fiscaldata.treasury.gov/api-documentation/','https://www.federalreserve.gov/disclaimer.htm','https://www.bea.gov/about/policies-and-information','https://www.bea.gov/help/faq/129','https://www.dol.gov/general/aboutdol/copyright','https://www.bls.gov/bls/linksite.htm','https://www.bls.gov/developers/termsOfService.htm','https://www.newyorkfed.org/privacy/termsofuse']:
        try:
            s=read(url)
            notice(url+' '+s[:70]+' '+' '.join(re.findall('(?i).{0,65}(?:public domain|redistribut|copyright|licensed|attribution|terms of service|limitations|personal use).{0,160}',s)[:5]))
        except Exception as e:notice(url+' '+str(e))
