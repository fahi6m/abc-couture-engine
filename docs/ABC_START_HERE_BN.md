# ABC Couture Engine — ব্যবহার সহজ করার নির্দেশনা

**মূল ফোকাস:** Lingerie Design। একই ABC Protocol ব্যবহার করে Dresses, Shirts, Tops, Skirts, Corsets, Swimwear এবং অন্যান্য Garments-ও কাজ করা যাবে।

এই পৃষ্ঠাটি একটি **সহজ ব্যবহারের নির্দেশিকা**, নতুন Protocol বা আগের Prompt-এর পরিবর্তিত সংস্করণ নয়।

## সবচেয়ে সহজ ব্যবহার

Existing ABC Couture Engine-এর Codex Project-এ একটি নতুন Task শুরু করুন। তারপর শুধু একটি লাইন লিখুন:

```text
ABC START: <পোশাকের URL>
```

অথবা:

```text
ABC START: আমি যে পোশাকের ছবিগুলো দিয়েছি, সেগুলো দিয়ে পুরো ABC Protocol চালাও।
```

উদাহরণ:

```text
ABC START: https://example.com/product-page
```

```text
ABC START: attached photos — lingerie
```

```text
ABC START: attached photos — dresses
```

এগুলো শুধুই উদাহরণ; URL অবশ্যই আপনার প্রকৃত Product/Category URL হতে হবে।

**পুরো Master Prompt আবার লেখা প্রয়োজন নেই।**

## কী অপরিবর্তিত থাকবে

- `protocol/source/ABC_Protocol_original.pdf`: Original Italian 18-section ABC Protocol, একমাত্র authoritative source।
- `protocol/protocol_spec.json`: একই ১৮ Section Mapping।
- `AGENTS.md`, `.agents/skills/abc-couture/SKILL.md`, `config/artwork_locks.json`: Original Project Rules ও Locked Style।
- ABC Protocol-এর চারটি পূর্ণ Fashion Figure (Front / True Side / Three-Quarter / Back), Technical Patterns, Construction, Original Reference Images, A3 PDF এবং Independent Quality Verification।
- Factory-Ready কথাটি শুধুমাত্র মাপ, Material Data, Fit Tests ও Manufacturing Specs যাচাই হলে ব্যবহার করা যাবে।

## কী নতুন

নতুন `.agents/skills/abc-universal-start/SKILL.md` একটি **optional convenience layer**।

এটি পোশাকের Category শনাক্ত করে একই ABC Protocol-এর প্রাসঙ্গিক গার্মেন্ট-নির্দিষ্ট নির্দেশনা সাজাতে সাহায্য করে:

- Lingerie → cups, underwire, lace, embroidery, wings, closures
- Dress → bodice, skirt, lining, drape, fastenings
- Shirt/Top → collar, placket, sleeves, cuffs, hem
- অন্যান্য পোশাক → কেবল সত্যিই দৃশ্যমান ও প্রাসঙ্গিক অংশ

অথবা কোনো Detail জানা না থাকলে `TBC` হিসেবে চিহ্নিত থাকবে। অনুমান করে পূরণ করা হবে না।

## সীমাবদ্ধতা

এই Skill একা নতুন Browser, Image Generator বা Factory Measurement Tool তৈরি করে না। প্রকৃত Product Extraction, Image Generation এবং Dossier Output সংশ্লিষ্ট Codex/Cloud Tool-এর সক্ষমতার ওপর নির্ভর করে। কোনো Tool unavailable হলে কাজটিকে সফল ঘোষণা করা যাবে না।

ব্যবহারকারীকে Coding, Terminal, Mac Setup বা বারবার Permission দিতে হবে না। সংবেদনশীল বা ধ্বংসাত্মক পদক্ষেপে আলাদা অনুমোদন লাগতে পারে।

**Final Status:** ব্যবহারকারীর স্পষ্ট সম্মতি ছাড়া `ABC-FINAL — APPROVED` নয়।
