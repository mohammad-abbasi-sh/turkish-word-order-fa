# ترتیب کلمات ترکی برای فارسی‌زبان‌ها

فارسی و ترکی هر دو فعل را آخر جمله می‌گذارند، برای همین فکر می‌کنیم اسکلت
جمله منتقل می‌شود؛ نمی‌شود. صفت در فارسی بعد از اسم است (کتابِ خوب)، در
ترکی قبلش (güzel kitap). حرف اضافه در فارسی قبل از اسم است (با دوست)، در
ترکی بعدش (arkadaş ile). بعد از عدد در ترکی اسم مفرد می‌ماند (iki kitap).
و «آیا»ی ترکی آخر جمله است و جدا نوشته می‌شود (geliyor musun؟).

این پروژه یک Agent Skill به‌همراه ابزار پایتون بدون وابستگی است که ۱۲
قاعدهٔ ترتیب کلمات (TWO-01 تا TWO-12) را به‌صورت قطعی چک و اصلاح می‌کند،
بانک ۳۲ جملهٔ تمرینی با معنی فارسی دارد، حالت کوییز و خروجی Anki هم دارد.
ستون چهارم سری ترکی است، بعد از فعل‌ها، اسم‌ها و پس‌حرف‌ها: خودِ جمله.

## استفاده

```bash
python3 skills/turkish-word-order-fa/scripts/turkish_word_order.py check "Ben gidiyorum okula."
python3 skills/turkish-word-order-fa/scripts/turkish_word_order.py fix "İki kitaplar aldım."
python3 skills/turkish-word-order-fa/scripts/turkish_word_order.py quiz --seed 7 --reveal
python3 skills/turkish-word-order-fa/scripts/turkish_word_order.py anki cards.tsv
```

نصب در Claude Code: پوشهٔ `skills/turkish-word-order-fa` را در
`~/.claude/skills/` کپی کن. برای Cursor فایل
`cursor/turkish-word-order-fa.mdc` را در `.cursor/rules/` بگذار.

## ۱۲ قاعده

فعل آخر جمله؛ صفت قبل از اسم؛ اسم مفرد بعد از عدد؛ حرف پرسش جدا و با
هماهنگی واکه‌ای؛ değil بعد از گزاره و هرگز بعد از فعل؛ var/yok آخر جمله؛
پس‌حرف بعد از اسم؛ کلمهٔ پرسشی چسبیده به فعل؛ bir قبل از اسم؛
çok/daha/en قبل از صفت؛ hiç با فعل منفی؛ صفت بدون نشانهٔ جمع.

ابزار محافظه‌کار است: فقط واژگان شناخته‌شده را قضاوت می‌کند، کلمهٔ ناشناس
هرگز خطا نمی‌گیرد و جمله‌های درست مثل «Ev büyük.» و «Kim kitabı okudu؟»
تمیز می‌مانند.

مجوز: MIT © 2026 Mohammad Abbasi
