from pathlib import Path
p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

def once(old, new, label):
    global s
    if old not in s:
        raise SystemExit("Worker patch target not found: " + label)
    s = s.replace(old, new, 1)

once("if(!name||earned<=0||paid<0)return alert('أدخل اسم العامل والأجر المستحق بشكل صحيح');",
     "if(!name||!Number.isFinite(daily)||daily<0||!Number.isFinite(earned)||earned<=0||!Number.isFinite(paid)||paid<0)return alert('أدخل اسم العامل والأجر والمصروف بقيم صحيحة');",
     "worker input validation")

once("${balance>=0?'متبقي له':'مدفوع مقدماً'}",
     "${balance>=0?'متبقي له':'عليه سلفة'}",
     "worker balance label")

once("<button class=\"danger\" style=\"margin-top:7px\" onclick=\"del('workers','${w.id}')\">حذف</button>",
     "<div class=\"row\" style=\"margin-top:7px\"><button onclick=\"editWorker('${w.id}')\">تعديل</button><button class=\"danger\" onclick=\"del('workers','${w.id}')\">حذف</button></div>",
     "worker edit control")

once("function del(type,id){",
"""function editWorker(id){
 let w=db.workers.find(x=>x.id===id);if(!w)return;
 let name=prompt('اسم العامل',w.name);if(name===null)return;name=name.trim();if(!name)return alert('اسم العامل مطلوب');
 let date=prompt('التاريخ بصيغة YYYY-MM-DD',w.date);if(date===null)return;if(!/^\\d{4}-\\d{2}-\\d{2}$/.test(date))return alert('صيغة التاريخ غير صحيحة');
 let earnedText=prompt('الأجر المستحق',String(w.earned));if(earnedText===null)return;let earned=Number(earnedText);
 let paidText=prompt('المصروف/السلفة',String(w.paid));if(paidText===null)return;let paid=Number(paidText);
 let notes=prompt('ملاحظات',w.notes||'');if(notes===null)return;
 if(!Number.isFinite(earned)||earned<=0||!Number.isFinite(paid)||paid<0)return alert('تحقق من المبالغ المدخلة');
 w.name=name;w.date=date;w.earned=earned;w.paid=paid;w.notes=notes;save();alert('تم تحديث كشف العامل');
}
function del(type,id){""", "worker edit handler")

p.write_text(s, encoding="utf-8")
print("Worker editing and validation patch applied")
