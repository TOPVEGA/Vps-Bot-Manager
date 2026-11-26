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



from ons import *
from telegram.ext import Updater, CommandHandler, CallbackQueryHandler


def main():
    if "ضع_" in TOKEN:
        raise SystemExit("خطأ: لم تضع توكن البوت في ons.py")
    if not isinstance(ADMIN, int):
        raise SystemExit("خطأ: ADMIN_ID غير صحيح في ons.py")

    updater = Updater(TOKEN, use_context=True,
                      request_kwargs={'read_timeout': 20, 'connect_timeout': 20})
    dp = updater.dispatcher

    dp.add_handler(CommandHandler('start', start_cmd))
    dp.add_handler(CommandHandler('panel', start_cmd))
    dp.add_handler(CommandHandler('info', info_cmd))
    dp.add_handler(CommandHandler('reboot', reboot_cmd))
    dp.add_handler(CommandHandler('restart_service', restart_service_cmd))
    dp.add_handler(CommandHandler('upgrade', upgrade_cmd))

    dp.add_handler(CallbackQueryHandler(panel_callback))

    j = updater.job_queue
    j.run_repeating(alert_cmd, interval=7200, first=10)

    print("البوت يعمل الآن...")
    updater.start_polling()
    updater.idle()


if __name__ == '__main__':
    main()