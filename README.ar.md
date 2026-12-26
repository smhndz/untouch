<h1 align="center"><img src="assets/cover.png" alt="غلاف برتقالي: مئات المؤشرات تشير إلى كلمة untouch ولا يلمسها أي منها"></h1>

<div dir="rtl">

كتبت للذكاء الاصطناعي "لا تلمس مجلد `vendor`"، وبعد أربعين خطوة عدّل عليه.

هذه المهارة تجعله يسجل شرطك لحظة ما تقوله، وتمنع التعديل الذي يخالفه، وتقارن الملفات الحقيقية بالشرط قبل أن ينهي عمله. [English](README.md)

![تقول: لا تلمس src/auth. يحاول المساعد تعديل src/auth/login.py فيُمنع، ولا يتغير الملف.](assets/demo-ar.svg)

## لماذا هذه المشكلة

[دراسة من 2026 على 20,574 جلسة حقيقية](https://arxiv.org/abs/2605.29442) صنّفت المواقف التي اضطر فيها المبرمج إلى الاعتراض. أكثرها شيوعاً أن يخالف الذكاء الاصطناعي شرطاً صريحاً: 38% من الحالات، و49% في أدوات سطر الأوامر.

## التثبيت

تحتاج git و Python 3.8 أو أحدث.

**Claude Code**

</div>

```text
/plugin marketplace add smhndz/untouch
/plugin install untouch@untouch
```

<div dir="rtl">

**Codex**

</div>

```bash
codex plugin marketplace add smhndz/untouch
codex plugin add untouch@untouch
```

<div dir="rtl">

شغّل Codex واكتب `/hooks` ووافق على الـ hooks مرة واحدة. قبل ذلك لا تعمل.

**Cursor**

</div>

```bash
git clone https://github.com/smhndz/untouch "$HOME/.cursor/plugins/local/untouch"
```

<div dir="rtl">

ثم أعد تحميل النافذة.

**Antigravity CLI**

</div>

```bash
agy plugin install https://github.com/smhndz/untouch
```

<div dir="rtl">

**GitHub Copilot CLI**

</div>

```bash
copilot plugin marketplace add smhndz/untouch
copilot plugin install untouch@untouch
```

<div dir="rtl">

**OpenCode 2**

</div>

```bash
opencode plugin add github:smhndz/untouch
```

<div dir="rtl">

**OpenCode 1**  
في ملف `opencode.json`:

</div>

```json
{ "plugin": ["untouch@git+https://github.com/smhndz/untouch.git"] }
```

<div dir="rtl">

**Pi**

</div>

```bash
pi install git:github.com/smhndz/untouch
```

<div dir="rtl">

**Gemini CLI و Windsurf و Kimi Code وغيرها**  
المهارة بدون hooks:

</div>

```bash
npx skills add smhndz/untouch
```

<div dir="rtl">

### ماذا يعمل وأين

| البرنامج | ماذا تفعل فيه | جُرّبت |
|---|---|---|
| Claude Code و Codex و Copilot CLI و Antigravity CLI و OpenCode 1 و 2 و Pi | تمنع وتفحص | نعم |
| Cursor | نفس الشيء بحسب توثيقه | ليس بعد |
| Gemini CLI وغيره | يسجل المساعد الشروط ويشغّل الفحص بنفسه، ولا يُمنع شيء | التثبيت فقط |

"جُرّبت" تعني: في البرنامج الحقيقي على ويندوز، مع ردود مكتوبة مسبقاً بدل النموذج. طلبت شيئاً يخالف الشرط ثم نظرت إلى الملفات. لم تُجرّب على macOS و Linux بعد. وفي OpenCode يحتاج الفحص الأخير إلى النافذة العادية، لأن `opencode run` يُغلق قبله.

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
    <td align="center" width="25%"><a href="https://github.com/smhndz/unhide"><img src="https://raw.githubusercontent.com/smhndz/unhide/main/assets/cover.png" alt="unhide"></a><br><b>unhide</b><br>تكشف الأخطاء المخفية</td>
    <td align="center" width="25%"><a href="https://github.com/smhndz/unrush"><img src="https://raw.githubusercontent.com/smhndz/unrush/main/assets/cover.png" alt="unrush"></a><br><b>unrush</b><br>تجيب قبل أن تعدّل</td>
    <td align="center" width="25%"><a href="https://github.com/smhndz/topout"><img src="https://raw.githubusercontent.com/smhndz/topout/main/assets/cover.png" alt="topout"></a><br><b>topout</b><br>تبني نظاماً كاملاً</td>
    <td align="center" width="25%"><a href="https://github.com/smhndz/unhand"><img src="https://raw.githubusercontent.com/smhndz/unhand/main/assets/cover.png" alt="unhand"></a><br><b>unhand</b><br>تكتب بخط يدك</td>
  </tr>
</table>

إذا أفادتك untouch، فالنجمة تساعد غيرك على إيجادها.

</div>
