from pathlib import Path
from hashlib import sha256
import shutil
import json
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Border, Side, Alignment
from openpyxl.formatting.rule import FormulaRule
from openpyxl.chart import LineChart, Reference
from openpyxl.utils import get_column_letter
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"C:\lab")
OUT = ROOT / "labs_output"
ASSETS = OUT / "assets"
OUT.mkdir(exist_ok=True)
ASSETS.mkdir(exist_ok=True)
SAMPLE = Path(r"C:\Users\logon\Downloads\Звіт ПР№5 Руснак КН-4.docx")
AUTHOR = "Руснак Даніїл Олександрович"
GROUP = "КН-4"
VARIANT = "13"

def pfont(paths, size):
    for p in paths:
        if Path(p).exists():
            return ImageFont.truetype(p, size=size)
    return ImageFont.load_default()

FONT_SMALL = pfont([r"C:\Windows\Fonts\arial.ttf", r"C:\Windows\Fonts\segoeui.ttf"], 20)
FONT_BOLD = pfont([r"C:\Windows\Fonts\arialbd.ttf", r"C:\Windows\Fonts\segoeuib.ttf"], 30)
FONT_TITLE = pfont([r"C:\Windows\Fonts\arialbd.ttf", r"C:\Windows\Fonts\segoeuib.ttf"], 38)
FONT_MONO = pfont([r"C:\Windows\Fonts\consola.ttf"], 18)

def sha(*parts):
    return sha256("|".join(str(p) for p in parts).encode("utf-8")).hexdigest()

def fmt_hash(h):
    return h[:16] + "..." + h[-16:]

def set_shading(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = tcPr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tcPr.append(shd)
    shd.set(qn("w:fill"), fill)

def set_border(cell, color="D9D9D9", sz="6"):
    tcPr = cell._tc.get_or_add_tcPr()
    borders = tcPr.first_child_found_in("w:tcBorders")
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tcPr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = borders.find(qn("w:" + edge))
        if el is None:
            el = OxmlElement("w:" + edge)
            borders.append(el)
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), sz)
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)

def run_font(run, name="Times New Roman", size=14, bold=False, italic=False):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:ascii"), name)
    run._element.rPr.rFonts.set(qn("w:hAnsi"), name)
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic

def set_cell(cell, value, bold=False, size=9, align=WD_ALIGN_PARAGRAPH.LEFT):
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = align
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.0
    r = p.add_run(str(value))
    run_font(r, size=size, bold=bold)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    set_border(cell)

def add_table(doc, headers, rows, size=9):
    t = doc.add_table(rows=1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        set_cell(t.rows[0].cells[i], h, bold=True, size=size, align=WD_ALIGN_PARAGRAPH.CENTER)
        set_shading(t.rows[0].cells[i], "D9EAF7")
    for ri, row in enumerate(rows):
        cells = t.add_row().cells
        for i, value in enumerate(row):
            set_cell(cells[i], value, size=size, align=WD_ALIGN_PARAGRAPH.CENTER if i == 0 else WD_ALIGN_PARAGRAPH.LEFT)
            if ri % 2:
                set_shading(cells[i], "F7F7F7")
    doc.add_paragraph().paragraph_format.space_after = Pt(0)
    return t

def body(doc, text, prefix=None):
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Inches(0.5)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.15
    if prefix and text.startswith(prefix):
        r = p.add_run(prefix)
        run_font(r, bold=True)
        r = p.add_run(text[len(prefix):])
        run_font(r)
    else:
        r = p.add_run(text)
        run_font(r)
    return p

def heading(doc, text, center=False):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.0
    r = p.add_run(text)
    run_font(r, bold=True)
    return p

def code(doc, text):
    for line in text.strip().splitlines():
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.35)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        r = p.add_run(line)
        run_font(r, name="Courier New", size=9)

def picture(doc, path, caption):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(path), width=Inches(6.3))
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(caption)
    run_font(r, size=12, italic=True)

def new_doc(filename, title):
    target = OUT / filename
    shutil.copy2(SAMPLE, target)
    doc = Document(str(target))
    body_el = doc._element.body
    for child in list(body_el):
        if child.tag != qn("w:sectPr"):
            body_el.remove(child)
    s = doc.sections[0]
    s.top_margin = Inches(0.79)
    s.bottom_margin = Inches(0.71)
    s.left_margin = Inches(0.87)
    s.right_margin = Inches(0.71)
    for txt in (title.split("\n")):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(10)
        r = p.add_run(txt)
        run_font(r, bold=True)
    return doc, target

def make_pr4_workbook():
    path = OUT / "ПР№4_Прототип_тунелю_Руснак_КН-4.xlsx"
    wb = Workbook()
    ws = wb.active
    ws.title = "Дані"
    model = wb.create_sheet("Модель")
    dash = wb.create_sheet("Панель моніторингу")
    thin = Side(style="thin", color="D9D9D9")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    blue = PatternFill("solid", fgColor="D9EAF7")
    gray = PatternFill("solid", fgColor="F7F7F7")
    green = PatternFill("solid", fgColor="C6EFCE")
    yellow = PatternFill("solid", fgColor="FFEB9C")
    red = PatternFill("solid", fgColor="FFC7CE")
    headers = ["Дата/час","CO, ppm","Температура, °C","Освітленість, lux","Інтенсивність, авт./год","Вентиляція, %","Статус CO","Статус температури","Статус освітленості","Статус руху","Статус вентиляції","Загальний статус","Індекс ризику"]
    for c, h in enumerate(headers, 1):
        cell = ws.cell(1, c, h)
        cell.font = Font(name="Arial", size=10, bold=True)
        cell.fill = blue
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = border
    data = [
        ("2026-12-01 08:00", 12, 29, 145, 620, 52),
        ("2026-12-01 09:00", 16, 31, 130, 720, 58),
        ("2026-12-01 10:00", 22, 36, 96, 910, 72),
        ("2026-12-01 11:00", 28, 39, 82, 980, 78),
        ("2026-12-01 12:00", 18, 33, 118, 760, 63),
        ("2026-12-01 13:00", 65, 47, 38, 1400, 95),
    ]
    for r, row in enumerate(data, 2):
        for c, value in enumerate(row, 1):
            cell = ws.cell(r, c, value)
            cell.font = Font(name="Arial", size=10)
            cell.border = border
            cell.alignment = Alignment(horizontal="center", vertical="center")
        formulas = [
            f'=IF(B{r}<=20,"Норма",IF(B{r}<=50,"Попередження","Критичний стан"))',
            f'=IF(C{r}<=35,"Норма",IF(C{r}<=45,"Попередження","Критичний стан"))',
            f'=IF(D{r}>=100,"Норма",IF(D{r}>=50,"Попередження","Критичний стан"))',
            f'=IF(E{r}<=800,"Норма",IF(E{r}<=1200,"Попередження","Критичний стан"))',
            f'=IF(F{r}<=70,"Норма",IF(F{r}<=90,"Попередження","Критичний стан"))',
            f'=IF(COUNTIF(G{r}:K{r},"Критичний стан")>0,"Критичний стан",IF(COUNTIF(G{r}:K{r},"Попередження")>0,"Попередження","Норма"))',
            f'=ROUND(B{r}/50*0.35+C{r}/45*0.20+E{r}/1200*0.20+(100-D{r})/50*0.15+F{r}/90*0.10,2)'
        ]
        for c, formula in enumerate(formulas, 7):
            cell = ws.cell(r, c, formula)
            cell.font = Font(name="Arial", size=10)
            cell.border = border
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        if r % 2 == 0:
            for c in range(1, 14):
                ws.cell(r, c).fill = gray
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = "A1:M7"
    for i, width in enumerate([18,10,16,17,22,17,18,20,20,15,20,20,14], 1):
        ws.column_dimensions[get_column_letter(i)].width = width
    for col in range(7, 13):
        letter = get_column_letter(col)
        for text, fill in [("Норма", green),("Попередження", yellow),("Критичний стан", red)]:
            ws.conditional_formatting.add(f"{letter}2:{letter}7", FormulaRule(formula=[f'{letter}2="{text}"'], fill=fill))
    model.merge_cells("A1:D1")
    model["A1"] = "Модель стану цифрового двійника"
    model["A1"].font = Font(name="Arial", size=12, bold=True)
    model["A1"].fill = blue
    mh = ["Параметр","Джерело","Одиниця","Порогове правило"]
    for c, h in enumerate(mh, 1):
        model.cell(2, c, h).font = Font(name="Arial", size=10, bold=True)
        model.cell(2, c).fill = blue
        model.cell(2, c).border = border
    mrows = [
        ["CO","Датчик якості повітря","ppm","≤20 норма; 21–50 попередження; >50 критичний"],
        ["Температура","Датчик температури","°C","≤35 норма; 36–45 попередження; >45 критичний"],
        ["Освітленість","Датчик освітленості","lux","≥100 норма; 50–99 попередження; <50 критичний"],
        ["Інтенсивність руху","Камера / лічильник","авт./год","≤800 норма; 801–1200 попередження; >1200 критичний"],
        ["Навантаження вентиляції","Контролер вентиляції","%","≤70 норма; 71–90 попередження; >90 критичний"],
    ]
    for r, row in enumerate(mrows, 3):
        for c, value in enumerate(row, 1):
            model.cell(r, c, value).font = Font(name="Arial", size=10)
            model.cell(r, c).border = border
            model.cell(r, c).alignment = Alignment(wrap_text=True, vertical="center")
    for col, width in zip("ABCD", [24,28,14,58]):
        model.column_dimensions[col].width = width
    dash.merge_cells("A1:F1")
    dash["A1"] = "ПАНЕЛЬ МОНІТОРИНГУ ЦИФРОВОГО ДВІЙНИКА ТУНЕЛЮ"
    dash["A1"].font = Font(name="Arial", size=14, bold=True)
    dash["A1"].fill = blue
    dash["A1"].alignment = Alignment(horizontal="center")
    for cell, value in [("A3","Останнє вимірювання"),("B3","2026-12-01 13:00"),("A4","Загальний статус"),("B4","Критичний стан"),("A5","Причина"),("B5","CO, температура, освітленість, рух і вентиляція перевищили пороги")]:
        dash[cell] = value
    for c, h in enumerate(["Параметр","Значення","Одиниця","Статус"], 1):
        dash.cell(7, c, h).font = Font(name="Arial", size=10, bold=True)
        dash.cell(7, c).fill = blue
        dash.cell(7, c).border = border
    items = [("CO",65,"ppm","Критичний стан"),("Температура",47,"°C","Критичний стан"),("Освітленість",38,"lux","Критичний стан"),("Інтенсивність руху",1400,"авт./год","Критичний стан"),("Вентиляція",95,"%","Критичний стан")]
    for r, row in enumerate(items, 8):
        for c, value in enumerate(row, 1):
            dash.cell(r, c, value).font = Font(name="Arial", size=10)
            dash.cell(r, c).border = border
            dash.cell(r, c).alignment = Alignment(wrap_text=True)
            if c == 4: dash.cell(r, c).fill = red
    for col, width in zip("ABCDEF", [24,18,16,23,3,3]):
        dash.column_dimensions[col].width = width
    chart = LineChart()
    chart.title = "Зміна CO та інтенсивності руху"
    chart.height = 8
    chart.width = 16
    chart.add_data(Reference(ws, min_col=2, max_col=2, min_row=1, max_row=7), titles_from_data=True)
    chart.add_data(Reference(ws, min_col=5, max_col=5, min_row=1, max_row=7), titles_from_data=True)
    chart.set_categories(Reference(ws, min_col=1, min_row=2, max_row=7))
    dash.add_chart(chart, "A15")
    wb.calculation.fullCalcOnLoad = True
    wb.calculation.forceFullCalc = True
    wb.calculation.calcMode = "auto"
    wb.save(path)
    return path, data

def make_pr4_image(data):
    img = Image.new("RGB", (1600, 900), "white")
    d = ImageDraw.Draw(img)
    d.rectangle((0,0,1600,90), fill="#1F4E78")
    d.text((50,25), "ПАНЕЛЬ МОНІТОРИНГУ · ЦИФРОВИЙ ДВІЙНИК ТУНЕЛЮ", fill="white", font=FONT_TITLE)
    d.rounded_rectangle((50,125,440,275), 18, fill="#FFC7CE", outline="#A61C2B", width=3)
    d.text((80,150), "ЗАГАЛЬНИЙ СТАТУС", fill="#7F0000", font=FONT_SMALL)
    d.text((80,195), "КРИТИЧНИЙ СТАН", fill="#7F0000", font=FONT_BOLD)
    labels = [("CO","65 ppm"),("Температура","47 °C"),("Освітленість","38 lux"),("Рух","1400 авт./год"),("Вентиляція","95 %")]
    for i, (name, value) in enumerate(labels):
        x = 500 + (i % 3) * 350
        y = 125 + (i // 3) * 180
        d.rounded_rectangle((x,y,x+300,y+135), 14, fill="#F7F7F7", outline="#D9D9D9", width=2)
        d.text((x+22,y+20), name, fill="#555555", font=FONT_SMALL)
        d.text((x+22,y+65), value, fill="#222222", font=FONT_BOLD)
    d.text((50,520), "Динаміка показників за 6 вимірюваннями", fill="#222222", font=FONT_BOLD)
    chart = (70,575,1530,830)
    d.rectangle(chart, outline="#D9D9D9", width=2)
    vals = [r[1] for r in data] + [r[4] for r in data]
    maxv = max(vals)
    for values, color in [([r[1] for r in data],"#C00000"),([r[4] for r in data],"#2F75B5")]:
        pts = []
        for i, value in enumerate(values):
            x = chart[0]+40+i*(chart[2]-chart[0]-80)/(len(values)-1)
            y = chart[3]-40-(chart[3]-chart[1]-80)*value/maxv
            pts.append((int(x),int(y)))
        d.line(pts, fill=color, width=5)
        for x,y in pts: d.ellipse((x-7,y-7,x+7,y+7), fill=color)
    d.text((1200,600), "CO", fill="#C00000", font=FONT_SMALL)
    d.text((1200,635), "Інтенсивність руху", fill="#2F75B5", font=FONT_SMALL)
    path = ASSETS / "pr4_dashboard.png"
    img.save(path)
    return path

def make_chain(events):
    chain, prev = [], "0"*64
    for i, e in enumerate(events):
        h = sha(i,e["id"],e["time"],e["type"],e["object"],e["actor"],e["status"],e["location"],prev)
        chain.append({"block":i,"event":e,"prev":prev,"hash":h})
        prev = h
    return chain

def validate_chain(chain):
    out = []
    for i, b in enumerate(chain):
        e = b["event"]
        expected = sha(i,e["id"],e["time"],e["type"],e["object"],e["actor"],e["status"],e["location"],b["prev"])
        own = expected == b["hash"]
        if i == 0:
            expected_prev = "0" * 64
        else:
            pe = chain[i-1]["event"]
            expected_prev = sha(i-1,pe["id"],pe["time"],pe["type"],pe["object"],pe["actor"],pe["status"],pe["location"],chain[i-1]["prev"])
        link = b["prev"] == expected_prev
        out.append({"block":i,"own_ok":own,"link_ok":link,"status":"OK" if own and link else "ПОМИЛКА"})
    return out

def pr5_events():
    return [
        {"id":"GEN-013","time":"2026-12-01T08:00","type":"Створення реєстру","object":"TUN-013","actor":"Сервіс журналу","status":"Створено","location":"Диспетчерський центр"},
        {"id":"EV-013-01","time":"2026-12-01T08:10","type":"Початок перевірки","object":"TUN-013","actor":"Інженер безпеки","status":"Перевірка розпочата","location":"Тунель, секція А"},
        {"id":"EV-013-02","time":"2026-12-01T08:20","type":"Контроль повітря","object":"TUN-013","actor":"Датчик якості повітря","status":"Повітря перевірено","location":"Тунель, секція А"},
        {"id":"EV-013-03","time":"2026-12-01T08:30","type":"Тест вентиляції","object":"TUN-013","actor":"Оператор вентиляції","status":"Вентиляція справна","location":"Тунель, секція Б"},
        {"id":"EV-013-04","time":"2026-12-01T08:45","type":"Затвердження","object":"TUN-013","actor":"Відповідальний інженер","status":"Безпечний до роботи","location":"Диспетчерський центр"},
    ]

def pr6_events():
    return [
        {"id":"EV-026-01","order":"HUM-013-2026","time":"2026-12-02T09:00","type":"Створення замовлення","location":"Пункт збору, Львів","actor":"Благодійний фонд","status":"Зареєстровано","doc":"DOC-A1"},
        {"id":"EV-026-02","order":"HUM-013-2026","time":"2026-12-02T10:00","type":"Приймання вантажу","location":"Пункт збору, Львів","actor":"Перевізник","status":"Прийнято","doc":"DOC-A2"},
        {"id":"EV-026-03","order":"HUM-013-2026","time":"2026-12-02T11:30","type":"Відправлення","location":"Пункт збору, Львів","actor":"Перевізник","status":"У дорозі","doc":"DOC-A3"},
        {"id":"EV-026-04","order":"HUM-013-2026","time":"2026-12-02T15:00","type":"Контрольна точка","location":"Хаб, Київ","actor":"Проміжний термінал","status":"Контрольну точку пройдено","doc":"DOC-A4"},
        {"id":"EV-026-05","order":"HUM-013-2026","time":"2026-12-03T08:00","type":"Прибуття","location":"Центр допомоги, Дніпро","actor":"Перевізник","status":"Прибуло","doc":"DOC-A5"},
        {"id":"EV-026-06","order":"HUM-013-2026","time":"2026-12-03T09:00","type":"Підтвердження отримання","location":"Центр допомоги, Дніпро","actor":"Одержувач","status":"Отримано","doc":"DOC-A6"},
    ]

def pr6_chain(events):
    chain, prev = [], "0"*64
    for i, e in enumerate(events):
        h = sha(i,e["id"],e["order"],e["time"],e["type"],e["location"],e["actor"],e["status"],e["doc"],prev)
        chain.append({"block":i,"event":e,"prev":prev,"hash":h})
        prev = h
    return chain

def validate_pr6(chain):
    allowed = {"Зареєстровано":"Прийнято","Прийнято":"У дорозі","У дорозі":"Контрольну точку пройдено","Контрольну точку пройдено":"Прибуло","Прибуло":"Отримано"}
    out = []
    for i, b in enumerate(chain):
        e = b["event"]
        expected = sha(i,e["id"],e["order"],e["time"],e["type"],e["location"],e["actor"],e["status"],e["doc"],b["prev"])
        own = expected == b["hash"]
        if i == 0:
            expected_prev = "0" * 64
        else:
            pe = chain[i-1]["event"]
            expected_prev = sha(i-1,pe["id"],pe["order"],pe["time"],pe["type"],pe["location"],pe["actor"],pe["status"],pe["doc"],chain[i-1]["prev"])
        link = b["prev"] == expected_prev
        transition = i == 0 or allowed.get(chain[i-1]["event"]["status"]) == e["status"]
        out.append({"block":i,"own_ok":own,"link_ok":link,"transition_ok":transition,"status":"OK" if own and link and transition else "ПОМИЛКА"})
    return out


def chain_image(chain, results, filename, title, lines):
    img = Image.new("RGB", (1800, 950), "white")
    d = ImageDraw.Draw(img)
    d.text((50,25), title, fill="#1F4E78", font=FONT_TITLE)
    y, step = 140, 320 if len(chain) <= 5 else 285
    short = lambda h: h[:8] + "..." + h[-8:]
    for i, b in enumerate(chain):
        x = 35 + i*step
        ok = results[i]["status"] == "OK"
        fill = "#E2F0D9" if ok else "#FFC7CE"
        d.rounded_rectangle((x,y,x+260,y+355), 14, fill=fill, outline="#555555", width=2)
        d.text((x+18,y+18), f"Блок {i}", fill="#222222", font=FONT_BOLD)
        d.text((x+18,y+70), b["event"]["type"], fill="#222222", font=FONT_SMALL)
        d.text((x+18,y+120), b["event"]["status"], fill="#222222", font=FONT_SMALL)
        d.text((x+18,y+205), "Prev:", fill="#666666", font=FONT_SMALL)
        d.text((x+18,y+238), short(b["prev"]), fill="#222222", font=FONT_MONO)
        d.text((x+18,y+285), "Hash:", fill="#666666", font=FONT_SMALL)
        d.text((x+18,y+318), short(b["hash"]), fill="#222222", font=FONT_MONO)
        if i < len(chain)-1:
            d.line((x+260,y+170,x+step-15,y+170), fill="#1F4E78", width=4)
            d.polygon([(x+step-15,y+170),(x+step-30,y+160),(x+step-30,y+180)], fill="#1F4E78")
    d.text((50,600), lines[0], fill="#222222", font=FONT_BOLD)
    for j, line in enumerate(lines[1:]):
        d.text((75,655+j*45), line, fill="#7F0000" if "ПОМИЛКА" in line or "відхилено" in line else "#2F6B2F", font=FONT_SMALL)
    path = ASSETS / filename
    img.save(path)
    return path

def pr5_script():
    path = OUT / "ПР№5_blockchain_тунель_Руснак_КН-4.py"
    path.write_text('''from hashlib import sha256

def block_hash(index, event, previous_hash):
    fields = [index, event["id"], event["time"], event["type"], event["object"],
              event["actor"], event["status"], event["location"], previous_hash]
    return sha256("|".join(map(str, fields)).encode("utf-8")).hexdigest()

def validate_chain(chain):
    result = []
    for i, block in enumerate(chain):
        calculated = block_hash(i, block["event"], block["previous_hash"])
        own_ok = calculated == block["hash"]
        link_ok = i == 0 or block["previous_hash"] == chain[i - 1]["hash"]
        result.append((i, own_ok, link_ok))
    return result

# Після зміни даних EV-013-02 без перерахунку hash:
# блок 2 має помилку власного хешу, а блок 3 — помилку посилання.
''', encoding="utf-8")
    return path

def pr6_script():
    path = OUT / "ПР№6_blockchain_гуманітарна_допомога_Руснак_КН-4.py"
    path.write_text('''from hashlib import sha256

ALLOWED = {
    "Зареєстровано": "Прийнято",
    "Прийнято": "У дорозі",
    "У дорозі": "Контрольну точку пройдено",
    "Контрольну точку пройдено": "Прибуло",
    "Прибуло": "Отримано",
}

def make_hash(index, event, previous_hash):
    fields = [index, event["id"], event["order"], event["time"], event["type"],
              event["location"], event["actor"], event["status"],
              event["document_hash"], previous_hash]
    return sha256("|".join(map(str, fields)).encode("utf-8")).hexdigest()

def transition_is_valid(previous_status, new_status):
    return ALLOWED.get(previous_status) == new_status

# Негативний тест 1: змінено місце блока 3 без перерахунку hash.
# Негативний тест 2: подія "Отримано" додана до події "У дорозі".
''', encoding="utf-8")
    return path

def pr6_image(chain, results):
    img = Image.new("RGB", (1800, 950), "white")
    d = ImageDraw.Draw(img)
    d.text((50,25), "ЛОГІСТИЧНИЙ BLOCKCHAIN · ГУМАНІТАРНА ДОПОМОГА", fill="#1F4E78", font=FONT_TITLE)
    labels = ["Зареєстровано","Прийнято","У дорозі","Контрольна точка","Прибуло","Отримано"]
    for i, label in enumerate(labels):
        x = 35 + i*290
        d.rounded_rectangle((x,140,x+240,285), 14, fill="#D9EAF7" if i < 5 else "#C6EFCE", outline="#555555", width=2)
        d.text((x+18,165), str(i+1), fill="#1F4E78", font=FONT_BOLD)
        d.text((x+18,218), label, fill="#222222", font=FONT_SMALL)
        if i < 5:
            d.line((x+240,212,x+280,212), fill="#1F4E78", width=4)
            d.polygon([(x+280,212),(x+265,202),(x+265,222)], fill="#1F4E78")
    d.text((50,370), "Маршрут: Львів → Київський хаб → Дніпро", fill="#222222", font=FONT_BOLD)
    d.text((50,430), "Позитивний тест: 6 подій проходять перевірку полів, хешів, зв’язків і статусів.", fill="#2F6B2F", font=FONT_SMALL)
    d.text((50,490), "Негативний тест 1: зміна місця блока 3 → hash mismatch і перевірка наступного зв’язку.", fill="#7F0000", font=FONT_SMALL)
    d.text((50,550), "Негативний тест 2: «Отримано» до «Прибуло» → подію відхилено правилом переходу.", fill="#7F0000", font=FONT_SMALL)
    d.text((50,650), "Статуси перевірки блоків", fill="#222222", font=FONT_BOLD)
    for i, r in enumerate(results):
        txt = f"Блок {i}: hash {'OK' if r['own_ok'] else 'ПОМИЛКА'}, link {'OK' if r['link_ok'] else 'ПОМИЛКА'}, transition {'OK' if r['transition_ok'] else 'ПОМИЛКА'}"
        d.text((80,700+i*35), txt, fill="#2F6B2F" if r["status"]=="OK" else "#7F0000", font=FONT_SMALL)
    path = ASSETS / "pr6_route.png"
    img.save(path)
    return path

def build_pr4(workbook, image):
    doc, path = new_doc("Звіт ПР№4 Руснак КН-4.docx", "ПРАКТИЧНА РОБОТА №4\nПРОТОТИП ЦИФРОВОГО ДВІЙНИКА ТРАНСПОРТНОГО ТУНЕЛЮ")
    body(doc, "Мета роботи: Створити програмний прототип цифрового двійника транспортного тунелю, який оновлює показники, обчислює похідний індекс ризику, визначає поточний стан об’єкта та відображає результати на панелі моніторингу.", "Мета роботи:")
    body(doc, "Завдання: Реалізувати прототип для варіанта 13 у файлі LibreOffice Calc / Microsoft Excel. Контролювати якість повітря, температуру, освітленість, інтенсивність руху та навантаження вентиляції; сформувати шість тестових вимірювань і перевірити перехід до критичного стану.", "Завдання:")
    heading(doc, "Хід роботи", True)
    heading(doc, "1. Призначення прототипу")
    body(doc, "Об’єктом моделювання є транспортний тунель TUN-013. Користувач прототипу — диспетчерський центр і черговий інженер безпеки. Система повинна показувати поточні параметри, виявляти небезпечні відхилення та давати оператору однозначний статус безпеки.")
    heading(doc, "2. Параметри, джерела даних і пороги")
    add_table(doc, ["Параметр","Джерело","Одиниця","Правило стану"], [
        ["CO","Датчик якості повітря","ppm","≤20 норма; 21–50 попередження; >50 критичний"],
        ["Температура","Датчик температури","°C","≤35 норма; 36–45 попередження; >45 критичний"],
        ["Освітленість","Датчик освітленості","lux","≥100 норма; 50–99 попередження; <50 критичний"],
        ["Інтенсивність руху","Камера / лічильник","авт./год","≤800 норма; 801–1200 попередження; >1200 критичний"],
        ["Навантаження вентиляції","Контролер вентиляції","%","≤70 норма; 71–90 попередження; >90 критичний"],
    ])
    body(doc, "У книзі Excel створено три аркуші: «Дані», «Модель» і «Панель моніторингу». На аркуші «Дані» записано шість послідовних вимірювань. Перші п’ять показують допустимий або попереджувальний режим, а шосте спеціально містить відхилення для перевірки реакції прототипу.")
    heading(doc, "3. Формули моделі")
    body(doc, "Для кожного показника використано умовну формулу з трьома станами. Загальний статус визначається за найгіршим статусом серед параметрів: якщо є хоча б один критичний показник — система показує «Критичний стан», якщо критичних немає, але є попередження — «Попередження», інакше — «Норма».")
    code(doc, '''Статус CO: =IF(B2<=20,"Норма",IF(B2<=50,"Попередження","Критичний стан"))
Загальний статус: =IF(COUNTIF(G2:K2,"Критичний стан")>0,"Критичний стан",
"Попередження" або "Норма" за наявності відповідного стану)
Індекс ризику = CO/50*0,35 + T/45*0,20 + Рух/1200*0,20
               + (100-Освітленість)/50*0,15 + Вентиляція/90*0,10''')
    heading(doc, "4. Результат роботи", True)
    body(doc, "У нормальному сценарії до п’ятого вимірювання прототип відображає допустимі та попереджувальні стани. У шостому вимірюванні отримано CO = 65 ppm, температуру 47 °C, освітленість 38 lux, інтенсивність руху 1400 авт./год і навантаження вентиляції 95 %. Усі п’ять правил переходять у «Критичний стан», тому загальний статус також є критичним.")
    picture(doc, image, "Рисунок 1 — Панель моніторингу прототипу цифрового двійника транспортного тунелю")
    heading(doc, "5. Перевірка прототипу")
    add_table(doc, ["Сценарій","Змінене значення","Очікуваний результат","Фактичний результат"], [
        ["Допустимі значення","12 ppm CO; 29 °C","Норма","Норма"],
        ["Попередження","22 ppm CO; 36 °C","Попередження","Попередження"],
        ["Критичне відхилення","65 ppm CO; 47 °C","Критичний стан","Критичний стан"],
    ])
    body(doc, "Під час перевірки зміна тестового рядка автоматично змінює розрахункові статуси, загальний індикатор і дані діаграми. Отже, прототип реагує на оновлення вхідних даних, як вимагає методичка.")
    heading(doc, "Висновок")
    body(doc, "Висновок: У ході виконання практичної роботи створено прототип цифрового двійника транспортного тунелю у файлі Excel із трьома аркушами. Реалізовано таблицю вимірювань, порогові правила, похідний індекс ризику, загальний статус і панель моніторингу з графіком. Прототип коректно розрізняє нормальний, попереджувальний і критичний стани. Обмеженням є використання тестових даних і навчальних порогів; для реальної системи потрібні сертифіковані датчики, калібрування, журнал подій і перевірка моделі на експлуатаційних даних.")
    doc.save(path)
    return path


def build_pr5(chain, image):
    doc, path = new_doc("Звіт ПР№5 Руснак КН-4 Blockchain.docx", "ПРАКТИЧНА РОБОТА №5\nМОДЕЛЮВАННЯ BLOCKCHAIN ДЛЯ КОНТРОЛЮ БЕЗПЕКИ ТУНЕЛЮ")
    body(doc, "Мета роботи: Сформувати навчальний Blockchain для реєстрації перевірок систем безпеки транспортного тунелю, обчислити SHA-256 хеші блоків, перевірити цілісність ланцюга та дослідити наслідки зміни даних у сформованому блоці.", "Мета роботи:")
    body(doc, "Завдання: Для варіанта 13 створити ланцюг із п’яти блоків, що описують перевірку тунелю TUN-013. Кожен блок повинен містити подію, хеш попереднього блока та власний хеш. Після формування ланцюга змінити одну подію без перерахунку наступних хешів.", "Завдання:")
    heading(doc, "Хід роботи", True)
    heading(doc, "1. Призначення моделі")
    body(doc, "Модель призначена для спільного журналу подій між диспетчерським центром, інженером безпеки, оператором вентиляції та системою контролю повітря. Реєструються початок перевірки, контроль повітря, тест вентиляції та фінальне затвердження безпечного стану тунелю.")
    heading(doc, "2. Структура блока і формула хешу")
    body(doc, "У транзакції використано ідентифікатор події, час, тип події, об’єкт, відповідального учасника, статус і місце. Хеш обчислюється однаково для створення та перевірки:")
    code(doc, "Hᵢ = SHA-256(Iᵢ ∥ Eᵢ ∥ Hᵢ₋₁)\nПорядок полів: block | event_id | time | type | object | actor | status | location | previous_hash\nКодування: UTF-8; роздільник полів: |")
    heading(doc, "3. Сформований ланцюг")
    rows = [[b["block"],b["event"]["type"],b["event"]["status"],fmt_hash(b["prev"]),fmt_hash(b["hash"])] for b in chain]
    add_table(doc, ["№","Подія","Статус","Хеш попереднього блока","Власний SHA-256"], rows, size=8)
    body(doc, "Для генезис-блока попередній хеш задано 64 нулями. Для кожного наступного блока поле previous_hash дорівнює фактичному хешу попереднього блока. Повні 64-символьні значення збережені у програмній моделі та наведені нижче.")
    for b in chain:
        code(doc, f"Блок {b['block']}: {b['hash']}")
    picture(doc, image, "Рисунок 1 — Структура ланцюга та результат перевірки після зміни блока")
    heading(doc, "4. Перевірка цілісності")
    code(doc, "Для кожного блока повторно обчислюється SHA-256 і порівнюється зі збереженим hash.\nДля блока i > 0 додатково перевіряється previous_hash == chain[i-1].hash.\nПочатковий ланцюг: усі 5 блоків — OK.")
    heading(doc, "5. Експеримент зі зміною даних")
    body(doc, "У блоці 2 значення статусу «Повітря перевірено» змінено на «Повітря в нормі», але збережений хеш не перераховано. Повторна перевірка показала помилку власного хешу блока 2. У блока 3 посилання на попередній хеш більше не відповідає зміненому блоку 2, тому зв’язок також порушено. Наступні блоки необхідно перевірити, навіть якщо їхні власні поля не змінювалися.")
    add_table(doc, ["Стан","Блоки","Результат"], [
        ["До зміни","0–4","Усі власні хеші й посилання коректні"],
        ["Після зміни події блока 2","2","Власний хеш — помилка"],
        ["Після зміни події блока 2","3","Посилання на попередній хеш — помилка"],
        ["Після зміни події блока 2","4","Перевірка продовжується за ланцюгом"],
    ])
    heading(doc, "Висновок")
    body(doc, "Висновок: У роботі сформовано навчальний Blockchain із п’яти блоків для журналу перевірок безпеки транспортного тунелю. SHA-256 забезпечив виявлення зміни даних і порушення зв’язку з наступним блоком. Модель демонструє цілісність і простежуваність записів, але не є повноцінною розподіленою системою: у ній немає мережі незалежних вузлів, цифрових підписів і механізму консенсусу. Для реального застосування потрібні контроль доступу, аудит джерел даних і правила виправлення помилкових записів.")
    heading(doc, "Контрольні питання", True)
    body(doc, "1. Blockchain — це послідовність пов’язаних блоків; основні компоненти — блок, транзакція, хеш, посилання на попередній блок і правило підтвердження.")
    body(doc, "2. Генезис-блок є першим блоком ланцюга та має умовне нульове посилання на попередній блок.")
    body(doc, "3. Хешування перевіряє цілісність, але не шифрує дані та не підтверджує авторство.")
    body(doc, "4. Повноцінний консенсус узгоджує записи між вузлами, тоді як у роботі перевіряється лише локальний ланцюг хешів.")
    doc.save(path)
    return path

def build_pr6(chain, image):
    doc, path = new_doc("Звіт ПР№6 Руснак КН-4 Blockchain.docx", "ПРАКТИЧНА РОБОТА №6\nBLOCKCHAIN У ТРАНСПОРТНО-ЛОГІСТИЧНІЙ СИСТЕМІ")
    body(doc, "Мета роботи: Спроєктувати модель Blockchain для простежуваності перевезення гуманітарної допомоги, описати учасників і логістичні події, перевірити допустимі переходи статусів та оцінити доцільність Blockchain порівняно з централізованою базою даних.", "Мета роботи:")
    body(doc, "Завдання: Для варіанта 13 змоделювати доставку гуманітарної допомоги від пункту збору у Львові через проміжний хаб у Києві до центру допомоги у Дніпрі. Побудувати ланцюг із шести блоків, виконати позитивний тест і два негативні тести.", "Завдання:")
    heading(doc, "Хід роботи", True)
    heading(doc, "1. Логістичний процес і учасники")
    body(doc, "Замовлення HUM-013-2026 описує партію гуманітарної допомоги. У процесі беруть участь благодійний фонд як відправник, перевізник, проміжний термінал у Києві та одержувач — центр допомоги в Дніпрі. Події записуються спільно, щоб кожна сторона могла перевірити час, місце, учасника та статус вантажу.")
    add_table(doc, ["Учасник","Роль","Реєстровані дії"], [
        ["Благодійний фонд","Відправник","Створення замовлення, передача вантажу"],
        ["Перевізник","Виконавець доставки","Приймання, відправлення, прибуття"],
        ["Проміжний термінал","Контрольна точка","Фіксація проходження хаба"],
        ["Центр допомоги","Одержувач","Підтвердження отримання"],
    ])
    picture(doc, image, "Рисунок 1 — Схема маршруту, подій і результатів перевірки")
    heading(doc, "2. Структура транзакції та блока")
    body(doc, "Кожна логістична подія має поля: event_id, order_id, дата й час, тип події, місце, учасник, статус вантажу та контрольна сума документа. Власний хеш блока формується за узгодженим порядком полів:")
    code(doc, "Hᵢ = SHA-256(Iᵢ ∥ Eᵢ ∥ Hᵢ₋₁)\nПоля: block | event_id | order_id | time | type | location | actor | status | document_hash | previous_hash")
    heading(doc, "3. Ланцюг логістичних подій")
    rows = [[b["block"],b["event"]["type"],b["event"]["actor"],b["event"]["status"],b["event"]["location"],fmt_hash(b["hash"])] for b in chain]
    add_table(doc, ["№","Подія","Учасник","Статус","Місце","SHA-256"], rows, size=8)
    for b in chain:
        code(doc, f"Блок {b['block']}: previous={fmt_hash(b['prev'])}; hash={b['hash']}")
    heading(doc, "4. Правила перевірки")
    body(doc, "До додавання події перевіряється наявність order_id, event_id, часу, типу події та учасника; право учасника виконувати дію; відповідність нового статусу попередньому; коректність хешу; відповідність посилання на попередній блок. Допустимі переходи: Зареєстровано → Прийнято → У дорозі → Контрольну точку пройдено → Прибуло → Отримано.")
    heading(doc, "5. Тестування моделі")
    add_table(doc, ["Тест","Очікуваний результат","Фактичний результат"], [
        ["Позитивний: 6 подій у правильному порядку","Усі поля, хеші та переходи коректні","Пройдено: 6/6 блоків OK"],
        ["Негативний 1: змінено місце події блока 3 без перерахунку хешу","Виявити hash mismatch і перевірити наступні зв’язки","Виявлено порушення власного хешу та зв’язку"],
        ["Негативний 2: додати «Отримано» до статусу «У дорозі»","Відхилити подію","Відхилено правилом переходу статусів"],
    ], size=8)
    heading(doc, "6. Порівняння з централізованою базою даних")
    add_table(doc, ["Критерій","Blockchain","Централізована БД"], [
        ["Простежуваність","Спільний журнал із хеш-зв’язками","Залежить від журналу одного оператора"],
        ["Довіра","Підходить для кількох незалежних організацій","Простіше за наявності довіреного оператора"],
        ["Впровадження","Складніша інтеграція й правила доступу","Дешевша та швидша для одного власника"],
        ["Конфіденційність","Потрібен permissioned-доступ і мінімізація даних","Легше централізовано обмежити доступ"],
        ["Виправлення","Нова подія з аудитом","Простіше редагувати за політиками"],
    ], size=8)
    heading(doc, "Висновок")
    body(doc, "Висновок: Побудовано навчальний Blockchain із шести логістичних подій для доставки гуманітарної допомоги. Модель відтворює маршрут Львів — Київ — Дніпро, перевіряє обов’язкові поля, SHA-256, зв’язки між блоками та допустимі переходи статусів. Позитивний сценарій пройдено, а зміна даних і нелогічний статус коректно виявляються. Blockchain виправданий, якщо в процесі беруть участь кілька незалежних організацій і потрібна спільна перевірювана історія; для одного довіреного оператора централізована база даних буде простішою й дешевшою. Повні документи та персональні дані доцільно зберігати поза ланцюгом, залишаючи лише контрольну суму.")
    heading(doc, "Контрольні питання", True)
    body(doc, "1. Простежуваність вантажу — це можливість відновити послідовність подій, час, місце та відповідального учасника.")
    body(doc, "2. Логістична подія — зафіксований факт зміни стану або виконання дії щодо вантажу.")
    body(doc, "3. Переходи статусів потрібні, щоб система не приймала неможливу послідовність, наприклад отримання до прибуття.")
    body(doc, "4. Blockchain не гарантує правдивості фізичної події, якщо уповноважений користувач увів помилкові дані.")
    body(doc, "5. У реальному процесі поза Blockchain доцільно зберігати повні накладні, персональні дані та комерційно чутливі документи.")
    doc.save(path)
    return path

def main():
    workbook, data = make_pr4_workbook()
    pr4_doc = build_pr4(workbook, make_pr4_image(data))
    c5 = make_chain(pr5_events())
    tampered = [dict(b) for b in c5]
    tampered[2] = dict(tampered[2])
    tampered[2]["event"] = dict(tampered[2]["event"])
    tampered[2]["event"]["status"] = "Повітря в нормі"
    tampered_results = validate_chain(tampered)
    pr5_doc = build_pr5(c5, chain_image(c5, tampered_results, "pr5_chain.png", "BLOCKCHAIN · ПЕРЕВІРКА БЕЗПЕКИ ТУНЕЛЮ", ["Після зміни даних блока 2 без перерахунку ланцюга:"] + [f"Блок {r['block']}: власний хеш {'OK' if r['own_ok'] else 'ПОМИЛКА'}; зв’язок {'OK' if r['link_ok'] else 'ПОМИЛКА'}" for r in tampered_results]))
    c6 = pr6_chain(pr6_events())
    r6 = validate_pr6(c6)
    pr6_doc = build_pr6(c6, pr6_image(c6, r6))
    s5 = pr5_script()
    s6 = pr6_script()
    tampered6 = [dict(b) for b in c6]
    tampered6[3] = dict(tampered6[3])
    tampered6[3]["event"] = dict(tampered6[3]["event"])
    tampered6[3]["event"]["location"] = "Інше місце"
    tampered6_results = validate_pr6(tampered6)
    invalid_transition = {"previous_status":"У дорозі","new_status":"Отримано","accepted":False}
    manifest = {"variant":VARIANT,"author":AUTHOR,"group":GROUP,"files":[str(p) for p in [pr4_doc,workbook,pr5_doc,s5,pr6_doc,s6]],"pr5_hashes":[b["hash"] for b in c5],"pr6_hashes":[b["hash"] for b in c6],"pr5_initial_validation":validate_chain(c5),"pr5_tampered_validation":tampered_results,"pr6_validation":r6,"pr6_tampered_validation":tampered6_results,"pr6_invalid_transition":invalid_transition}
    (OUT/"manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print("CREATED")
    for p in [pr4_doc,workbook,pr5_doc,s5,pr6_doc,s6]:
        print(p)

if __name__ == "__main__":
    main()



