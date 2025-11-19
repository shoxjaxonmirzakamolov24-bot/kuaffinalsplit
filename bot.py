#!/usr/bin/env python3
import os
import logging
import tempfile
from io import BytesIO

from telegram import Update, Document
from telegram.ext import Updater, CommandHandler, MessageHandler, Filters, CallbackContext

from PyPDF2 import PdfReader, PdfWriter

# Konfiguratsiya
BOT_TOKEN = os.environ.get("8484819844:AAEBUSW37NUx4tKqEjLF9Cl-Nm42WnrsUvU")  # ENV ga BOT_TOKEN qo'ying
MAX_INPUT_SIZE = 200 * 1024 * 1024  # 200 MB
MIN_PART_SIZE = 5 * 1024 * 1024     # 5 MB
MAX_PART_SIZE = 9 * 1024 * 1024     # 9 MB
TARGET_PART_SIZE = (MIN_PART_SIZE + MAX_PART_SIZE) // 2  # taxminiy maqsad (≈7 MB)

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)


def start(update: Update, context: CallbackContext):
    update.message.reply_text(
        "Salom! Men PDF bo'luvchi botman.\n"
        "Mengga PDF yuboring (eng ko'p 200 MB). Men uni sahifalar bo'yicha bo'lib, "
        "har bir chiqish fayli taxminan 5–9 MB bo'lishga harakat qilaman."
    )


def help_command(update: Update, context: CallbackContext):
    update.message.reply_text("PDF yuboring, men bo'lib qaytaraman.")


def process_pdf_bytes(pdf_path: str):
    """
    pdf_pathdagi faylni o'qib, sahifalar bo'yicha partiyalarga bo'lib,
    har bir partiyani bytes ko'rinishida ro'yxatga qaytaradi.
    Algoritm: greedy — sahifalarni birma-bir qo'shib, yozilgan PDF hajmi targetga yetganda ajratadi.
    """
    reader = PdfReader(pdf_path)
    total_pages = len(reader.pages)
    parts = []

    i = 0
    while i < total_pages:
        # boshlang'ich j = i
        j = i
        # tez yozish uchun writerni sahifalar qo'shish bilan sinab boramiz
        while j < total_pages:
            writer = PdfWriter()
            for k in range(i, j + 1):
                writer.add_page(reader.pages[k])
            bio = BytesIO()
            writer.write(bio)
            size = bio.getbuffer().nbytes

            # Agar bitta sahifa allaqachon MAX dan katta bo'lsa -> bo'lib bo'lmaydi
            if size > MAX_PART_SIZE and j == i:
                # Bu sahifa o'zi juda katta — qayta ishlash yoki siqish zarur
                raise ValueError(
                    f"Sahifa {i+1} o'zi {size/(1024*1024):.2f} MB, "
                    "bu holatda sahifani bo'lish mumkin emas. Iltimos, PDFni optimallashtiring."
                )

            # Agar hajm MAX dan oshgan bo'lsa, oxirgi qo'shilgan sahifani olmaysiz
            if size > MAX_PART_SIZE:
                # finalize without the last added page (i..j-1)
                writer2 = PdfWriter()
                for k in range(i, j):
                    writer2.add_page(reader.pages[k])
                bio2 = BytesIO()
                writer2.write(bio2)
                parts.append(bio2.getvalue())
                i = j  # keyingi partiya j dan boshlanadi
                break

            # Agar hajm min_size ga yetgan bo'lsa — paketni yakunlaymiz
            if size >= MIN_PART_SIZE:
                parts.append(bio.getvalue())
                i = j + 1
                break

            # Aks holda yana bir sahifa qo'shamiz
            j += 1
        else:
            # reach end without meeting MIN_PART_SIZE — finalize whatever we have
            writer = PdfWriter()
            for k in range(i, total_pages):
                writer.add_page(reader.pages[k])
            bio = BytesIO()
            writer.write(bio)
            parts.append(bio.getvalue())
            break

    return parts


def handle_document(update: Update, context: CallbackContext):
    doc: Document = update.message.document
    if not doc:
        update.message.reply_text("Hech qanday hujjat topilmadi.")
        return

    if doc.mime_type != "application/pdf" and not doc.file_name.lower().endswith(".pdf"):
        update.message.reply_text("Iltimos, PDF yuboring.")
        return

    file_size = doc.file_size or 0
    if file_size > MAX_INPUT_SIZE:
        update.message.reply_text(f"Fayl juda katta ({file_size/(1024*1024):.1f} MB). Maksimum {MAX_INPUT_SIZE/(1024*1024):.0f} MB.")
        return

    msg = update.message.reply_text("PDF qabul qilindi, ishlayapman... Iltimos kuting.")

    try:
        tf = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
        file_path = tf.name
        tf.close()
        doc.get_file().download(custom_path=file_path)
        logger.info("Fayl saqlandi: %s", file_path)

        parts = process_pdf_bytes(file_path)

        if not parts:
            update.message.reply_text("Hech qanday bo'linma hosil bo'lmadi.")
            return

        base_name = os.path.splitext(doc.file_name or "output.pdf")[0]
        for idx, pdata in enumerate(parts, start=1):
            bio = BytesIO(pdata)
            bio.seek(0)
            fname = f"{base_name}_part{idx}.pdf"
            # Telegramga yuborish
            update.message.reply_document(document=bio, filename=fname)
        msg.edit_text(f"Tugatildi. {len(parts)} qism yaratildi.")
    except ValueError as e:
        logger.exception("Qayta ishlashda xato")
        update.message.reply_text(f"Xatolik: {e}")
    except Exception as e:
        logger.exception("Xatolik")
        update.message.reply_text(f"Xatolik yuz berdi: {e}")
    finally:
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
        except Exception:
            pass


def main():
    token = BOT_TOKEN
    if not token:
        print("BOT_TOKEN muhit o'zgaruvchisiga qiymat qo'ying.")
        return

    updater = Updater(token=token, use_context=True)
    dp = updater.dispatcher

    dp.add_handler(CommandHandler("start", start))
    dp.add_handler(CommandHandler("help", help_command))
    dp.add_handler(MessageHandler(Filters.document, handle_document))

    updater.start_polling()
    logger.info("Bot ishga tushdi.")
    updater.idle()


if __name__ == "__main__":
    main()