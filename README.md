\# PDF Splitter Telegram Bot



Bu bot foydalanuvchidan PDF oladi (maks 200 MB) va uni sahifalar bo'yicha bo'lib, har bir chiqish fayli taxminan 5–9 MB oralig'ida bo'lishga harakat qiladi.



\## Qanday ishlaydi (qisqacha)

\- Botga PDF yuboring.

\- Bot PDFni yuklab oladi va sahifalarni ketma-ket qo'shib, har bir partiya hajmini tekshiradi.

\- Maqsad hajmi taxminan 7 MB (5–9 MB oralig'ida).

\- Agar bir sahifa o'zi 9 MB dan katta bo'lsa, u holda sahifani bo'lib bo'lmaydi — bu holda sizga xato xabar keladi va PDFni siqish yoki rasmlarni optimallashtirish tavsiya etiladi.



\## O'rnatish

1\. Python 3.8+ ni o'rnating.

2\. Virtual muhit yarating va faollashtiring:

&nbsp;  - python -m venv venv

&nbsp;  - source venv/bin/activate  (Linux/macOS) yoki venv\\Scripts\\activate (Windows)

3\. Kerakli paketlarni o'rnating:

&nbsp;  - pip install -r requirements.txt

4\. BOT\_TOKEN o'rnating:

&nbsp;  - export BOT\_TOKEN="SIZNING\_TOKEN"  (Linux/macOS)

&nbsp;  - set BOT\_TOKEN="SIZNING\_TOKEN"     (Windows)

5\. Botni ishga tushuring:

&nbsp;  - python bot.py



\## Cheklovlar va tavsiyalar

\- Ushbu algoritm sahifa bo'yicha ishlaydi. Agar PDFda bitta sahifa juda katta bo'lsa (masalan, yuqori rezolyutsiyali rasm bilan), sahifani ichidan bo'lish mumkin emas — sizga PDFni tashqi vositalar bilan siqish yoki rasm rezolyutsiyasini pasaytirish kerak bo'ladi.

\- Katta fayllar bilan ishlash vaqt talab qiladi (ko'p marta PDF yozish amalga oshiriladi), shuning uchun hostingda yetarli CPU va xotira bo'lishi zarur.

\- Agar aniqroq nazorat va yaxshiroq kompressiya kerak bo'lsa, `qpdf`/`ghostscript` yoki `pikepdf` kabi vositalardan foydalanish va rasmlarni qayta siqish (recompress) tavsiya etiladi.



\## Takomillashtirishlarni taklif

\- Asinxron yuklash/prosess qilish (celery yoki background tasks).

\- Rasmli sahifalarni avtomatik siqish uchun qo'shimcha modul qo'shish (masalan, pillow + pdfimagerasterizer).

\- Foydalanuvchiga partiyalar hajmi uchun sozlamalar berish (/settings).



