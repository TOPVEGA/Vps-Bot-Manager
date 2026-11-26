# © VEGA — Intellectual Property Rights

# Respect for Copyright and Content Protection

# In this project, we are committed to respecting community laws, protecting intellectual property rights, and appreciating the efforts of all creators and content owners.

# "All rights are reserved to their original owners, and this project does not constitute a waiver of any intellectual property rights belonging to other parties.

# © VEGA — All rights related to this project are reserved to their owners."

# Supporting Creators is a Responsibility

# - Creativity is the fruit of effort that deserves appreciation and respect.
# - Protecting copyright contributes to building a more just digital community.
# - Usage licenses and redistribution terms must be respected.
# - We reject unauthorized use of any content protected by copyright.

# Responsible Use Pledge

# By using this project, you pledge to respect intellectual property rights and not to copy or redistribute any protected content without obtaining the necessary permission or license.

# Be a partner in protecting creativity, and do not be a cause of rights violations.

# © VEGA | By: @TopVeGa All Rights Reserved

import telegram
from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Updater, CommandHandler, CallbackQueryHandler
from telegram.error import TelegramError

import os
import re
import time
import subprocess
import psutil

TOKEN = os.environ.get("FACTORY_TOKEN", "ضع_توكن_المصنع_هنا")
ADMIN = int(os.environ.get("ADMIN_ID", "ضع_معرف_المدير_هنا"))


def bytes2human(n):
    symbols = ('K', 'M', 'G', 'T', 'P', 'E', 'Z', 'Y')
    prefix = {}
    for i, s in enumerate(symbols):
        prefix[s] = 1 << (i + 1) * 10
    for s in reversed(symbols):
        if n >= prefix[s]:
            value = float(n) / prefix[s]
            return '%.1f%s' % (value, s)
    return "%sB" % n


def print_memory(nt):
    memory = ""
    for name in nt._fields:
        value = getattr(nt, name)
        if name != 'percent':
            value = bytes2human(value)
        else:
            value = str(value) + '%'
        memory += name.capitalize() + ': \t' + str(value) + "\n"
    return memory


def _is_admin(chat_id):
    return chat_id == ADMIN


def _safe_service_name(name):
    return bool(re.match(r'^[A-Za-z0-9._@-]+$', name or ''))


def info_text():
    info = "*---- معلومات الخادم ----*\n\n"
    cpu = "*--المعالج (CPU)--*\n"
    cpu += "نسبة الاستخدام:\t" + str(psutil.cpu_percent()) + "%\n"
    freq = str(psutil.cpu_freq()).replace("scpufreq", '')
    cpu += "الترددات:\t" + freq + "\n"
    cpu += "الإحصائيات:\t" + str(psutil.cpu_stats()).replace("scpustats", "") + "\n"
    cpu += "عدد الأنوية:\t" + str(psutil.cpu_count()) + "\n\n"
    ram = '*--الذاكرة العشوائية (RAM)--*\n' + print_memory(psutil.virtual_memory()) + "\n"
    swap = '*--ذاكرة التبديل (SWAP)--*\n' + print_memory(psutil.swap_memory()) + "\n"
    return info + cpu + ram + swap


def disk_text():
    usage = psutil.disk_usage('/')
    return (
        "*معلومات القرص*\n\n"
        "الإجمالي:\t" + bytes2human(usage.total) + "\n"
        "المستخدم:\t" + bytes2human(usage.used) + "\n"
        "المتاح:\t" + bytes2human(usage.free) + "\n"
        "النسبة:\t" + str(usage.percent) + "%"
    )


def uptime_text():
    boot = psutil.boot_time()
    uptime_seconds = int(time.time() - boot)
    days = uptime_seconds // 86400
    hours = (uptime_seconds % 86400) // 3600
    minutes = (uptime_seconds % 3600) // 60
    seconds = uptime_seconds % 60
    boot_str = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(boot))
    return (
        "*مدة التشغيل*\n\n"
        "منذ:\t" + boot_str + "\n"
        "المدة:\t" + "%d يوم، %d ساعة، %d دقيقة، %d ثانية" % (days, hours, minutes, seconds)
    )


def top_text():
    procs = []
    for p in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
        try:
            procs.append(p.info)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    top_cpu = sorted(procs, key=lambda x: x.get('cpu_percent') or 0, reverse=True)[:5]
    text = "*أعلى العمليات استهلاكا (CPU)*\n\n"
    for p in top_cpu:
        text += "`%s` — %s%%\n" % (p.get('name', '?'), p.get('cpu_percent', 0))
    return text


def panel_text():
    return (
        "*لوحة التحكم*\n\n"
        "مرحبا بك في لوحة إدارة الخادم.\n"
        "اختر العملية المطلوبة من الأزرار أدناه:"
    )


def panel_keyboard():
    keyboard = [
        [InlineKeyboardButton("معلومات الخادم", callback_data='info'),
         InlineKeyboardButton("القرص", callback_data='disk')],
        [InlineKeyboardButton("مدة التشغيل", callback_data='uptime'),
         InlineKeyboardButton("أعلى العمليات", callback_data='top')],
        [InlineKeyboardButton("تحديث النظام", callback_data='upgrade'),
         InlineKeyboardButton("إعادة تشغيل خدمة", callback_data='restart_help')],
        [InlineKeyboardButton("إعادة تشغيل الخادم", callback_data='reboot_confirm')],
        [InlineKeyboardButton("تحديث اللوحة", callback_data='refresh')],
    ]
    return InlineKeyboardMarkup(keyboard)


def start_cmd(update, context):
    chat_id = update.message.chat_id
    if not _is_admin(chat_id):
        context.bot.send_message(chat_id=chat_id, text="*عذرا، غير مسموح لك*",
                                 parse_mode=telegram.ParseMode.MARKDOWN)
        return
    context.bot.send_message(chat_id=chat_id, text=panel_text(),
                             parse_mode=telegram.ParseMode.MARKDOWN,
                             reply_markup=panel_keyboard())


def panel_callback(update, context):
    query = update.callback_query
    chat_id = query.message.chat_id

    if not _is_admin(chat_id):
        query.answer("غير مسموح لك")
        return

    data = query.data
    bot = context.bot

    if data == 'info':
        query.answer()
        bot.send_message(chat_id=chat_id, text=info_text(),
                         parse_mode=telegram.ParseMode.MARKDOWN)

    elif data == 'disk':
        query.answer()
        bot.send_message(chat_id=chat_id, text=disk_text(),
                         parse_mode=telegram.ParseMode.MARKDOWN)

    elif data == 'uptime':
        query.answer()
        bot.send_message(chat_id=chat_id, text=uptime_text(),
                         parse_mode=telegram.ParseMode.MARKDOWN)

    elif data == 'top':
        query.answer()
        bot.send_message(chat_id=chat_id, text=top_text(),
                         parse_mode=telegram.ParseMode.MARKDOWN)

    elif data == 'upgrade':
        query.answer("جار التحديث...")
        bot.send_message(chat_id=chat_id,
                         text="*جار تحديث النظام... قد يستغرق وقتا.*",
                         parse_mode=telegram.ParseMode.MARKDOWN)
        try:
            subprocess.run('apt update && apt -y upgrade', shell=True,
                           check=True, timeout=600, capture_output=True)
            bot.send_message(chat_id=chat_id, text="تم تحديث النظام بنجاح",
                             parse_mode=telegram.ParseMode.MARKDOWN)
        except subprocess.CalledProcessError as e:
            bot.send_message(chat_id=chat_id,
                             text="فشل تحديث النظام\n`%s`" % e.stderr.decode(errors='ignore'),
                             parse_mode=telegram.ParseMode.MARKDOWN)
        except subprocess.TimeoutExpired:
            bot.send_message(chat_id=chat_id, text="انتهت مهلة تحديث النظام",
                             parse_mode=telegram.ParseMode.MARKDOWN)

    elif data == 'restart_help':
        query.answer()
        bot.send_message(chat_id=chat_id,
                         text="*إعادة تشغيل خدمة*\n\n"
                              "أرسل الأمر بهذا الشكل:\n"
                              "`/restart_service <اسم الخدمة>`\n\n"
                              "مثال:\n`/restart_service nginx`",
                         parse_mode=telegram.ParseMode.MARKDOWN)

    elif data == 'reboot_confirm':
        query.answer()
        keyboard = [[InlineKeyboardButton("نعم، أعد التشغيل", callback_data='reboot_do'),
                     InlineKeyboardButton("إلغاء", callback_data='reboot_cancel')]]
        bot.send_message(chat_id=chat_id,
                         text="*هل أنت متأكد من إعادة تشغيل الخادم؟*\n"
                              "سيتوقف البوت وكل الخدمات مؤقتا.",
                         parse_mode=telegram.ParseMode.MARKDOWN,
                         reply_markup=InlineKeyboardMarkup(keyboard))

    elif data == 'reboot_do':
        query.answer()
        bot.send_message(chat_id=chat_id, text="*جار إعادة تشغيل الخادم...*",
                         parse_mode=telegram.ParseMode.MARKDOWN)
        os.system('reboot')

    elif data == 'reboot_cancel':
        query.answer("تم الإلغاء")
        bot.send_message(chat_id=chat_id, text="تم إلغاء إعادة التشغيل")

    elif data == 'refresh':
        query.answer("تم التحديث")
        try:
            bot.edit_message_text(chat_id=chat_id,
                                  message_id=query.message.message_id,
                                  text=panel_text(),
                                  parse_mode=telegram.ParseMode.MARKDOWN,
                                  reply_markup=panel_keyboard())
        except TelegramError:
            pass


def info_cmd(update, context):
    chat_id = update.message.chat_id
    if not _is_admin(chat_id):
        context.bot.send_message(chat_id=chat_id, text="*عذرا، غير مسموح لك*",
                                 parse_mode=telegram.ParseMode.MARKDOWN)
        return
    context.bot.send_message(chat_id=chat_id, text=info_text(),
                             parse_mode=telegram.ParseMode.MARKDOWN)


def reboot_cmd(update, context):
    chat_id = update.message.chat_id
    if not _is_admin(chat_id):
        context.bot.send_message(chat_id=chat_id, text="*عذرا، غير مسموح لك*",
                                 parse_mode=telegram.ParseMode.MARKDOWN)
        return
    context.bot.send_message(chat_id=chat_id, text="*جار إعادة تشغيل الخادم...*",
                             parse_mode=telegram.ParseMode.MARKDOWN)
    os.system('reboot')


def restart_service_cmd(update, context):
    chat_id = update.message.chat_id
    if not _is_admin(chat_id):
        context.bot.send_message(chat_id=chat_id, text="*عذرا، غير مسموح لك*",
                                 parse_mode=telegram.ParseMode.MARKDOWN)
        return

    args = context.args
    if not args:
        context.bot.send_message(chat_id=chat_id,
                                 text="*الاستخدام:* `/restart_service <اسم الخدمة>`\n"
                                      "مثال: `/restart_service nginx`",
                                 parse_mode=telegram.ParseMode.MARKDOWN)
        return

    service_name = args[0]
    if not _safe_service_name(service_name):
        context.bot.send_message(chat_id=chat_id,
                                 text="*اسم الخدمة غير صالح.*\n"
                                      "يسمح فقط بالحروف والأرقام والنقاط والشرطات.",
                                 parse_mode=telegram.ParseMode.MARKDOWN)
        return

    try:
        subprocess.run(['service', service_name, 'restart'],
                       check=True, capture_output=True, timeout=60)
        message = "تمت إعادة تشغيل الخدمة `%s` بنجاح" % service_name
    except subprocess.CalledProcessError as e:
        message = "فشل إعادة تشغيل الخدمة `%s`\n%s" % (service_name, e.stderr.decode(errors='ignore'))
    except subprocess.TimeoutExpired:
        message = "انتهت مهلة إعادة تشغيل الخدمة `%s`" % service_name

    context.bot.send_message(chat_id=chat_id, text=message,
                             parse_mode=telegram.ParseMode.MARKDOWN)


def upgrade_cmd(update, context):
    chat_id = update.message.chat_id
    if not _is_admin(chat_id):
        context.bot.send_message(chat_id=chat_id, text="*عذرا، غير مسموح لك*",
                                 parse_mode=telegram.ParseMode.MARKDOWN)
        return
    context.bot.send_message(chat_id=chat_id,
                             text="*جار تحديث النظام... قد يستغرق وقتا.*",
                             parse_mode=telegram.ParseMode.MARKDOWN)
    try:
        subprocess.run('apt update && apt -y upgrade', shell=True,
                       check=True, timeout=600, capture_output=True)
        message = "تم تحديث النظام بنجاح"
    except subprocess.CalledProcessError as e:
        message = "فشل تحديث النظام\n%s" % e.stderr.decode(errors='ignore')
    except subprocess.TimeoutExpired:
        message = "انتهت مهلة تحديث النظام"
    context.bot.send_message(chat_id=chat_id, text=message,
                             parse_mode=telegram.ParseMode.MARKDOWN)


def alert_cmd(context):
    cpuval = psutil.cpu_percent(interval=1)
    if cpuval > 80.0:
        context.bot.send_message(chat_id=ADMIN,
                                 text="*تنبيه: ارتفاع استخدام المعالج*\nالنسبة:\t" + str(cpuval) + "%",
                                 parse_mode=telegram.ParseMode.MARKDOWN)

    ramval = psutil.virtual_memory()[2]
    if ramval > 80.0:
        context.bot.send_message(chat_id=ADMIN,
                                 text="*تنبيه: ارتفاع استخدام الذاكرة*\nالنسبة:\t" + str(ramval) + "%",
                                 parse_mode=telegram.ParseMode.MARKDOWN)