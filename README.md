# hesabbashi

حساب‌باشی آنلاین — مرجع محاسبه قوانین کار، دستمزد، عیدی و بازار طلا ایران.

## ساختار

```
index.html            صفحه اصلی + ۵ ماشین‌حساب (فیش حقوقی، عیدی، سنوات، وام، حباب طلا)
eydi/                 راهنمای فرمول و جدول عیدی ۱۴۰۵
hobab/                راهنمای حباب سکه و ارزش ذاتی طلا
overtime/             راهنمای اضافه‌کاری، جمعه‌کاری و شب‌کاری
taahol/               راهنمای بخشنامه حق تأهل
arz/                  راهنمای ارز مسافرتی ۵۰۰ دلاری
404.html              صفحه خطای فارسی
assets/fonts/         فونت وزیرمتن (خود میزبان، بدون CDN)
assets/img/           فاوآیکون، آیکون PWA و تصاویر اشتراک‌گذاری (og)
assets/site.webmanifest
robots.txt            sitemap.xml            CNAME
```

## ارقام قانونی ۱۴۰۵

ماشین‌حساب فیش حقوقی از ثابت‌های `CFG` در `index.html` استفاده می‌کند:

- حداقل مزد روزانه ۵۵۴,۱۸۵ تومان / ماهانه ۱۶,۶۲۵,۵۵۰ تومان
- حق مسکن ۳,۰۰۰,۰۰۰ — بن خواربار ۲,۲۰۰,۰۰۰ — حق تأهل ۵۰۰,۰۰۰ — پایه سنوات ۵۰۰,۰۰۰
- حق اولاد: سه روز حداقل مزد برای هر فرزند (مشروط به ۷۲۰ روز سابقه بیمه)، معاف از حق بیمه
- پلکان مالیات حقوق: معاف تا ۴۰ میلیون، سپس ۱۰٪/۱۵٪/۲۰٪/۲۵٪/۳۰٪
- عیدی: ۶۰ روز آخرین مزد، سقف قانونی ۹۰ روز حداقل مزد، معافیت مالیاتی ۴۰ میلیون تومان

هر سال با بخشنامه شورای عالی کار و قانون بودجه، همین ارقام را در `CFG` به‌روز کنید.

## انتشار

هاست: GitHub Pages (برنچ `main`). DNS در ابر آروان به حالت DNS-Only (بدون پروکسی CDN)
تا گیت‌هاب گواهی SSL را خودش صادر و به‌روز کند.

انتشار با گیت معمولی:

```bash
git add -A && git commit -m "..." && git push origin main
```

استفاده از REST API (بدون نیاز به git) — **توکن را داخل فایل ذخیره نکنید**؛
آن را در متغیر محیطی `GH_TOKEN` بگذارید:

```python
import base64, json, os, urllib.request

TOKEN = os.environ["GH_TOKEN"]
REPO = "shamiz1373-dot/hesabbashi"
API = f"https://api.github.com/repos/{REPO}/contents"


def push_file(path, content_str, message):
    url = f"{API}/{path}"
    req = urllib.request.Request(url, headers={"Authorization": f"token {TOKEN}",
                                               "User-Agent": "Hesabbashi-Publisher"})
    sha = None
    try:
        with urllib.request.urlopen(req) as r:
            sha = json.loads(r.read().decode()).get("sha")
    except Exception:
        pass
    payload = {"message": message,
               "content": base64.b64encode(content_str.encode("utf-8")).decode("utf-8")}
    if sha:
        payload["sha"] = sha                      # از بازنویسی همزمان جلوگیری می‌کند
    req = urllib.request.Request(url, data=json.dumps(payload).encode(), method="PUT",
                                 headers={"Authorization": f"token {TOKEN}",
                                          "User-Agent": "Hesabbashi-Publisher",
                                          "Content-Type": "application/json"})
    with urllib.request.urlopen(req) as r:
        return json.loads(r.read().decode())


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("local")
    ap.add_argument("-m", "--message", default="Update site content")
    a = ap.parse_args()
    res = push_file(a.path, open(a.local, encoding="utf-8").read(), a.message)
    print(res["commit"]["sha"][:7], res["content"]["path"])
```

پس از هر صفحه جدید: `sitemap.xml` را به‌روز کنید و URL را در سرچ کنسول درخواست ایندکس بدهید.

## تبلیغات یکتانت

کد loader در همه صفحات فعال است. برای نمایش بنر باید `container` هر بنر از پنل ناشران
یکتانت داخل `div.adslot` کپی شود (مثلاً `<div class="ynt-element" data-identifier="...">`).
تا وقتی این کار نشده باشد جایگاه‌ها خالی می‌مانند و چیزی به کاربر نشان داده نمی‌شود.
**هرگز روی تبلیغات کلیک نشود** — سیستم ضدتقلب یکتانت حساب ناشر را مسدود می‌کند.

## نکات

- نتایج ابزارها راهنماست و جایگزین نظر حسابدار رسمی یا اداره کار نیست.
- فونت‌ها خودمیزبان‌اند؛ از CDN‌های خارجی (گوگل فونت‌ها و…) استفاده نکنید.