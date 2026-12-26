<h1 align="center"><img src="assets/cover.png" alt="غلاف برتقالي: مئات المؤشرات تشير إلى كلمة untouch ولا يلمسها أي منها"></h1>

<div dir="rtl">

كتبت للذكاء الاصطناعي "لا تلمس مجلد `vendor`"، وبعد أربعين خطوة عدّل عليه.

هذه المهارة تجعله يسجل شرطك لحظة ما تقوله، وتمنع التعديل الذي يخالفه، وتقارن الملفات الحقيقية بالشرط قبل أن ينهي عمله. [English](README.md)

## لماذا هذه المشكلة

[دراسة من 2026 على 20,574 جلسة حقيقية](https://arxiv.org/abs/2605.29442) صنّفت المواقف التي اضطر فيها المبرمج إلى الاعتراض. أكثرها شيوعاً أن يخالف الذكاء الاصطناعي شرطاً صريحاً: 38% من الحالات، و49% في أدوات سطر الأوامر.

## التثبيت

تحتاج git و Python 3.8 أو أحدث.

في Claude Code، مع المنع:

</div>

```text
/plugin marketplace add smhndz/untouch
/plugin install untouch@untouch
```

<div dir="rtl">

في Codex وغيره، بدون منع، ولم أجربها هناك بعد:

</div>

```bash
npx skills add smhndz/untouch
```

<div dir="rtl">

بعدها تكلم بشكل طبيعي وبأي لغة، مثل "لا تعدل ملف الدخول" أو "عدّل هذا الملف فقط" أو "لا تسوي commit". ولإلغاء شرط، قل ذلك.

## هل تعمل؟

- سجّل Claude Haiku الشرط بنفسه في 8 من 8 محادثات تجريبية.
- المنع والفحص جربتهما داخل Claude Code واشتغلا.
- لم يثبت أنها تقلل المخالفات. في 14 محادثة بدون الإضافة لم يخالف Haiku أي شرط أصلاً، ومهامي قصيرة بينما الدراسة على جلسات طويلة.

اعتبرها حزام أمان. إن كانت عندك مهمة يخالف فيها الذكاء الاصطناعي شرطك، أرسلها في issue.

التفاصيل وما لا تستطيع فعله في [النسخة الإنكليزية](README.md). الرخصة MIT.

## من نفس المجموعة

<table>
  <tr>
    <td align="center" width="33%"><a href="https://github.com/smhndz/unhide"><img src="https://raw.githubusercontent.com/smhndz/unhide/main/assets/cover.png" alt="unhide"></a><br><b>unhide</b><br>تكشف الأخطاء المخفية</td>
    <td align="center" width="33%"><a href="https://github.com/smhndz/unrush"><img src="https://raw.githubusercontent.com/smhndz/unrush/main/assets/cover.png" alt="unrush"></a><br><b>unrush</b><br>تجيب قبل أن تعدّل</td>
    <td align="center" width="33%"><a href="https://github.com/smhndz/topout"><img src="https://raw.githubusercontent.com/smhndz/topout/main/assets/cover.png" alt="topout"></a><br><b>topout</b><br>تبني نظاماً كاملاً</td>
  </tr>
</table>

</div>
