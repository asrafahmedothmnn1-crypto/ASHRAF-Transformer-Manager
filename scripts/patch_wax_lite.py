from pathlib import Path
import re

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

def once(old, new, label):
    global s
    if old not in s:
        raise SystemExit("Patch target not found: " + label)
    s = s.replace(old, new, 1)

once("today=()=>new Date().toISOString().slice(0,10)", "today=()=>{let d=new Date();return [d.getFullYear(),String(d.getMonth()+1).padStart(2,'0'),String(d.getDate()).padStart(2,'0')].join('-')}", "local date")

once("function save(){localStorage.setItem(KEY,JSON.stringify(db));render()}",
"""function save(){try{localStorage.setItem(KEY,JSON.stringify(db));render()}catch(e){alert('تعذر حفظ البيانات على الهاتف. صدّر نسخة احتياطية واحذف بعض البيانات غير الضرورية.');console.error(e)}}""", "safe save")

old = "function savePurchase(){let pid=$('buyProject').value,lines=[...document.querySelectorAll('.buyline')].map(x=>({name:x.querySelector('.bl-name').value.trim(),qty:+x.querySelector('.bl-qty').value,unit:x.querySelector('.bl-unit').value,price:+x.querySelector('.bl-price').value})).filter(x=>x.name&&x.qty>0&&x.price>=0);if(!pid)return alert('أضف مشروعاً أولاً');if(!lines.length)return alert('أضف صنفاً واحداً على الأقل مع الكمية والسعر');let total=lines.reduce((s,x)=>s+x.qty*x.price,0),paid=+$('buyPaid').value||0;"
new = "function savePurchase(){let pid=$('buyProject').value,lines=[...document.querySelectorAll('.buyline')].map(x=>({name:x.querySelector('.bl-name').value.trim(),qty:Number(x.querySelector('.bl-qty').value),unit:x.querySelector('.bl-unit').value,price:Number(x.querySelector('.bl-price').value)})).filter(x=>x.name&&Number.isFinite(x.qty)&&x.qty>0&&Number.isFinite(x.price)&&x.price>0);if(!pid)return alert('أضف مشروعاً أولاً');if(!lines.length)return alert('أدخل صنفاً صحيحاً بكمية وسعر أكبر من صفر');let total=lines.reduce((s,x)=>s+x.qty*x.price,0),paid=Number($('buyPaid').value||0);if(!Number.isFinite(paid)||paid<0||paid>total)return alert('المدفوع يجب أن يكون بين صفر وإجمالي الفاتورة');"
once(old,new,"purchase validation")

once("let pid=$('oProject').value,desc=$('oDesc').value.trim(),amount=+$('oAmount').value;if(!pid||!desc||amount<=0)return alert('أدخل البيان والمبلغ');",
"let pid=$('oProject').value,desc=$('oDesc').value.trim(),amount=Number($('oAmount').value);if(!pid||!desc||!Number.isFinite(amount)||amount<=0)return alert('أدخل البيان ومبلغاً صحيحاً أكبر من صفر');", "other validation")

once("function backup(){let a=document.createElement('a'),u=URL.createObjectURL(new Blob([JSON.stringify(db,null,2)],{type:'application/json'}));a.href=u;a.download='WAX-Lite-Backup-'+today()+'.json';a.click();URL.revokeObjectURL(u)}",
"""function backup(){try{let a=document.createElement('a'),u=URL.createObjectURL(new Blob([JSON.stringify({...db,backupVersion:1,backupDate:new Date().toISOString()},null,2)],{type:'application/json'}));a.href=u;a.download='WAX-Lite-Backup-'+today()+'.json';a.click();setTimeout(()=>URL.revokeObjectURL(u),1500)}catch(e){alert('تعذر إنشاء النسخة الاحتياطية');console.error(e)}}""", "backup")

once("if(!Array.isArray(d.projects)||!Array.isArray(d.workers)||!Array.isArray(d.purchases)||!Array.isArray(d.others))throw 0;if(!confirm('سيتم استبدال البيانات الحالية. متابعة؟'))return;db=d;save();alert('تمت الاستعادة')",
"""if(!d||!Array.isArray(d.projects)||!Array.isArray(d.workers)||!Array.isArray(d.purchases)||!Array.isArray(d.others))throw 0;let ids=new Set(d.projects.map(p=>p.id));if(d.workers.some(x=>!ids.has(x.pid)||!Number.isFinite(Number(x.earned))||!Number.isFinite(Number(x.paid)))||d.purchases.some(x=>!ids.has(x.pid)||!Array.isArray(x.lines)||!Number.isFinite(Number(x.total)))||d.others.some(x=>!ids.has(x.pid)||!Number.isFinite(Number(x.amount))))throw 0;if(!confirm('سيتم استبدال البيانات الحالية. تأكد من أخذ نسخة احتياطية أولاً. متابعة؟'))return;db={projects:d.projects,workers:d.workers,purchases:d.purchases,others:d.others,active:ids.has(d.active)?d.active:(d.projects[0]?.id||null)};save();alert('تمت استعادة البيانات والتحقق من سلامة السجلات')""", "restore validation")

# Show a supplier's unpaid balance on each purchase card.
once("<b>${fmt(x.total)}</b><button class=\"danger\"",
"<b>${fmt(x.total)}</b><div class=\"small\">مدفوع: ${fmt(x.paid)} • متبقي: ${fmt(x.total-x.paid)}</div><button class=\"danger\"", "purchase balance")

p.write_text(s, encoding="utf-8")
print("WAX Lite safety patch applied")

# Rebuild trigger: validated locally against the current APK HTML.

# Trigger rebuild after workflow path correction.
