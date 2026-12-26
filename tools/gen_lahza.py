# Builds lahza.html (Lahzat Kaif only: no login, no stamps, no signatures) from index.html.
# Run from the repo root after any change to index.html:  python3 tools/gen_lahza.py
import re, time
t = open('index.html', encoding='utf8').read()
def rep(o, n, cnt=1):
    global t
    assert t.count(o) == cnt, (o[:70], t.count(o)); t = t.replace(o, n)
def sub(p, n, cnt=1, flags=re.S):
    global t
    t, k = re.subn(p, lambda m: n, t, flags=flags); assert k == cnt, (p[:70], k)

# head
sub(r'<title>[^<]*</title>', '<title>خطابات لحظة كيف</title>\n<meta name="robots" content="noindex,nofollow">')
rep('<link rel="manifest" href="manifest.webmanifest">\n', '')
sub(r'<script src="https://www\.gstatic\.com/firebasejs/[^\n]*\n', '', 3)
rep('منشئ الخطابات الرسمية</h1>', 'خطابات لحظة كيف</h1>')
rep('<small>اختر الشركة ونوع الخطاب ثم نزّله PDF</small>', '')
sub(r'(?<=alt=""><div>)منشئ الخطابات الرسمية(?=</div></div>)', 'خطابات لحظة كيف')

# login and database out
sub(r'<div class="gate" id="gate" hidden>.*?</form>\s*</div>\n', '')
sub(r'const FIREBASE_CONFIG = \{[^\n]*\n', 'const FIREBASE_CONFIG = null;\n')
rep("'ltr_'+k", "'lhz_'+k", 2)          # keep this page's drafts apart from the main app's

# only the Lahzat Kaif letterhead; no stamps, no signatures
m = re.search(r'const ASSETS = \{[^\n]*\n', t)
bg3 = re.search(r'"bg3": "data:[^"]+"', m.group(0)).group(0)
t = t.replace(m.group(0), 'const ASSETS = {' + bg3 + '};\n')
for c in ('mama', 'shumukh', 'qahtani', 'balance', 'haneeth'): sub(r"  \{id:'%s', name:[^\n]*\n" % c, '')
rep('stamp:URLS.stamp_lahza', "stamp:''")
for s in ('najeeb', 'nashri'): sub(r"  \{id:'%s', label:[^\n]*\n" % s, '')

# templates: drop the other company's, and every default that belongs to a real employee
a = t.index('const BUILTIN_TPLS = ['); b = t.index('\n];', a); T = t[a:b]
T, k = re.subn(r"\n  \{\.\.\.HR_SIGN, id:'cleanliness-notice'.*?(?=\n  \{\.\.\.HR_SIGN, )", '', T, flags=re.S); assert k == 1
private = re.compile(r'اسم الموظف|هوية|^الموظف|الرقم الوظيفي|الراتب|^الإكرامية|الفرع|البدل|تاريخ|عدد الأيام|سبب المخالفة')
def keep(m):
    ps = [p for p in re.findall(r"'([^']*)'\s*:\s*'([^']*)'", m.group(1)) if not private.search(p[0])]
    return 'defaults:{' + ', '.join("'%s':'%s'" % p for p in ps) + '}'
T = re.sub(r'defaults:\{([^}]*)\}', keep, T)
t = t[:a] + T + t[b:]
rep("def:'صالون فينس للتجميل'", "def:''"); rep("def:'24926255434'", "def:''")

# hide what does not apply here
css = '''
#cloudBadge,#btnPdfTool,#btnPdfImg,.panel>.sec:has(#companies),.sec .toggles,.f:has(>#selStamp),.f:has(>#selSig),.f:has(#stampSize),.f:has(#btnResetPos),.f:has(>.hint.drag-hint){display:none!important}
'''
i = t.index('</style>'); t = t[:i] + css + t[i:]
rep('<h2>التوقيع والختم</h2>', '<h2>سطور التوقيع</h2>')
rep('<div class="f full"><span class="hint">اسحب الختم أو التوقيع بالماوس داخل المعاينة لتغيير مكانه.</span></div>', '')
sub(r"const BUILD_ID = '\d+'", "const BUILD_ID = '%s'" % time.strftime('%Y%m%d%H%M%S'))

left = re.findall(r'stamp_\w+":|sig_\w+":|\b[12]\d{9}\b|AIza|غزيل|حنيث|نقطة توازن', re.sub(r'base64,[A-Za-z0-9+/=]+', '', t))
print('left over:', left, '| KB', len(t)//1024)
open('lahza.html', 'w', encoding='utf8').write(t)
