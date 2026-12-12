"""Audit original definitions before integrating the survey and fixed annual observations."""
from urllib.request import urlopen
import re
import html
import xlrd
import subprocess
import shutil


def review():
    root='https://pages.stern.nyu.edu/~adamodar/pc/'
    for path in ('datasets/pedata.xls','archives/pedata25.xls','archives/pedata16.xls','datasets/margin.xls','datasets/histgr.xls'):
        try:
            book=xlrd.open_workbook(file_contents=urlopen(root+path,timeout=18).read())
            first=book.sheet_by_index(0)
            rows=[r for r in first.get_rows()]
            rows=[[c.value for c in r[:12]] for r in rows[:18]]
            print('::notice::'+path+' '+str(book.sheet_names()[:4])+' '+str(rows)[:1500].replace('%','%25'))
        except Exception as exc:
            print('::notice::'+path+' '+str(exc)[:150])
    source='https://www.philadelphiafed.org/'
    page=urlopen(source+'surveys-and-data/cprof').read().decode()
    text=' '.join(html.unescape(re.sub('<[^>]*>', ' ',page)).split())
    i=text.find('Billions of dollars')
    print('::notice::CPROF '+text[i:i+390])
    folder=source+'-/media/FRBP/Assets/Surveys-And-Data/survey-of-professional-forecasters/'
    if shutil.which('pdftotext'):
        data=urlopen(folder+'spf-documentation.pdf').read()
        text=' '.join(subprocess.check_output(['pdftotext','-layout','-','-'],input=data).decode().split())
        print('::notice::'+str(re.findall(r'.{0,80}(?:CPROFA|CPROFB|corporate profits after tax|current calendar year).{0,150}',text,re.I)[:10]).replace('%','%25'))
    calendar=urlopen(folder+'spf-release-dates.txt').read().decode('latin1')
    pos=calendar.find('2026')
    print('::notice::'+repr(calendar[pos-260:pos+280]))
