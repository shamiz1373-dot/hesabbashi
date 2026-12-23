#!/usr/bin/env python3
"""
Hesabbashi Automated SEO & Content Publishing Engine
Powered by Google Gemini API (Rotating Keys) & GitHub Actions
"""
import os
import re
import sys
import json
import base64
from datetime import datetime
import urllib.request
import urllib.error

# Multi-key rotation with fallback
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

# Supported fast models
MODELS = [
    "gemini-flash-lite-latest",
    "gemini-3.1-flash-lite",
    "gemini-3.5-flash-lite",
    "gemini-3-flash-preview"
]

# Editorial Calendar: High-intent Iranian financial & labor topics
TOPICS_DATABASE = [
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
        "tool_cta": "صدور و محاسبه آنلاین فاکتور رسمی",
        "cat": "حقوق مصرف‌کننده",
        "prompt": "یک راهنمای آموزشی دقیق درباره «فرمول مصوب اتحادیه طلا و جواهر برای محاسبه قیمت طلا موقع خرید از طلافروشی» بنویس. توضیح بده که چرا مالیات ۹٪ ارزش افزوده فقط به سود و اجرت تعلق می‌گیرد نه به اصل طلا (طبق قانون جدید). با یک مثال عددی گام به گام برای خرید یک دستبند طلا، نحوه ضرب وزن، قیمت گرم، اجرت و سود ۷ درصد را نشان بده. خروجی فقط تگ‌های h2, h3, p, ul, table باشد."
    },
    {
        "slug": "haraj-sekeh",
        "title": "راهنمای ثبت نام و خرید سکه در مرکز مبادله طلا و ارز ایران (سامانه حراج سکه)",
        "desc": "شرایط شرکت در حراج سکه مرکز مبادله، مدارک احراز هویت، کیف پول ریالی، زمان‌بندی جلسات حراج و نحوه تحویل فیزیکی از شعب بانک ملی.",
        "tool_link": "/hobab/",
        "tool_cta": "بررسی حباب و ارزش ذاتی قبل از حراج",
        "cat": "بانک و ارز",
        "prompt": "یک مقاله راهنمای رسمی و اداری درباره «مراحل ثبت‌نام و خرید سکه طلا در سامانه مرکز مبادله ارز و طلا ایران (market.ice.ir)» بنویس. شامل مدارک سجلی، شارژ کیف پول، روش ثبت سفارش حراج، نحوه تحویل از شعب منتخب بانک ملی و کارمزد قانونی. خروجی فقط تگ‌های h2, h3, p, ul, table باشد."
    },
    {
        "slug": "tala-abshodeh",
        "title": "طلای آب‌شده بخریم یا سکه و صندوق طلا؟ مقایسه ریسک، انگ طلا و حباب",
        "desc": "بررسی تخصصی عیار و انگ طلای آب‌شده، آزمایشگاه ری‌گیری، خطرات طلای تقلبی و مقایسه بازدهی طلای آب‌شده با سکه و صندوق‌های بورسی.",
        "tool_link": "/hobab/",
        "tool_cta": "محاسبه آنلاین ارزش ذاتی طلا و سکه",
        "cat": "تحلیل بازار",
        "prompt": "یک مقاله تخصصی و تحلیلی درباره «مقایسه سرمایه‌گذاری در طلای آب‌شده، سکه طلا و صندوق‌های بورسی» بنویس. توضیح مفهوم انگ، ری‌گیری عیار ۷۵۰ (۱۸ عیار)، مزیت نداشتن اجرت، و در مقابل خطرات تقلب برای افراد ناآشنا. توصیه به خرید امن. خروجی فقط تگ‌های h2, h3, p, ul, table باشد."
    },
    {
        "slug": "vam-maskan-melli",
        "title": "شرایط و اقساط وام نهضت ملی مسکن و ودیعه مسکن مستاجران + جدول سود",
        "desc": "سقف مبالغ وام ساخت مسکن، دوره بازپرداخت ۲۰ ساله، مبلغ اقساط ماهانه و شرایط ثبت نام وام ودیعه مسکن مستاجران با کد رهگیری.",
        "tool_link": "/?tool=loan",
        "tool_cta": "محاسبه آنلاین سود و اقساط وام مسکن",
        "cat": "تسهیلات مسکن",
        "prompt": "یک مقاله راهنمای سئو درباره «سقف مبالغ، شرایط دریافت و جدول اقساط وام نهضت ملی مسکن و وام ودیعه مستاجران» بنویس. شامل دوره تنفس، سود بانکی، شرایط سرپرست خانوار، مدارک اجاره‌نامه دارای کد رهگیری رسمی و نحوه ثبت نام در سامانه saman.mrud.ir. خروجی فقط تگ‌های h2, h3, p, ul, table باشد."
    },
    {
        "slug": "dastmozd-kargaran",
        "title": "جدول حداقل دستمزد کارگران در سال جدید + حق مسکن، بن کارگری و حق اولاد",
        "desc": "ارقام رسمی مصوب شورای عالی کار؛ حداقل مزد روزانه، حقوق ماهانه، حق اولاد برای هر فرزند و خالص دریافتی پس از کسر بیمه.",
        "tool_link": "/?tool=pay",
        "tool_cta": "ورود به ماشین‌حساب حقوق و دستمزد",
        "cat": "قانون کار",
        "prompt": "یک راهنمای مستند قانون کار درباره «جدول حداقل دستمزد و مزایای رفاهی کارگران در سال جدید مصوب شورای عالی کار» بنویس. با جدول کامل شامل حداقل دستمزد، بن خواربار، حق مسکن، حق تاهل و حق اولاد برای ۱ فرزند و ۲ فرزند، و فرمول کسر ۷٪ بیمه سهم کارگر. خروجی فقط تگ‌های h2, h3, p, ul, table باشد."
    },
    {
        "slug": "sanavat",
        "title": "فرمول محاسبه سنوات پایان کار کارگران + جدول سنوات و نحوه تسویه سالانه",
        "desc": "راهنمای جامع فرمول محاسبه حق سنوات کارگری، تفاوت سنوات و پایه سنوات، قوانین تسویه حساب پایان کار و نحوه محاسبه سنوات کارگران کمتر از یک سال.",
        "tool_link": "/?tool=pay",
        "tool_cta": "ورود به ماشین‌حساب حقوق و سنوات کارگری",
        "prompt": "یک مقاله جامع و مستند سئو به زبان فارسی درباره: «فرمول محاسبه سنوات پایان کار کارگران و جدول تسویه حق سنوات طبق ماده ۲۴ قانون کار» بنویس. شامل فرمول ریاضی دقیق، تفاوت پایه سنوات و حق سنوات، مثال عددی برای سابقه چند سال، وضعیت مالیات سنوات و نحوه تسویه پایان سال. خروجی فقط کدهای HTML داخل تگ‌های h2, h3, p, ul, table باشد بدون تگ‌های html یا body."
    },
    {
        "slug": "saham-edalat",
        "title": "استعلام ارزش روز سهام عدالت با کد ملی و زمان واریز سود در سال جدید",
        "desc": "راهنمای کامل استعلام ارزش روز و سبد دارایی سهام عدالت ۵۰۰ هزار تومانی و ۱ میلیونی، سامانه سمات، شماره شبا و نحوه واریز سود سهام عدالت.",
        "tool_link": "/?tool=bank",
        "tool_cta": "محاسبه سود سرمایه‌گذاری و پس‌انداز",
        "prompt": "یک راهنمای جامع و معتبر سئو درباره «استعلام ارزش روز سهام عدالت با کد ملی و زمان‌بندی واریز سود» بنویس. شامل سامانه ذینفعان سمات، مراحل ثبت شماره شبا در سجام، ارزش تقریبی برگه‌های ۵۳۲ هزار تومانی و ۱ میلیونی، تکلیف متوفیان و مدارک وراث. خروجی فقط تگ‌های h2, h3, p, ul, table باشد."
    },
    {
        "slug": "vam-ezdevaj",
        "title": "شرایط و مدارک ثبت نام وام ازدواج + مبلغ، اقساط ماهانه و ضامنین بانکی",
        "desc": "جدول مبالغ وام ازدواج برای زوجین جوان، سامانه ثبت نام بانک مرکزی، شرایط ضامن و محاسبه مبلغ اقساط ماهانه وام ازدواج.",
        "tool_link": "/?tool=loan",
        "tool_cta": "محاسبه آنلاین اقساط و سود وام بانکی",
        "prompt": "یک مقاله راهنمای سئو درباره «شرایط، مبالغ و اقساط وام ازدواج در سال جدید» بنویس. شامل مبالغ برای زیر ۲۵ سال و سایر سنین، کارمزد ۴ درصد، دوره بازپرداخت ۱۰ ساله، فرمول قسط ماهانه، شرایط ضامن معتبر و سامانه رسمی ve.cbi.ir. خروجی فقط تگ‌های h2, h3, p, ul, table باشد."
    },
    {
        "slug": "bimeh-bikari",
        "title": "شرایط دریافت مقرری بیمه بیکاری تامین اجتماعی + جدول مبالغ و مدارک لازم",
        "desc": "راهنمای کامل شرایط دریافت بیمه بیکاری، مهلت ۳۰ روزه اداره کار، مدت زمان پرداخت مقرری بر اساس سابقه بیمه و حداقل و حداکثر مبلغ دریافتی.",
        "tool_link": "/?tool=pay",
        "tool_cta": "محاسبه آنلاین دستمزد و کسورات بیمه",
        "prompt": "یک راهنمای تخصصی قانون کار درباره «شرایط، مدت و مبلغ بیمه بیکاری تامین اجتماعی» بنویس. شامل ماده ۶ و ۷ قانون بیمه بیکاری، مهلت ثبت دادخواست در سامانه جامع روابط کار (۳۰ روز)، حداقل سابقه لازم (۶ ماه)، جدول مدت دریافت برای مجردین و متأهلین، و فرمول ۵۵ درصد میانگین دستمزد. خروجی فقط تگ‌های h2, h3, p, ul, table باشد."
    },
    {
        "slug": "moafiat-maliat",
        "title": "سقف معافیت مالیات حقوق در سال جدید + جدول پلکانی مالیات بر درآمد",
        "desc": "جدول معافیت مالیاتی حقوق‌بگیران، نرخ‌های پلکانی ۱۰ تا ۳۰ درصد، نحوه محاسبه مالیات حقوق و اقلام معاف از مالیات طبق قانون بودجه.",
        "tool_link": "/malayat/",
        "tool_cta": "ورود به ماشین‌حساب تخصصی مالیات حقوق",
        "prompt": "یک راهنمای سئو و مالیاتی بنویس درباره «سقف معافیت مالیات حقوق و جدول نرخ‌های پلکانی مالیات حقوق در بودجه جدید». شامل سقف ماهانه معافیت، پله‌های مالیاتی (۱۰٪، ۱۵٪، ۲۰٪، ۲۵٪، ۳۰٪)، مثال عددی برای حقوق‌های مختلف و اقلام معاف مثل حق ماموریت و مهدکودک. خروجی فقط تگ‌های h2, h3, p, ul, table باشد."
    },
    {
        "slug": "vam-farzand",
        "title": "جدول مبالغ و شرایط وام فرزندآوری + سامانه ثبت نام و اقساط بانکی",
        "desc": "مبالغ وام فرزند اول تا پنجم، دوره تنفس، اقساط ماهانه، شرایط دریافت بدون کارت پایان خدمت و سامانه ثبت نام وام فرزند.",
        "tool_link": "/?tool=loan",
        "tool_cta": "محاسبه اقساط وام فرزندآوری",
        "prompt": "یک مقاله راهنمای کامل درباره «جدول مبالغ، شرایط و اقساط وام فرزندآوری» بنویس. شامل مبالغ فرزند اول تا پنجم، دوره بازپرداخت ۳ تا ۷ ساله، کارمزد ۴ درصد، شرایط ضامن و عدم نیاز به پایان خدمت. خروجی فقط تگ‌های h2, h3, p, ul, table باشد."
    },
    {
        "slug": "vam-maskan",
        "title": "راهنمای جامع انواع وام مسکن؛ وام اوراق، نهضت ملی و ودیعه مسکن + اقساط",
        "desc": "مقایسه وام خرید مسکن انفرادی و زوجین با اوراق تسه، وام ساخت نهضت ملی مسکن، وام ودیعه مستاجران و جدول سود و اقساط ماهیانه.",
        "tool_link": "/?tool=loan",
        "tool_cta": "محاسبه آنلاین اقساط و سود وام مسکن",
        "prompt": "یک مقاله تخصصی بانکی درباره «انواع وام مسکن، سقف مبالغ، قیمت اوراق تسه و اقساط ماهانه» بنویس. مقایسه وام مسکن انفرادی، زوجین، جعاله تعمیرات، وام ساخت و وام ودیعه مسکن مستاجران همراه با جدول مبالغ و اقساط. خروجی فقط تگ‌های h2, h3, p, ul, table باشد."
    }
]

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
            (f"مهم‌ترین نکته درباره {title} چیست؟", "این راهنما بر اساس آخرین بخشنامه‌ها و قوانین رسمی کشور تهیه شده است و ارقام آن به‌روز هستند."),
            ("آیا امکان محاسبه آنلاین وجود دارد؟", "بله، از طریق ماشین‌حساب‌های هوشمند حساب‌باشی می‌توانید به صورت آنی محاسبات را انجام دهید."),
            ("چگونه این محاسبات را به صورت دقیق استعلام کنیم؟", "همواره توصیه می‌شود علاوه بر محاسبات سیستمی، به سامانه رسمی اداره کار یا بانک مرکزی نیز مراجعه فرمایید.")
        ]

SLUG_COVERS = {
    "hobab-sekeh": ("/assets/img/cover-hobab-sekeh.jpg", "🪙 طلا، سکه و بازارهای مالی", "gold"),
    "sandogh-tala": ("/assets/img/cover-sandogh-tala.jpg", "📈 بورس کالا و صندوق‌های طلا", "gold"),
    "mohasebeh-tala": ("/assets/img/cover-mohasebeh-tala.jpg", "🪙 طلا و جواهر", "gold"),
    "haraj-sekeh": ("/assets/img/cover-haraj-sekeh.jpg", "🪙 سکه و بانک مرکزی", "gold"),
    "tala-abshodeh": ("/assets/img/cover-tala-abshodeh.jpg", "🪙 طلای آب‌شده", "gold"),
    "vam-maskan-melli": ("/assets/img/cover-vam-maskan.jpg", "🏦 وام و تسهیلات", "bank"),
    "dastmozd-kargaran": ("/assets/img/cover-dastmozd.jpg", "⚖️ قانون کار و حقوق", "labor"),
    "sood-bank": ("/assets/img/cover-sood-bank.jpg", "🏦 سود بانکی", "bank"),
    "sanavat": ("/assets/img/cover-sanavat.jpg", "⚖️ سنوات پایان کار", "labor"),
    "saham-edalat": ("/assets/img/cover-saham-edalat.jpg", "📊 سهام عدالت", "invest"),
}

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
    cat_name = topic.get("cat_name", "📌 راهنمای تخصصی")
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
<meta property="og:image" content="https://hesabbashi.ir{cover_img}">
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

    <!-- تصویر شاخص بزرگ و مدرن -->
    <figure class="mag-featured-figure">
      <img src="{cover_img}" alt="{title}" class="mag-featured-img" width="1200" height="675" loading="eager">
      <figcaption class="mag-featured-caption">
        تصویر شاخص: راهنمای تحلیلی {title} - حساب‌باشی آنلاین
      </figcaption>
    </figure>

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

      <div class="adslot" id="adIn"><div id="pos-analysis-49631"></div></div>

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

</body>
</html>'''

def update_sitemap(slug):
    sitemap_path = "sitemap.xml"
    if not os.path.exists(sitemap_path):
        return
    with open(sitemap_path, "r", encoding="utf-8") as f:
        content = f.read()
    if f"/{slug}/" in content:
        return
    now_date = datetime.now().strftime("%Y-%m-%d")
    new_entry = f'''  <url>
    <loc>https://hesabbashi.ir/{slug}/</loc>
    <lastmod>{now_date}</lastmod>
    <changefreq>weekly</changefreq>
    <priority>0.85</priority>
  </url>
</urlset>'''
    content = content.replace("</urlset>", new_entry)
    with open(sitemap_path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"Added /{slug}/ to sitemap.xml")

def update_mag_html(slug, title, desc, cat="مالی"):
    mag_path = "mag/index.html"
    if not os.path.exists(mag_path):
        return
    with open(mag_path, "r", encoding="utf-8") as f:
        content = f.read()
    if f"/{slug}/" in content:
        return
    
    card_html = f'''
    <a href="/{slug}/" class="mag-card" data-cat="labor">
      <div>
        <span class="mag-badge">📌 {cat}</span>
        <h2>{title}</h2>
        <p>{desc}</p>
      </div>
      <div class="mag-card-foot">
        <span>مطالعه راهنما ←</span>
        <small style="color:var(--muted);font-weight:400">جدید</small>
      </div>
    </a>'''
    
    content = content.replace('<div class="mag-grid" id="magGrid">', '<div class="mag-grid" id="magGrid">' + card_html)
    with open(mag_path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"Added /{slug}/ to mag/index.html")

def update_index_html(slug, title):
    index_path = "index.html"
    if not os.path.exists(index_path):
        return
    with open(index_path, "r", encoding="utf-8") as f:
        content = f.read()
    if f"/{slug}/" in content:
        return
    pattern = r'(<ul class="guides[^"]*">)(.*?)</ul>'
    match = re.search(pattern, content, re.DOTALL)
    if match:
        guides_inner = match.group(2)
        items_count = len(re.findall(r'<li>', guides_inner)) + 1
        persian_nums = ["۰","۱","۲","۳","۴","۵","۶","۷","۸","۹","۱۰","۱۱","۱۲","۱۳","۱۴","۱۵"]
        p_num = persian_nums[items_count] if items_count < len(persian_nums) else str(items_count)
        new_item = f'\n      <li><a href="/{slug}/"><span class="num">{p_num}</span><span>{title}</span><em>راهنما</em></a></li>'
        new_guides = guides_inner + new_item
        content = content.replace(guides_inner, new_guides)
        with open(index_path, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"Added /{slug}/ to index.html guides list")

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

    if not selected_topic:
        print("All predefined topics have already been published!")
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
    update_index_html(selected_topic["slug"], selected_topic["title"])
    update_mag_html(selected_topic["slug"], selected_topic["title"], selected_topic["desc"])
    print("🎉 Publishing pipeline complete!")

if __name__ == "__main__":
    main()
