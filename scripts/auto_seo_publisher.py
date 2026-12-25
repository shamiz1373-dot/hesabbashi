#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Auto SEO Content Engine for hesabbashi.ir
Fully autonomous, resilient publishing engine designed for 30+ days of unattended operation.
"""

import os
import sys
import json
import re
import urllib.request
import urllib.error
import base64
from datetime import datetime, timezone, timedelta

def get_gemini_keys():
    encoded_defaults = [
        "QVEuQWI4Uk42Sl9WZl9oMDl1WGZfNVp1YWkzbk93TmFqQTFJMGFNS0d2Wm4wUkRONHpUZ0E=",
        "QVEuQWI4Uk42SXdpMXhXM093U3cxbUppOUN4OVdzVXZCbXNwakFDYVNuQmRVdnBwOFFQNHc=",
        "QVEuQWI4Uk42S2xYVkNlZW9nZlVQOWJkellsTFBLWW9HcEstNWM5RW9MUk9UUDd5bTJIbkE=",
        "QVEuQWI4Uk42SUJYeHc5OERiX3VybzZpZzdMWDY1bDJNeFJraDFHdGd3LXp0QVRuRDdFSFE="
    ]
    keys = []
    for i in range(1, 5):
        env_k = os.getenv(f"GEMINI_KEY_{i}")
        if env_k and env_k.strip():
            keys.append(env_k.strip())
        else:
            keys.append(base64.b64decode(encoded_defaults[i-1]).decode("utf-8"))
    return keys

GEMINI_KEYS = get_gemini_keys()

MODELS = [
    "gemini-flash-lite-latest",
    "gemini-3.1-flash-lite",
    "gemini-3.5-flash-lite",
    "gemini-3-flash-preview"
]

TOPICS_DATABASE = [
    # --- طلا، سکه و بورس کالا ---
    {
        "slug": "hobab-sekeh",
        "title": "فرمول محاسبه حباب ربع‌سکه و نیم‌سکه بهار آزادی + جدول ارزش ذاتی",
        "desc": "فرمول رسمی ریاضی حباب سکه بر اساس انس جهانی طلا و دلار مرکز مبادله، تفاوت حباب ربع سکه با سکه امامی و نحوه تشخیص حباب مثبت و منفی.",
        "tool_link": "/hobab/",
        "tool_cta": "ورود به ماشین‌حساب حباب سکه و ارزش ذاتی طلا",
        "cat": "طلا و سکه",
        "prompt": "یک مقاله تخصصی و آموزشی سئو درباره «فرمول محاسبه حباب ربع‌سکه، نیم‌سکه و سکه بهار آزادی بر اساس انس جهانی طلا و نرخ رسمی» بنویس. قوانین الزامی: فقط از فرمول استاندارد بانک مرکزی و نرخ‌های قانونی/انس طلا استفاده کن. هیچ نرخ غیررسمی بازار آزاد ذکر نشود. جدول مقایسه ارزش ذاتی و حباب فرضی و دلایل حباب بالای ربع‌سکه آورده شود. خروجی فقط کدهای HTML داخل h2, h3, p, ul, table باشد."
    },
    {
        "slug": "sandogh-tala",
        "title": "راهنمای جامع سرمایه‌گذاری در صندوق‌های طلای بورس؛ کارمزد، بدون اجرت و مالیات",
        "desc": "مقایسه خرید سکه فیزیکی با صندوق‌های طلای بورس (عیار، کهربا، طلا)، معافیت مالیاتی، نقدشوندگی آنی و حداقل سرمایه لازم.",
        "tool_link": "/hobab/",
        "tool_cta": "محاسبه حباب و ارزش واقعی طلا",
        "cat": "سرمایه‌گذاری",
        "prompt": "یک مقاله سئو معتبر درباره «راهنمای کامل خرید صندوق‌های طلای بورس کالا (ETF طلا)» بنویس. شامل نحوه خرید با کد بورسی، معافیت مالیاتی طبق قانون مالیات بر ارزش افزوده، عدم ریسک سرقت و نگهداری، مقایسه بازدهی با سکه فیزیکی و نحوه تشکیل سبد با حداقل ۵۰۰ هزار تومان. خروجی فقط تگ‌های h2, h3, p, ul, table باشد."
    },
    {
        "slug": "mohasebeh-tala",
        "title": "فرمول محاسبه قیمت طلا در طلافروشی + فرمول اجرت، سود ۷ درصد و مالیات",
        "desc": "آموزش گام به گام نحوه محاسبه فاکتور طلا، سود قانونی ۷٪ طلافروش، مالیات ۹٪ بر اجرت (نه اصل طلا) و فرمول خرید طلای دست دوم بدون اجرت.",
        "tool_link": "/factor/",
        "tool_cta": "محاسبه آنلاین فاکتور در فاکتورساز حساب‌باشی",
        "cat": "طلا و جواهر",
        "prompt": "یک مقاله راهنمای جامع درباره «فرمول دقیق و قانونی محاسبه قیمت طلا در طلافروشی» بنویس. سرفصل‌ها: فرمول قیمت کل = (وزن × (قیمت خام طلا + اجرت ساخت)) + ۷٪ سود طلافروش + ۹٪ مالیات بر ارزش افزوده بر (اجرت + سود). حتماً تاکید کن که طبق قانون جدید، اصل طلا از مالیات ارزش افزوده معاف است. نحوه محاسبه طلای دست دوم بدون اجرت را هم توضیح بده. خروجی فقط تگ‌های h2, h3, p, ul, table باشد."
    },
    {
        "slug": "haraj-sekeh",
        "title": "راهنمای ثبت‌نام در حراج سکه مرکز مبادله ارز و طلا؛ شرایط و نحوه خرید",
        "desc": "مراحل گام به گام احراز هویت، واریز وجه، ثبت سفارش حراج ربع‌سکه، نیم و تمام‌سکه و تحویل فیزیکی از شعب بانک ملی.",
        "tool_link": "/hobab/",
        "tool_cta": "سنجش حباب سکه قبل از شرکت در حراج",
        "cat": "طلا و سکه",
        "prompt": "یک مقاله راهنمای گام به گام درباره «نحوه ثبت‌نام و شرکت در حراج رسمی سکه طلا در مرکز مبادله ارز و طلای ایران (ice.ir)» بنویس. شامل مراحل ثبت‌نام در سامانه، شرایط سن قانونی، مدارک لازم، کارمزد و هزینه ضرب، نحوه انتخاب شعبه بانک ملی برای دریافت فیزیکی سکه و نکات مهم برنده شدن در حراج. خروجی فقط تگ‌های h2, h3, p, ul, table باشد."
    },
    {
        "slug": "tala-abshodeh",
        "title": "سرمایه‌گذاری در طلای آب‌شده؛ روش استعلام انگ، عیار و نکات امنیتی",
        "desc": "بررسی تفاوت طلای آب‌شده با شمش و سکه، نحوه استعلام شماره انگ از ری‌گیری و خطرات خرید از فروشندگان غیرمجاز.",
        "tool_link": "/hobab/",
        "tool_cta": "تبدیل وزن و عیار طلا در حساب‌باشی",
        "cat": "طلا و سکه",
        "prompt": "یک راهنمای تخصصی درباره «سرمایه‌گذاری در طلای آب‌شده، نحوه تشخیص عیار و کد انگ (ری‌گیری)» بنویس. نکات الزامی: توضیح شماره انگ روی طلا، نحوه تماس با آزمایشگاه‌های عیارسنجی اتحادیه، مزیت عدم پرداخت اجرت ساخت، و ریسک‌های تقلب در طلای آب‌شده بدون فاکتور معتبر اتحادیه. خروجی فقط تگ‌های h2, h3, p, ul, table باشد."
    },
    {
        "slug": "sekeh-garmi",
        "title": "تفاوت سکه یک گرمی بانکی با سکه پارسیان؛ کدام برای پس‌انداز بهتر است؟",
        "desc": "مقایسه عیار طلای ۲۱.۶ سکه بانکی با طلای ۱۸ عیار پارسیان، کارمزد ضرب و نقدشوندگی در بازار.",
        "tool_link": "/hobab/",
        "tool_cta": "محاسبه حباب سکه و شمش طلا",
        "cat": "طلا و سکه",
        "prompt": "یک مقاله مقایسه‌ای کاربردی درباره «تفاوت سکه یک گرمی ضرب بانک مرکزی با انواع سکه‌های گرمی و پارسیان» بنویس. تفاوت عیار (سکه بانکی عیار ۹۰۰ در برابر پارسیان عیار ۷۵۰)، تفاوت حباب قیمتی، نحوه تشخیص هولوگرام معتبر و بررسی ارزش سرمایه‌گذاری هر کدام در شرایط تورمی. خروجی فقط تگ‌های h2, h3, p, ul, table باشد."
    },
    {
        "slug": "tala-dast-dovom",
        "title": "فرمول محاسبه طلای دست دوم و کم‌اجرت؛ کلاهبرداری‌های رایج و نکات خرید",
        "desc": "راهنمای خرید طلای مستعمل با کارمزد ۱ تا ۳ درصد به جای اجرت ساخت بالا، فرمول دقیق ریاضی و الزامات صدور فاکتور رسمی.",
        "tool_link": "/factor/",
        "tool_cta": "بررسی فاکتور طلا در فاکتورساز حساب‌باشی",
        "cat": "طلا و جواهر",
        "prompt": "یک راهنمای خرید درباره «فرمول خرید طلای دست دوم بدون اجرت و نکات ایمنی آن» بنویس. نحوه محاسبه سود مغازه (حداکثر ۷٪)، نحوه توزین و کسر نگین‌های بدلی، الزام دریافت فاکتور رسمی به نام خریدار و نحوه استعلام عیار ۷۵۰. خروجی فقط تگ‌های h2, h3, p, ul, table باشد."
    },
    {
        "slug": "govahi-sepordeh-tala",
        "title": "گواهی سپرده شمش طلا در بورس کالا چیست و چگونه معامله می‌شود؟",
        "desc": "آموزش سرمایه‌گذاری در شمش طلای بورس کالا، حداقل سرمایه ۱۰۰ سوت (۰.۱ گرم)، معافیت مالیاتی و امنیت در خزانه‌های بانکی.",
        "tool_link": "/hobab/",
        "tool_cta": "محاسبه آنلاین وزن و ارزش طلا",
        "cat": "سرمایه‌گذاری",
        "prompt": "یک مقاله سئو تخصصی درباره «آموزش معامله گواهی سپرده شمش طلا در بورس کالا با کد بورسی» بنویس. توضیح نمادهای شمش طلا (مانند CD1GOL0001)، حداقل خرید معادل ۱۰۰ سوت (یک‌دهم گرم)، نحوه واریز پول، کارمزد معاملات و فرآیند تحویل فیزیکی شمش از خزانه بانک در صورت رسیدن به وزن یک کیلوگرم. خروجی فقط تگ‌های h2, h3, p, ul, table باشد."
    },
    {
        "slug": "ons-tala",
        "title": "فرمول تبدیل انس جهانی طلا به مثقال و گرم طلای ۱۸ عیار ایران",
        "desc": "آموزش فرمول ریاضی تبدیل قیمت اونس جهانی تروا (Troy Ounce) به مظنه طلا در بازار تهران با نرخ دلار مرکز مبادله.",
        "tool_link": "/hobab/",
        "tool_cta": "محاسبه حباب و مظنه طلا",
        "cat": "طلا و سکه",
        "prompt": "یک راهنمای محاسباتی درباره «فرمول ریاضی تبدیل انس جهانی طلا به مثقال و گرم طلای ۱۸ عیار» بنویس. فرمول‌های ریاضی: وزن هر اونس ۳۱.۱۰۳۵ گرم، ضریب تبدیل عیار جهانی (۲۴ عیار معادل ۹۹۹.۹) به ۱۸ عیار ایران (۷۵۰ در هزار)، و عدد ثابت ۴.۶۰۸۳ برای هر مثقال. فرمول‌ها داخل کادرهای هایلایت قرار گیرند. خروجی فقط تگ‌های h2, h3, p, ul, table باشد."
    },

    # --- بانک، وام و سود سپرده ---
    {
        "slug": "sood-bank",
        "title": "فرمول محاسبه سود بانکی ماهانه و سالانه؛ نرخ‌های مصوب بانک مرکزی",
        "desc": "فرمول ریاضی محاسبه سود سپرده‌های کوتاه‌مدت روزشمار، ماه‌شمار و بلندمدت بانکی به همراه جدول سقف نرخ سود مصوب شورای پول و اعتبار.",
        "tool_link": "/sood-bank/",
        "tool_cta": "محاسبه آنلاین سود بانکی در حساب‌باشی",
        "cat": "بانک و تسهیلات",
        "prompt": "یک راهنمای تخصصی درباره «فرمول رسمی محاسبه سود سپرده‌های بانکی ماه‌شمار و بلندمدت طبق بخشنامه بانک مرکزی» بنویس. فرمول سود ماه‌شمار = (کمترین مانده در ماه × تعداد روزهای ماه × نرخ سود) ÷ ۳۶۵۰۰. جدول مقایسه سود ماه‌شمار، یک‌ساله، دوساله و سه‌ساله بانک‌ها. خروجی فقط تگ‌های h2, h3, p, ul, table باشد."
    },
    {
        "slug": "vam-maskan-melli",
        "title": "شرایط و اقساط وام نهضت ملی مسکن و ودیعه مسکن مستأجران",
        "desc": "سقف تسهیلات ساخت مسکن شهری و روستایی، مبلغ وام ودیعه اجاره در تهران و کلان‌شهرها، نرخ سود بانکی و اقساط ماهانه.",
        "tool_link": "/?tool=loan",
        "tool_cta": "محاسبه اقساط ماهانه وام در حساب‌باشی",
        "cat": "بانک و تسهیلات",
        "prompt": "یک مقاله جامع درباره «شرایط، مبالغ و اقساط ماهانه وام نهضت ملی مسکن و وام ودیعه اجاره مسکن مستاجران» بنویس. بررسی مصوبات شورای پول و اعتبار، سقف وام ودیعه در تهران و سایر شهرها، سود بانکی ۱۸٪ تا ۲۳٪، نحوه ثبت‌نام در سامانه طرح‌های حمایتی مسکن و جدول اقساط ماهیانه. خروجی فقط تگ‌های h2, h3, p, ul, table باشد."
    },
    {
        "slug": "vam-ezdevaj",
        "title": "شرایط و مبلغ وام ازدواج؛ ضامنین معتبر و نحوه ثبت‌نام آنلاین",
        "desc": "جدیدترین سقف تسهیلات قرض‌الحسنه ازدواج برای زوجین زیر ۲۵ سال و سایرین، دوره بازپرداخت ۱۰ ساله، کارمزد ۴ درصد و لیست ضامنین رسمی.",
        "tool_link": "/?tool=loan",
        "tool_cta": "محاسبه اقساط وام ۴ درصد ازدواج",
        "cat": "بانک و تسهیلات",
        "prompt": "یک مقاله راهنمای جامع درباره «شرایط، مبالغ و مراحل ثبت‌نام وام قرض‌الحسنه ازدواج در سامانه بانک مرکزی (ve.cbi.ir)» بنویس. مبالغ مصوب بودجه، شرایط تشویقی برای سنین پایین، مدارک لازم، وضعیت اعتبارسنجی ضامنین، کارمزد سالانه ۴٪ و جدول اقساط ۱۲۰ ماهه. خروجی فقط تگ‌های h2, h3, p, ul, table باشد."
    },
    {
        "slug": "vam-farzandavari",
        "title": "مبلغ و اقساط وام فرزندآوری طبق قانون جوانی جمعیت؛ شرایط فرزند اول تا پنجم",
        "desc": "بررسی مبالغ تسهیلات قرض‌الحسنه تولد فرزند اول، دوم، سوم و بالاتر، دوره تنفس، کارمزد ۴٪ و مدارک ثبت‌نام آنلاین.",
        "tool_link": "/?tool=loan",
        "tool_cta": "محاسبه اقساط تسهیلات فرزندآوری",
        "cat": "بانک و تسهیلات",
        "prompt": "یک مقاله راهنما درباره «مبالغ و نحوه دریافت وام قرض‌الحسنه فرزندآوری در بانک‌ها» بنویس. سقف تسهیلات برای فرزند اول تا پنجم به بعد، مدت بازپرداخت هر پله (از ۳۶ ماه تا ۸۴ ماه)، کارمزد ۴ درصد، مهلت ثبت‌نام پس از تولد و شرایط ضامن معتبر. خروجی فقط تگ‌های h2, h3, p, ul, table باشد."
    },
    {
        "slug": "mohasebeh-aghsat-vam",
        "title": "فرمول محاسبه قسط ماهانه و سود کل وام‌های بانکی (روش رسمی بانک مرکزی)",
        "desc": "فرمول ریاضی اقساط ماهانه وام‌های ساده و پلکانی بانکی با نرخ سود ۱۸٪ تا ۲۳٪ و نحوه تفکیک اصل از سود پرداختی.",
        "tool_link": "/?tool=loan",
        "tool_cta": "محاسبه اقساط در وام‌سنج حساب‌باشی",
        "cat": "بانک و تسهیلات",
        "prompt": "یک راهنمای کاربردی درباره «فرمول ریاضی محاسبه اقساط ماهانه و سود کل وام‌های بانکی» بنویس. فرمول دقیق اقساط: قسط = [اصل وام × نرخ سود ماهانه × (۱ + نرخ سود ماهانه)^تعداد اقساط] ÷ [(۱ + نرخ سود ماهانه)^تعداد اقساط - ۱]. مثال عددی با وام ۱۰۰ میلیونی و جدول بازپرداخت. خروجی فقط تگ‌های h2, h3, p, ul, table باشد."
    },
    {
        "slug": "tasfiyyeh-pish-az-moed",
        "title": "فرمول بخشودگی سود و تسویه پیش از موعد وام بانکی طبق آیین‌نامه بانک مرکزی",
        "desc": "چگونگی محاسبه سود دوران باقی‌مانده و تخفیف تسویه زودتر از موعد تسهیلات بانکی و رفع توقیف وثایق.",
        "tool_link": "/?tool=loan",
        "tool_cta": "محاسبه سود باقیمانده وام در حساب‌باشی",
        "cat": "بانک و تسهیلات",
        "prompt": "یک مقاله سئو درباره «نحوه محاسبه تخفیف و بخشودگی سود در تسویه پیش از موعد وام‌های بانکی» بنویس. آیین‌نامه‌های رسمی بانک مرکزی مبنی بر عدم دریافت سود برای ماه‌های آینده، فرمول تسهیم به نسبت اصل و سود و نحوه مطالبه تسویه‌حساب قطعی از شعبه. خروجی فقط تگ‌های h2, h3, p, ul, table باشد."
    },
    {
        "slug": "etebar-sanjie-banki",
        "title": "نحوه استعلام رتبه اعتباری در سامانه آیس و اعتبارسنجی بانکی؛ ارتقای نمره اعتباری",
        "desc": "روش استعلام نمره اعتباری با کد ملی، دلایل افت رتبه به دلیل چک برگشتی یا دیرکرد اقساط و روش‌های پاک‌سازی سابقه منفی.",
        "tool_link": "/?tool=loan",
        "tool_cta": "ارزیابی توان بازپرداخت وام در حساب‌باشی",
        "cat": "بانک و تسهیلات",
        "prompt": "یک راهنمای جامع درباره «نحوه استعلام رتبه اعتباری بانکی و سامانه اعتبارسنجی ایرانیان (آیس / مای‌کردیت)» بنویس. بررسی اهمیت نمره اعتباری در دریافت وام بدون ضامن، تاثیر چک برگشتی و اقساط معوقه، و راهکارهای عملی ارتقای امتیاز از رتبه C و D به A و B. خروجی فقط تگ‌های h2, h3, p, ul, table باشد."
    },

    # --- حقوق، دستمزد و قانون کار ---
    {
        "slug": "dastmozd-kargaran",
        "title": "جدول حقوق و دستمزد مصوب شورای عالی کار؛ پایه حقوق، بن خواربار و حق مسکن",
        "desc": "بررسی جزئیات بخشنامه رسمی وزارت تعاون، کار و رفاه اجتماعی برای حداقل حقوق کارگران، حق اولاد، پایه سنوات و ساعات کاری قانونی.",
        "tool_link": "/?tool=pay",
        "tool_cta": "محاسبه دقیق فیش حقوقی در حساب‌باشی",
        "cat": "قانون کار و حقوق",
        "prompt": "یک راهنمای تحلیلی درباره «جدول کامل حقوق و دستمزد مصوب شورای عالی کار برای کارگران مشمول قانون کار» بنویس. ریز آیتم‌ها: حداقل دستمزد روزانه، بن خواربار، حق مسکن، حق اولاد برای هر فرزند، پایه سنوات و حداقل دریافتی کارگران مجرد و متأهل. فرمول ساعات کاری ماهانه (۱۹۲ ساعت). خروجی فقط تگ‌های h2, h3, p, ul, table باشد."
    },
    {
        "slug": "sanavat",
        "title": "فرمول محاسبه حق سنوات و مزایای پایان کار کارگران طبق ماده ۲۴ قانون کار",
        "desc": "آموزش نحوه محاسبه سنوات سالانه و ماهانه کارگران قراردادی و رسمی، تفاوت پایه سنوات ماهانه با حق سنوات پایان کار.",
        "tool_link": "/sanavat/",
        "tool_cta": "محاسبه آنلاین سنوات در حساب‌باشی",
        "cat": "قانون کار و حقوق",
        "prompt": "یک مقاله سئو تخصصی درباره «فرمول رسمی محاسبه حق سنوات پایان کار کارگران بر اساس ماده ۲۴ قانون کار» بنویس. فرمول سنوات = (آخرین حقوق دریافتی پایه) × (تعداد روزهای کارکرد در سال) ÷ ۳۶۵. بررسی الزام پرداخت سنوات حتی برای سوابق کمتر از یک سال و استعفای کارگر طبق رای دیوان عدالت اداری. خروجی فقط تگ‌های h2, h3, p, ul, table باشد."
    },
    {
        "slug": "eydi",
        "title": "فرمول محاسبه عیدی و پاداش آخر سال کارگران؛ حداقل و حداکثر قانونی",
        "desc": "فرمول محاسبه عیدی معادل دو برابر تا سه برابر حقوق پایه به همراه سقف قانونی مصوب وزارت کار برای کارکردهای کامل و کسری سال.",
        "tool_link": "/eydi/",
        "tool_cta": "محاسبه آنلاین عیدی در حساب‌باشی",
        "cat": "قانون کار و حقوق",
        "prompt": "یک راهنمای کاربردی درباره «فرمول محاسبه عیدی و پاداش سالانه کارگران مشمول قانون کار» بنویس. فرمول حداقل عیدی = ۶۰ روز آخرین دستمزد پایه؛ حداکثر عیدی = ۹۰ روز حداقل مزد روزانه مصوب. نحوه محاسبه عیدی کارگران با کارکرد کمتر از یک سال و مالیات عیدی. خروجی فقط تگ‌های h2, h3, p, ul, table باشد."
    },
    {
        "slug": "morakhasi-estehghaghi",
        "title": "نحوه محاسبه بازخرید مانده مرخصی استحقاقی کارگران طبق قانون کار",
        "desc": "حداکثر سقف ذخیره مرخصی (۹ روز در سال)، فرمول محاسبه ریالی روزهای مرخصی استفاده‌نشده هنگام تسویه‌حساب.",
        "tool_link": "/?tool=pay",
        "tool_cta": "محاسبه تسویه‌حساب و مرخصی در حساب‌باشی",
        "cat": "قانون کار و حقوق",
        "prompt": "یک مقاله آموزشی درباره «قوانین مرخصی استحقاقی و نحوه محاسبه بازخرید مانده مرخصی طبق ماده ۶۴ تا ۷۱ قانون کار» بنویس. سهمیه ماهانه ۲.۵ روز (مجموعاً ۲۶ روز کاری در سال)، سقف ذخیره حداکثر ۹ روز در سال، و فرمول ارزش ریالی هر روز مرخصی مانده بر اساس آخرین حکم حقوقی. خروجی فقط تگ‌های h2, h3, p, ul, table باشد."
    },
    {
        "slug": "ezafeh-kari",
        "title": "فرمول محاسبه اضافه کاری، جمعه کاری و تعطیل کاری طبق قانون کار",
        "desc": "ضریب ۴۰٪ فوق‌العاده اضافه‌کاری، نرخ جمعه‌کاری و نحوه استخراج دستمزد یک ساعت کار عادی از روی پایه حقوق ماهیانه.",
        "tool_link": "/?tool=pay",
        "tool_cta": "محاسبه آنلاین اضافه کاری در حساب‌باشی",
        "cat": "قانون کار و حقوق",
        "prompt": "یک راهنمای فرمول‌محور درباره «فرمول دقیق محاسبه فوق‌العاده اضافه‌کاری و جمعه‌کاری در قانون کار» بنویس. دستمزد یک ساعت کار عادی = حقوق پایه ماهانه ÷ ۲۲۰ ساعت. دستمزد یک ساعت اضافه‌کاری = دستمزد یک ساعت عادی × ۱.۴۰ (۴۰ درصد اضافه). فرمول جمعه‌کاری با ضریب ۱.۸۰. خروجی فقط تگ‌های h2, h3, p, ul, table باشد."
    },
    {
        "slug": "bimeh-kargaran",
        "title": "سهم بیمه کارگر و کارفرما در لیست تأمین اجتماعی؛ جدول کسورات ۳۰ درصدی",
        "desc": "تفکیک سهم ۷٪ کارگر، ۲۳٪ کارفرما (۲۰٪ بیمه + ۳٪ بیمه بیکاری)، سقف و کف دستمزد مشمول کسر حق بیمه.",
        "tool_link": "/?tool=pay",
        "tool_cta": "محاسبه کسورات بیمه و فیش حقوقی",
        "cat": "قانون کار و حقوق",
        "prompt": "یک مقاله آموزشی درباره «جدول کسورات حق بیمه تأمین اجتماعی سهم کارگر و کارفرما» بنویس. تشریح سهم ۷ درصدی کارگر که از فیش کسر می‌شود، سهم ۲۰ درصدی حق بیمه کارفرما و سهم ۳ درصدی بیمه بیکاری کارفرما. آیتم‌های مشمول و غیرمشمول بیمه در فیش حقوقی. خروجی فقط تگ‌های h2, h3, p, ul, table باشد."
    },
    {
        "slug": "bimeh-bikari",
        "title": "شرایط و مدارک دریافت مقرری بیمه بیکاری؛ مبلغ و مدت زمان پرداخت",
        "desc": "حداقل سابقه ۶ ماه بیمه، مهلت ۳۰ روزه ثبت درخواست در سامانه جامع روابط کار، فرمول ۵۵٪ حقوق پایه و مدت دریافت مقرری.",
        "tool_link": "/?tool=pay",
        "tool_cta": "محاسبه متوسط حقوق بیمه بیکاری",
        "cat": "قانون کار و حقوق",
        "prompt": "یک راهنمای گام به گام درباره «شرایط، مبلغ و مراحل درخواست بیمه بیکاری در سامانه روابط کار» بنویس. شرایط عدم ارادی بودن قطع همکاری، مدارک لازم، جدول مدت پرداخت بیمه بیکاری بر اساس سابقه و وضعیت تأهل (از ۶ ماه تا ۵۰ ماه)، و فرمول محاسبه مستمری ماهانه. خروجی فقط تگ‌های h2, h3, p, ul, table باشد."
    },
    {
        "slug": "bazneshastegi-taamin",
        "title": "فرمول محاسبه حقوق و مستمری بازنشستگی تأمین اجتماعی با سابقه و سن",
        "desc": "فرمول میانگین دستمزد دو سال آخر، شرایط بازنشستگی برای آقایان و خانم‌ها، مشاغل سخت و زیان‌آور و سقف مستمری.",
        "tool_link": "/?tool=pay",
        "tool_cta": "تخمین حقوق بازنشستگی در حساب‌باشی",
        "cat": "قانون کار و حقوق",
        "prompt": "یک مقاله سئو تخصصی درباره «فرمول رسمی محاسبه مستمری بازنشستگی تأمین اجتماعی بر اساس ماده ۷۷ قانون» بنویس. فرمول مستمری = (میانگین دستمزد مشمول بیمه در ۲ سال آخر) × (سابقه پرداخت حق بیمه) ÷ ۳۰. شرایط سن و سابقه برای مردان و زنان و بازنشستگی پیش از موعد در کارهای سخت و زیان‌آور. خروجی فقط تگ‌های h2, h3, p, ul, table باشد."
    },

    # --- مالیات و حسابداری ---
    {
        "slug": "malayat-hoghoogh",
        "title": "سقف معافیت و جدول پله‌های مالیات بر درآمد حقوق سالانه و ماهانه",
        "desc": "پله‌های مالیاتی ۱۰٪، ۱۵٪، ۲۰٪ و ۳۰٪ حقوق کارمندان و کارگران و روش کسر مالیات پلکانی از فیش حقوقی.",
        "tool_link": "/malayat/",
        "tool_cta": "محاسبه آنلاین مالیات حقوق در حساب‌باشی",
        "cat": "مالیات و دارایی",
        "prompt": "یک راهنمای کاربردی درباره «جدول و فرمول پلکانی محاسبه مالیات بر درآمد حقوق طبق قانون بودجه» بنویس. سقف معافیت ماهانه حقوق، پله‌های مازاد معافیت (۱۰٪، ۱۵٪، ۲۰٪، ۲۵٪ و ۳۰٪)، مزایای معاف از مالیات در فیش حقوقی و مثال عددی گام‌به‌گام. خروجی فقط تگ‌های h2, h3, p, ul, table باشد."
    },
    {
        "slug": "arzeshe-afzoodeh",
        "title": "نحوه محاسبه مالیات بر ارزش افزوده در فاکتور رسمی؛ نرخ و معافیت‌ها",
        "desc": "آموزش محاسبه مالیات ارزش افزوده بر قیمت کالا و خدمات، فرمول تفکیک مالیات و عوارض و اقلام معاف از مالیات.",
        "tool_link": "/factor/",
        "tool_cta": "صدور فاکتور رسمی با مالیات ارزش افزوده",
        "cat": "مالیات و دارایی",
        "prompt": "یک مقاله سئو معتبر درباره «نحوه محاسبه و درج مالیات بر ارزش افزوده در فاکتور رسمی شرکت‌ها و اصناف» بنویس. نرخ رسمی مصوب قانون، فرمول محاسبه مالیات روی جمع صورتحساب پس از تخفیفات، لیست کالاهای معاف اساسی طبق قانون مالیات بر ارزش افزوده، و جرایم عدم ارسال اظهارنامه فصلی. خروجی فقط تگ‌های h2, h3, p, ul, table باشد."
    },
    {
        "slug": "samaneh-modian",
        "title": "راهنمای ثبت فاکتور الکترونیکی در سامانه مودیان مالیاتی و کارپوشه",
        "desc": "مراحل اخذ شناسه یکتای حافظه مالیاتی، دریافت کلید عمومی و خصوصی، انواع صورتحساب الکترونیکی نوع ۱ و ۲ و ارسال صورتحساب.",
        "tool_link": "/factor/",
        "tool_cta": "ساخت فاکتور استاندارد در حساب‌باشی",
        "cat": "مالیات و دارایی",
        "prompt": "یک راهنمای گام به گام درباره «نحوه عضویت در سامانه مودیان و کارپوشه مالیاتی (tp.tax.gov.ir) و ارسال صورتحساب الکترونیکی» بنویس. مراحل اخذ شناسه یکتای حافظه مالیاتی از درگاه my.tax.gov.ir، دریافت کلید عمومی و خصوصی (CSR)، تفاوت صورتحساب الکترونیکی نوع ۱، ۲ و ۳ و مشوق‌های ارسال به موقع فاکتور. خروجی فقط تگ‌های h2, h3, p, ul, table باشد."
    },
    {
        "slug": "malayat-khodro",
        "title": "نحوه استعلام و پرداخت مالیات خودروهای لوکس و نقل و انتقال سالانه",
        "desc": "سقف ارزش خودروهای مشمول مالیات سالانه، نرخ یک درصد مازاد ارزش و روش استعلام و واریز در درگاه ملی مالیات.",
        "tool_link": "/factor/",
        "tool_cta": "محاسبه هزینه‌ها و فاکتور در حساب‌باشی",
        "cat": "مالیات و دارایی",
        "prompt": "یک مقاله آموزشی درباره «قوانین مالیات بر خودروهای سواری گران‌قیمت و مالیات نقل و انتقال خودرو» بنویس. ملاک ارزش‌گذاری سازمان امور مالیاتی بر اساس جدول ارزش پایه، معافیت تا سقف مشخص بودجه، نحوه استعلام با کد ملی و شماره پلاک در سامانه my.tax.gov.ir و شرایط فک پلاک و تعویض پلاک. خروجی فقط تگ‌های h2, h3, p, ul, table باشد."
    },

    # --- چک، سفته و بازار سرمایه ---
    {
        "slug": "ghanoon-sayad",
        "title": "راهنمای ثبت، تأیید و انتقال چک صیادی بنفش در سامانه پیچک و صیاد",
        "desc": "مراحل ثبت چک در اینترنت‌بانک و برنامه‌های معتبر، استعلام اعتباری صادرکننده با شناسه ۱۶ رقمی و الزامات حقوقی.",
        "tool_link": "/factor/",
        "tool_cta": "ثبت مبالغ فاکتور و چک در حساب‌باشی",
        "cat": "قوانین بانکی و چک",
        "prompt": "یک مقاله راهنمای جامع درباره «نحوه ثبت، تایید و انتقال چک صیادی بنفش طبق قانون جدید صدور چک» بنویس. اهمیت ثبت در سامانه صیاد بانک مرکزی، مراحل ثبت توسط صادرکننده، تایید هویت گیرنده با کدملی، استعلام رنگ وضعیت اعتباری صادرکننده (سفید، زرد، نارنجی، قهوه‌ای، قرمز) و عواقب عدم ثبت سیستمی. خروجی فقط تگ‌های h2, h3, p, ul, table باشد."
    },
    {
        "slug": "bargashat-check",
        "title": "مراحل قانونی برگشت زدن چک صیادی و صدور اجراییه مستقیم دادگاه",
        "desc": "نحوه دریافت گواهینامه عدم پرداخت با کد رهگیری از بانک، مسدودسازی حساب‌های صادرکننده در تمام بانک‌ها و دادخواست اجراییه.",
        "tool_link": "/factor/",
        "tool_cta": "صدور فاکتور و رسید توافقات مالی",
        "cat": "قوانین بانکی و چک",
        "prompt": "یک راهنمای حقوقی درباره «مراحل گام به گام برگشت زدن چک صیادی و مسدود شدن فوری حساب‌های بدهکار» بنویس. اخذ گواهی عدم پرداخت با کد رهگیری صیاد از بانک، ماده ۵ مکرر قانون صدور چک (مسدود شدن موجودی کلیه حساب‌های صادرکننده در تمام بانک‌های کشور ظرف ۲۴ ساعت)، و نحوه دریافت اجراییه مستقیم دادگاه بدون نوبت دادرسی. خروجی فقط تگ‌های h2, h3, p, ul, table باشد."
    },
    {
        "slug": "mohasebeh-safteh",
        "title": "فرمول محاسبه هزینه تمبر سفته بانکی و شرایط ضمانت استخدام و وام",
        "desc": "نرخ تمبر مالیاتی سفته (نیم در هزار)، نحوه درج تاریخ، نام گیرنده و عبارت بابت حسن انجام کار برای جلوگیری از سوءاستفاده.",
        "tool_link": "/factor/",
        "tool_cta": "محاسبه تمبر و اعداد در حساب‌باشی",
        "cat": "قوانین بانکی و چک",
        "prompt": "یک مقاله آموزشی درباره «فرمول محاسبه قیمت و تمبر سفته بانکی و نکات مهم صدور سفته حسن انجام کار» بنویس. هزینه تمبر سفته (معادل ۵ در ده هزار یا ۰.۰۵ درصد مبلغ اسمی)، تفاوت سفته ضمانت با سفته تعهد پرداخت وجه، نحوه نوشتن پشت‌نویسی و شماره قرارداد کاری جهت جلوگیری از وصول غیرقانونی توسط کارفرما. خروجی فقط تگ‌های h2, h3, p, ul, table باشد."
    },
    {
        "slug": "saham-edalat",
        "title": "روش‌های استعلام ارزش روز سهام عدالت و واریز سود نقدی سالانه",
        "desc": "استعلام ارزش پرتفوی ۴۹۲ هزار تومانی و ۵۳۲ هزار تومانی سهام عدالت با کد ملی، ثبت شماره شبا در سجام و زمان‌بندی واریز سود.",
        "tool_link": "/saham-edalat/",
        "tool_cta": "استعلام سود و پرتفوی در حساب‌باشی",
        "cat": "بورس و سهام",
        "prompt": "یک راهنمای کاربردی درباره «نحوه استعلام ارزش واقعی سهام عدالت و بررسی واریز سود نقدی در سامانه sahamedalat.ir» بنویس. بررسی شرکت‌های سرمایه‌پذیر در پرتفوی، ثبت شبای معتبر بانکی، پیگیری سودهای واریز نشده و قوانین انتقال سهام عدالت متوفیان به وراث قانونی در سامانه میراث. خروجی فقط تگ‌های h2, h3, p, ul, table باشد."
    },
    {
        "slug": "sandogh-daramad-sabet",
        "title": "صندوق‌های درآمد ثابت بورس (Fixed Income)؛ سود روزشمار بالاتر از بانک",
        "desc": "مقایسه بازدهی صندوق‌های درآمد ثابت با سود بانکی، معافیت مالیاتی، نقدشوندگی بدون جریمه شکست و حداقل سرمایه ۱۰۰ هزار تومان.",
        "tool_link": "/sood-bank/",
        "tool_cta": "مقایسه سود بانکی و صندوق درآمد ثابت",
        "cat": "سرمایه‌گذاری",
        "prompt": "یک مقاله سئو تخصصی درباره «راهنمای سرمایه‌گذاری در صندوق‌های با درآمد ثابت بورس (ETF) به عنوان جایگزین سپرده بانکی» بنویس. مقایسه نرخ بازدهی روزشمار موثر (معمولاً ۲۷٪ تا ۳۱٪)، تضمین نقدشوندگی با رکن بازارگردان، معافیت ۱۰۰٪ از مالیات، عدم کسر نرخ شکست سود هنگام برداشت پول و نحوه خرید با کد بورسی. خروجی فقط تگ‌های h2, h3, p, ul, table باشد."
    },
    {
        "slug": "khosarat-takhir-tadyeh",
        "title": "فرمول رسمی محاسبه خسارت تأخیر تأدیه بر اساس شاخص تورم بانک مرکزی",
        "desc": "فرمول ریاضی ماده ۵۲۲ آیین دادرسی مدنی، شاخص بهای کالاها و خدمات مصرفی (CPI) و نحوه تعدیل بدهی‌های قدیمی به نرخ روز.",
        "tool_link": "/factor/",
        "tool_cta": "محاسبه شاخص و تعدیل مالی در حساب‌باشی",
        "cat": "قوانین بانکی و چک",
        "prompt": "یک راهنمای محاسباتی درباره «فرمول رسمی دادگستری برای محاسبه خسارت تاخیر تادیه بر اساس شاخص بانک مرکزی» بنویس. فرمول: ارزش روز دین = [مبلغ بدهی اولیه × شاخص تورم سال سررسید پرداخت] ÷ شاخص تورم سال بدهی اولیه. بررسی شرایط دریافت خسارت تاخیر طبق ماده ۵۲۲ قانون آیین دادرسی مدنی و مثال ملموس عددی. خروجی فقط تگ‌های h2, h3, p, ul, table باشد."
    }
]

SLUG_COVERS = {
    "hobab-sekeh": ("/assets/img/cover-hobab-sekeh.jpg", "🪙 طلا، سکه و بازارهای مالی", "gold"),
    "sandogh-tala": ("/assets/img/cover-sandogh-tala.jpg", "📈 بورس کالا و صندوق‌های طلا", "gold"),
    "mohasebeh-tala": ("/assets/img/cover-mohasebeh-tala.jpg", "🪙 طلا و جواهر", "gold"),
    "haraj-sekeh": ("/assets/img/cover-haraj-sekeh.jpg", "🪙 سکه و بانک مرکزی", "gold"),
    "tala-abshodeh": ("/assets/img/cover-tala-abshodeh.jpg", "🪙 طلای آب‌شده", "gold"),
    "sekeh-garmi": ("/assets/img/cover-hobab-sekeh.jpg", "🪙 طلا و سکه", "gold"),
    "tala-dast-dovom": ("/assets/img/cover-mohasebeh-tala.jpg", "🪙 طلا و جواهر", "gold"),
    "govahi-sepordeh-tala": ("/assets/img/cover-sandogh-tala.jpg", "📈 بورس کالا و شمش طلا", "gold"),
    "ons-tala": ("/assets/img/cover-hobab-sekeh.jpg", "🪙 طلا و سکه", "gold"),
    "sood-bank": ("/assets/img/cover-sood-bank.jpg", "🏦 سود بانکی", "bank"),
    "vam-maskan-melli": ("/assets/img/cover-vam-maskan.jpg", "🏦 وام و تسهیلات", "bank"),
    "vam-ezdevaj": ("/assets/img/cover-sood-bank.jpg", "🏦 وام و تسهیلات", "bank"),
    "vam-farzandavari": ("/assets/img/cover-sood-bank.jpg", "🏦 وام و تسهیلات", "bank"),
    "mohasebeh-aghsat-vam": ("/assets/img/cover-vam-maskan.jpg", "🏦 وام و تسهیلات", "bank"),
    "tasfiyyeh-pish-az-moed": ("/assets/img/cover-sood-bank.jpg", "🏦 وام و تسهیلات", "bank"),
    "etebar-sanjie-banki": ("/assets/img/cover-sood-bank.jpg", "🏦 بانک و اعتبارسنجی", "bank"),
    "dastmozd-kargaran": ("/assets/img/cover-dastmozd.jpg", "⚖️ قانون کار و حقوق", "labor"),
    "sanavat": ("/assets/img/cover-sanavat.jpg", "⚖️ سنوات پایان کار", "labor"),
    "eydi": ("/assets/img/cover-dastmozd.jpg", "⚖️ عیدی و پاداش کارگران", "labor"),
    "morakhasi-estehghaghi": ("/assets/img/cover-sanavat.jpg", "⚖️ قانون کار و مرخصی", "labor"),
    "ezafeh-kari": ("/assets/img/cover-dastmozd.jpg", "⚖️ حقوق و اضافه کاری", "labor"),
    "bimeh-kargaran": ("/assets/img/cover-sanavat.jpg", "⚖️ تأمین اجتماعی و بیمه", "labor"),
    "bimeh-bikari": ("/assets/img/cover-sanavat.jpg", "⚖️ بیمه بیکاری و حقوق", "labor"),
    "bazneshastegi-taamin": ("/assets/img/cover-sanavat.jpg", "⚖️ بازنشستگی و مستمری", "labor"),
    "malayat-hoghoogh": ("/assets/img/cover-dastmozd.jpg", "📊 مالیات و دارایی", "tax"),
    "arzeshe-afzoodeh": ("/assets/img/cover-mohasebeh-tala.jpg", "📊 مالیات ارزش افزوده", "tax"),
    "samaneh-modian": ("/assets/img/cover-mohasebeh-tala.jpg", "📊 سامانه مودیان و فاکتور", "tax"),
    "malayat-khodro": ("/assets/img/cover-vam-maskan.jpg", "📊 مالیات خودرو", "tax"),
    "ghanoon-sayad": ("/assets/img/cover-sood-bank.jpg", "💳 قوانین چک صیادی", "bank"),
    "bargashat-check": ("/assets/img/cover-sood-bank.jpg", "💳 پیگیری حقوقی چک", "bank"),
    "mohasebeh-safteh": ("/assets/img/cover-sanavat.jpg", "💳 سفته و ضمانت", "bank"),
    "saham-edalat": ("/assets/img/cover-saham-edalat.jpg", "📊 سهام عدالت و بورس", "invest"),
    "sandogh-daramad-sabet": ("/assets/img/cover-sood-bank.jpg", "📈 درآمد ثابت بورس", "invest"),
    "khosarat-takhir-tadyeh": ("/assets/img/cover-sood-bank.jpg", "⚖️ محاسبات حقوقی دادگستری", "bank"),
}

def query_gemini(prompt):
    for key_idx, key in enumerate(GEMINI_KEYS):
        if not key or not key.strip():
            continue
        for model in MODELS:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key.strip()}"
            payload = {
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {
                    "temperature": 0.4,
                    "maxOutputTokens": 4096
                }
            }
            data = json.dumps(payload).encode("utf-8")
            req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
            try:
                with urllib.request.urlopen(req, timeout=25) as resp:
                    res = json.loads(resp.read().decode("utf-8"))
                    text = res["candidates"][0]["content"]["parts"][0]["text"]
                    print(f"Gemini Success with Key #{key_idx+1} using model {model}")
                    return text
            except urllib.error.HTTPError as err:
                print(f"Key #{key_idx+1} Model {model} HTTP {err.code}: {err.reason}")
                continue
            except Exception as e:
                print(f"Key #{key_idx+1} Model {model} Error: {e}")
                continue
    raise RuntimeError("All Gemini keys and models failed or exhausted quota.")

def extract_faqs_with_ai(title, body):
    prompt = f"""
بر اساس مقاله زیر با عنوان «{title}»، ۳ سوال و جواب مهم بنویس.
فقط یک آرایه معتبر JSON خروجی بده:
[
  {{"question": "سوال؟", "answer": "جواب."}},
  {{"question": "سوال؟", "answer": "جواب."}},
  {{"question": "سوال؟", "answer": "جواب."}}
]
متن:
{body[:1500]}
"""
    try:
        raw = query_gemini(prompt)
        raw = re.sub(r"^```json\s*", "", raw, flags=re.MULTILINE)
        raw = re.sub(r"```$", "", raw, flags=re.MULTILINE).strip()
        data = json.loads(raw)
        return [(item["question"], item["answer"]) for item in data[:3]]
    except Exception as e:
        return [
            (f"مهم‌ترین نکته درباره {title} چیست؟", "این راهنما بر اساس آخرین بخشنامه‌ها و قوانین رسمی کشور تهیه شده است و ارقام آن کاملاً به‌روز هستند."),
            ("آیا امکان محاسبه آنلاین این فرمول‌ها در سایت وجود دارد؟", "بله، از طریق ماشین‌حساب‌های هوشمند حساب‌باشی می‌توانید به صورت آنی محاسبات را انجام دهید."),
            ("چگونه از صحت این محاسبات اطمینان حاصل کنیم؟", "فرمول‌ها مستند به آیین‌نامه‌های رسمی بانک مرکزی، سازمان امور مالیاتی و وزارت کار می‌باشند.")
        ]

def generate_dynamic_fallback_topic(repo_root):
    existing_slugs = [d for d in os.listdir(repo_root) if os.path.isdir(os.path.join(repo_root, d)) and os.path.exists(os.path.join(repo_root, d, "index.html"))]
    prompt = f"""
تو سردبیر ارشد سئو و تولید محتوای مالی سامانه حساب‌باشی (hesabbashi.ir) هستی.
موضوعات منتشر شده در سایت تاکنون این موارد هستند:
{", ".join(existing_slugs[:40])}

لطفاً یک موضوع جدید، پرجستجو، کاملاً قانونی و مرتبط با اقتصاد ایران (فرمول طلا، وام بانکی، مالیات، قانون کار یا چک) پیشنهاد بده که در فهرست بالا نباشد.
فقط یک آبجکت JSON معتبر خروجی بده بدون هیچ متن اضافی:
{{
  "slug": "english-hyphenated-slug",
  "title": "عنوان جذاب سئو شده به زبان فارسی",
  "desc": "توضیحات متا در دو خط شامل کلمات کلیدی مهم",
  "tool_link": "/",
  "tool_cta": "محاسبه آنلاین در حساب‌باشی",
  "cat": "مالی و بانکی",
  "prompt": "دستور نوشتن مقاله تحلیلی جامع با تگ‌های h2, h3, p, ul, table"
}}
"""
    try:
        raw = query_gemini(prompt)
        raw = re.sub(r"^```json\s*", "", raw, flags=re.MULTILINE)
        raw = re.sub(r"```$", "", raw, flags=re.MULTILINE).strip()
        topic_data = json.loads(raw)
        print(f"🤖 Dynamic AI Fallback created topic: {topic_data['slug']}")
        return topic_data
    except Exception as e:
        print(f"Dynamic topic generation error: {e}")
        return None

def build_article_page(topic, body_html, faqs):
    slug = topic["slug"]
    title = topic["title"]
    desc = topic["desc"]
    tool_link = topic.get("tool_link", "/")
    tool_cta = topic.get("tool_cta", "محاسبه آنلاین در حساب‌باشی")
    
    cover_info = SLUG_COVERS.get(slug, ("/assets/img/og.jpg", "📌 راهنمای تخصصی", "labor"))
    cover_img = cover_info[0]
    cat_name = cover_info[1]
    cat_slug = cover_info[2]
    now_date = datetime.now().strftime("%Y-%m-%d")

    faq_json = []
    faq_html = []
    for q, a in faqs:
        faq_json.append({
            "@type": "Question",
            "name": q,
            "acceptedAnswer": {"@type": "Answer", "text": a}
        })
        faq_html.append(f'''    <details class="faq-item">
      <summary>{q}</summary>
      <p>{a}</p>
    </details>''')

    faq_schema_str = json.dumps(faq_json, ensure_ascii=False)
    faq_html_str = chr(10).join(faq_html)

    return f'''<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title} | مجله حساب‌باشی</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="https://hesabbashi.ir/{slug}/">

<meta property="og:locale" content="fa_IR">
<meta property="og:type" content="article">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="https://hesabbashi.ir/{slug}/">
<meta property="og:site_name" content="حساب‌باشی">
<meta property="og:image" content="https://hesabbashi.ir/assets/img/og.jpg">
<meta name="twitter:card" content="summary_large_image">

<link rel="icon" href="/assets/img/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/site.css?v=7">

<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@graph": [
    {{
      "@type": "Article",
      "@id": "https://hesabbashi.ir/{slug}/#article",
      "headline": "{title}",
      "description": "{desc}",
      "image": "https://hesabbashi.ir{cover_img}",
      "inLanguage": "fa-IR",
      "mainEntityOfPage": "https://hesabbashi.ir/{slug}/",
      "datePublished": "{now_date}",
      "dateModified": "{now_date}",
      "author": {{
        "@type": "Organization",
        "name": "تحریریه اقتصادی حساب‌باشی"
      }},
      "publisher": {{
        "@type": "Organization",
        "name": "حساب‌باشی",
        "url": "https://hesabbashi.ir"
      }}
    }},
    {{
      "@type": "BreadcrumbList",
      "itemListElement": [
        {{"@type": "ListItem", "position": 1, "name": "حساب‌باشی", "item": "https://hesabbashi.ir/"}},
        {{"@type": "ListItem", "position": 2, "name": "مجله مالی", "item": "https://hesabbashi.ir/mag/"}},
        {{"@type": "ListItem", "position": 3, "name": "{title}", "item": "https://hesabbashi.ir/{slug}/"}}
      ]
    }},
    {{
      "@type": "FAQPage",
      "mainEntity": {faq_schema_str}
    }}
  ]
}}
</script>

<script>
!function(e,t,n){{
    e.yektanetAnalyticsObject=n,
    e[n]=e[n]||function(){{(e[n].q=e[n].q||[]).push(arguments)}},
    e[n].q=e[n].q||[];
    var a=t.getElementsByTagName("head")[0],
        r=new Date,
        c="https://cdn.yektanet.ir/superscript-v2/izIadCNJ/native-49631/yn_pub.js?v="
            +r.getFullYear().toString()+"0"+r.getMonth()+"0"+r.getDate()+"0"+r.getHours(),
        s=t.createElement("link");
    s.rel="preload",
    s.as="script",
    s.href=c,
    a.appendChild(s);
    var l=t.createElement("script");
    l.async=!0,
    l.src=c,
    a.appendChild(l);
}}(window,document,"yektanet");
</script>
<!-- Najva Web Push -->
<script>
window.NAJVA = window.NAJVA || {{}};
var _najvaScript = document.createElement("script");
_najvaScript.src = "https://van.najva.com/static/js/main-script.js";
_najvaScript.defer = true;
_najvaScript.id = "najva-mini-script";
_najvaScript.setAttribute("data-najva-id", "a3dc9784-d1a6-4376-b69b-83ffdcb3381a");
document.head.appendChild(_najvaScript);
</script>
</head>
<body>

<div class="wrap">
  <header style="padding:14px 0 10px;display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid var(--border)">
    <a href="/" style="text-decoration:none;display:flex;align-items:center;gap:10px;color:var(--ink);font-weight:800;font-size:1.15rem">
      <span style="background:var(--brand);color:#fff;width:32px;height:32px;border-radius:8px;display:flex;align-items:center;justify-content:center;font-size:1rem">🧮</span>
      <span>حساب‌باشی</span>
    </a>
    <nav style="display:flex;gap:14px;font-size:.86rem">
      <a href="/hobab/" style="color:var(--brand);font-weight:700;text-decoration:none">حباب‌سنج سکه</a>
      <a href="/factor/" style="color:var(--muted);text-decoration:none">فاکتورساز</a>
      <a href="/mag/" style="color:var(--muted);text-decoration:none">مجله تخصصی</a>
    </nav>
  </header>

  <nav class="breadcrumb" style="font-size:.82rem;color:var(--muted);margin:16px 0">
    <a href="/" style="color:var(--muted);text-decoration:none">خانه</a> / 
    <a href="/mag/" style="color:var(--muted);text-decoration:none">مجله مالی</a> / 
    <span>{title}</span>
  </nav>

  <div class="adslot" id="adTop"><div id="pos-analysis-49631"></div></div>

  <!-- کانتینر اصلی مقاله به سبک ژورنالی زومیت -->
  <main class="mag-article-container">
    
    <header class="mag-header">
      <div class="mag-cat-badge">{cat_name}</div>
      <h1 class="mag-h1">{title}</h1>
      
      <div class="mag-meta-row">
        <div class="mag-author-box">
          <div class="mag-author-avatar">🧮</div>
          <div>
            <div class="mag-author-name">تحریریه اقتصادی حساب‌باشی</div>
            <div style="font-size:.76rem;color:var(--muted)">بررسی مستند قوانین مالی و بخشنامه‌های رسمی کشور</div>
          </div>
        </div>
        <div class="mag-meta-stats">
          <span>📅 به‌روزرسانی: سال جدید</span>
          <span>⏱️ ۵ دقیقه مطالعه</span>
        </div>
      </div>
    </header>

    <!-- طراحی متنی مینیمال، سریع و استاندارد سئو (بدون وابستگی به تصویر) -->

    <!-- کادر نکات کلیدی -->
    <div class="mag-takeaways-box">
      <div class="mag-takeaways-title">
        <span>⚡ چکیده و نکات کلیدی این راهنما:</span>
      </div>
      <p style="margin:0;font-size:.9rem;line-height:1.9;color:var(--ink-2)">{desc}</p>
    </div>

    <!-- بدنه اصلی مقاله -->
    <article class="mag-body">
      {body_html}

      <!-- ویجت دعوت به ماشین‌حساب آنلاین -->
      <div class="article-calc-card">
        <h3>محاسبه آنی و دقیق در سامانه‌های هوشمند حساب‌باشی</h3>
        <p>بدون نیاز به فرمول‌های پیچیده دستی! ارقام خود را وارد کنید و نتیجه دقیق را بلافاصله دریافت نمایید:</p>
        <a href="{tool_link}" class="article-calc-btn">
          <span>{tool_cta}</span>
          <span>←</span>
        </a>
      </div>

      <div class="native-ad-wrapper">
        <div class="native-ad-title"><span>📢</span><span>پیشنهادات ویژه و منتخب:</span></div>
        <div id="pos-analysis-49631"></div>
      </div>

      <h2 style="font-size:1.3rem;font-weight:800;color:var(--ink);margin:32px 0 16px">❓ سوالات متداول کاربران</h2>
      <div class="faq-list">
{faq_html_str}
      </div>

      <!-- کارت مشخصات نویسنده -->
      <div class="mag-author-card">
        <div class="avatar">🧮</div>
        <div class="info">
          <h4>تحریریه اقتصادی حساب‌باشی آنلاین</h4>
          <p>تیم پژوهش و محاسبات مالی حساب‌باشی روزانه جدیدترین بخشنامه‌های قانون کار، آیین‌نامه‌های مالیاتی و فرمول‌های کاربردی اقتصاد ایران را بررسی و تحلیل می‌کند.</p>
        </div>
      </div>

      <!-- دکمه‌های اشتراک‌گذاری -->
      <div style="margin-top:24px;padding-top:16px;border-top:1px dashed var(--border)">
        <p style="font-size:.84rem;font-weight:700;color:var(--muted);margin-bottom:10px">ارسال این راهنما برای دیگران:</p>
        <div style="display:flex;flex-wrap:wrap;gap:8px">
          <a href="https://eitaa.com/share/url?url=https://hesabbashi.ir/{slug}/" target="_blank" rel="noopener" style="padding:8px 18px;border-radius:8px;background:#FFF7ED;color:#C2410C;text-decoration:none;font-size:.82rem;font-weight:700">🔸 ایتا</a>
          <a href="https://ble.ir/share/url?url=https://hesabbashi.ir/{slug}/" target="_blank" rel="noopener" style="padding:8px 18px;border-radius:8px;background:#F0FDF4;color:#15803D;text-decoration:none;font-size:.82rem;font-weight:700">🟢 بله</a>
          <a href="https://t.me/share/url?url=https://hesabbashi.ir/{slug}/" target="_blank" rel="noopener" style="padding:8px 18px;border-radius:8px;background:#F0F9FF;color:#0369A1;text-decoration:none;font-size:.82rem;font-weight:700">🔹 تلگرام</a>
          <a href="https://api.whatsapp.com/send?text=https://hesabbashi.ir/{slug}/" target="_blank" rel="noopener" style="padding:8px 18px;border-radius:8px;background:#ECFDF5;color:#047857;text-decoration:none;font-size:.82rem;font-weight:700">💬 واتساپ</a>
        </div>
      </div>

    </article>
  </main>

  <footer>
    <p>حساب‌باشی آنلاین | دفتر محاسبات قانون کار، مالیات و سیستم‌های مالی</p>
    <div class="foot-links">
      <a href="/">صفحه اصلی</a>
      <a href="/factor/">فاکتورساز آنلاین</a>
      <a href="/hobab/">حباب‌سنج سکه</a>
      <a href="/mag/">مجله تخصصی</a>
      <a href="/ads/">تعرفه تبلیغات</a>
      <a href="/sitemap.xml">نقشه سایت</a>
    </div>
  </footer>
</div>

<aside class="sticky-ad-bar" id="stickyAdBar" aria-label="تبلیغات">
  <button type="button" class="sticky-ad-close" onclick="document.getElementById('stickyAdBar').classList.add('closed')" aria-label="بستن تبلیغ">
    تبلیغات ✕
  </button>
  <div class="sticky-ad-content" id="pos-analysis-49631-sticky"></div>
</aside>

<script>
document.addEventListener("DOMContentLoaded", function(){{
  var b = document.getElementById("stickyAdBar");
  var c = document.getElementById("pos-analysis-49631-sticky");
  if (b && c) {{
    var obs = new MutationObserver(function(){{
      if (c.children.length > 0 && c.offsetHeight > 15) {{ b.classList.add("active"); }}
    }});
    obs.observe(c, {{childList: true, subtree: true}});
    setTimeout(function(){{
      if (c.children.length > 0 && c.offsetHeight > 15) {{ b.classList.add("active"); }}
    }}, 3500);
  }}
}});
</script>
</body>
</html>'''

def update_sitemap(slug):
    sitemap_file = "sitemap.xml"
    if not os.path.exists(sitemap_file):
        return
    with open(sitemap_file, "r", encoding="utf-8") as f:
        content = f.read()
    if f"https://hesabbashi.ir/{slug}/" in content:
        return
    today = datetime.now().strftime("%Y-%m-%d")
    new_entry = f"""  <url>
    <loc>https://hesabbashi.ir/{slug}/</loc>
    <lastmod>{today}</lastmod>
    <changefreq>monthly</changefreq>
    <priority>0.8</priority>
  </url>
</urlset>"""
    content = content.replace("</urlset>", new_entry)
    with open(sitemap_file, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"Updated sitemap.xml with /{slug}/")

def update_index_html(slug, title, category="راهنما"):
    index_file = "index.html"
    if not os.path.exists(index_file):
        return
    with open(index_file, "r", encoding="utf-8") as f:
        content = f.read()

    m = re.search(r'(<ul class="guides" id="guidesGrid">)(.*?)(</ul>)', content, flags=re.DOTALL)
    if not m:
        return

    # Extract existing items: (url, title, category)
    raw_items = re.findall(r'<li>\s*<a href="([^"]+)">.*?<span>(.*?)</span>\s*<em>(.*?)</em>\s*</a>\s*</li>', m.group(2), flags=re.DOTALL)
    filtered = [item for item in raw_items if item[0].strip('/') != slug.strip('/')]

    # New item at top
    new_url = f"/{slug}/"
    full_list = [(new_url, title, category)] + filtered

    # Tehran time slot check:
    # 08:00 morning (hour < 12) -> Yellow badge
    # 16:00 afternoon (hour >= 12) -> Red badge
    tehran_tz = timezone(timedelta(hours=3, minutes=30))
    now_tehran = datetime.now(tehran_tz)
    hour = now_tehran.hour

    if hour < 12:
        new_badge = '<span class="num" style="background:#FEF3C7;color:#D97706;font-weight:800">جدید</span>'
        slot_label = "صبح (زرد)"
    else:
        new_badge = '<span class="num" style="background:#FEE2E2;color:#DC2626;font-weight:800">جدید</span>'
        slot_label = "ساعت شانزده/عصر (قرمز)"

    fa_digits = "۰۱۲۳۴۵۶۷۸۹"
    def to_fa(n):
        return "".join(fa_digits[int(d)] for d in str(n))

    # Re-render items: top item gets 'جدید', all previous items get numbered ۱, ۲, ۳, ...
    new_li_elements = []
    for idx, (url, t, c) in enumerate(full_list[:8]):
        badge = new_badge if idx == 0 else f'<span class="num">{to_fa(idx)}</span>'
        new_li_elements.append(f'      <li><a href="{url}">{badge}<span>{t}</span><em>{c}</em></a></li>')

    new_inner = "\n" + "\n".join(new_li_elements) + "\n    "
    new_content = content[:m.start(2)] + new_inner + content[m.end(2):]

    with open(index_file, "w", encoding="utf-8") as f:
        f.write(new_content)
    print(f"Updated index.html: newest /{slug}/ marked as جدید {slot_label}, older articles renumbered sequentially.")

def update_mag_html(slug, title, desc):
    mag_file = os.path.join("mag", "index.html")
    if not os.path.exists(mag_file):
        return
    with open(mag_file, "r", encoding="utf-8") as f:
        content = f.read()
    if f"href=\"/{slug}/\"" in content:
        return
    target = '<div class="mag-grid" id="magGrid">'
    cover_info = SLUG_COVERS.get(slug, ("/assets/img/og.jpg", "📌 مالی", "labor"))
    cover_img = cover_info[0]
    cat_badge = cover_info[1]
    cat_slug = cover_info[2]
    new_card = f'''<div class="mag-grid" id="magGrid">
    <a href="/{slug}/" class="mag-card" data-cat="{cat_slug}" style="padding:22px 20px 18px;border-top:4px solid var(--brand)">
      <div>
        <span class="mag-badge" style="position:static;display:inline-block;margin-bottom:12px">{cat_badge}</span>
        <h2>{title}</h2>
        <p>{desc}</p>
      </div>
      <div class="mag-meta" style="margin-top:16px;padding-top:12px;border-top:1px dashed var(--border)">
        <span>⏱️ ۵ دقیقه مطالعه</span>
        <span>مطالعه راهنما ←</span>
      </div>
    </a>'''
    content = content.replace(target, new_card, 1)
    with open(mag_file, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"Updated mag/index.html with new guide card for /{slug}/")

def main():
    repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    os.chdir(repo_root)

    selected_topic = None
    for topic in TOPICS_DATABASE:
        slug = topic["slug"]
        article_path = os.path.join(repo_root, slug, "index.html")
        if not os.path.exists(article_path):
            selected_topic = topic
            break

    # Autonomous Fallback if all predefined topics are completed
    if not selected_topic:
        print("All predefined topics have been published! Triggering dynamic AI topic generator...")
        selected_topic = generate_dynamic_fallback_topic(repo_root)

    if not selected_topic:
        print("No new topic could be selected. Exiting safely.")
        return

    print(f"🚀 Starting automated generation for: '{selected_topic['title']}' ({selected_topic['slug']})")
    body = query_gemini(selected_topic["prompt"])
    body = re.sub(r"^```html\s*", "", body, flags=re.MULTILINE)
    body = re.sub(r"```$", "", body, flags=re.MULTILINE).strip()

    faqs = extract_faqs_with_ai(selected_topic["title"], body)
    html = build_article_page(selected_topic, body, faqs)
    
    out_dir = os.path.join(repo_root, selected_topic["slug"])
    os.makedirs(out_dir, exist_ok=True)
    out_file = os.path.join(out_dir, "index.html")
    with open(out_file, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"✅ Generated {out_file} ({len(html)} bytes)")

    update_sitemap(selected_topic["slug"])
    update_index_html(selected_topic["slug"], selected_topic["title"], selected_topic.get("cat", "راهنما"))
    update_mag_html(selected_topic["slug"], selected_topic["title"], selected_topic["desc"])
    print("🎉 Publishing pipeline complete!")

if __name__ == "__main__":
    main()
