#!/usr/bin/env python3
"""The App Store page of InternationalCall for iPhone in every App Store language that listing.py (en-US) and
locales.py (es-MX, es-ES, pt-BR, fr-FR) do not write: 45 more, so people searching the App Store in their own
language find the app in their own words.

  locales_more.py <app-store-version-id>      writes every locale below onto that version (meant for 1.0.1)
  python3 -c "import locales_more as m; m.check()"     checks the texts only, touches no API

Each locale gets a name and subtitle (on the app's editable app info, the one a new version opens) and a
description, keywords, promotional text and links (on the version). From the second version on, Apple also requires
"What's New" in every language of the version, so main() writes it here for these 45 and for the five languages
listing.py and locales.py write (which do not set it). Re-running writes the same texts again; nothing is duplicated.

The listing's facts and Apple rules are the ones listing.py states: calling credit is bought in the app only (the
texts never mention paying anywhere else; the account sentence says only that it also works in a browser), prepaid credit
never expires, a call nobody answers costs nothing, and the app cannot call emergency numbers. The
Chinese (Simplified) text never promises calls to mainland China, which our carrier cannot reach, and no text names
a carrier-closed country as a destination. No text names another platform or another app.

APP_STORE_LOCALES is Apple's list of App Store localization codes as the App Store Connect API takes them (read
2 Dec 2026 from "Managing metadata in your app by using locale shortcodes"; 50 languages, including the 11 Apple added
in 2026: bn-BD, gu-IN, kn-IN, ml-IN, mr-IN, or-IN, pa-IN, sl-SI, ta-IN, te-IN, ur-PK). check() fails if this file and
that list drift apart.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from listing import SITE, asc  # noqa: E402

APP_STORE_LOCALES = (
    "ar-SA", "bn-BD", "ca", "zh-Hans", "zh-Hant", "hr", "cs", "da", "nl-NL", "en-AU", "en-CA", "en-GB", "en-US",
    "fi", "fr-FR", "fr-CA", "de-DE", "el", "gu-IN", "he", "hi", "hu", "id", "it", "ja", "kn-IN", "ko", "ms", "ml-IN",
    "mr-IN", "no", "or-IN", "pl", "pt-BR", "pt-PT", "pa-IN", "ro", "ru", "sk", "sl-SI", "es-MX", "es-ES", "sv",
    "ta-IN", "te-IN", "th", "tr", "uk", "ur-PK", "vi",
)
WRITTEN_ELSEWHERE = ("en-US", "es-MX", "es-ES", "pt-BR", "fr-FR")  # listing.py, locales.py

AR_SA_DESCRIPTION = """اتصل بأهلك من أي مكان في العالم: الهاتف الأرضي لعائلتك، أو بنكك، أو جهة حكومية، أو رقم أمريكي مجاني 1-800، من هاتف iPhone عبر الواي فاي أو بيانات الجوال.

يُجري InternationalCall مكالمات هاتفية حقيقية إلى الهواتف المحمولة والأرضية في أكثر من 200 دولة. يرد الشخص أو المكتب الذي تتصل به من هاتفه العادي، ولا يحتاج إلى أي تطبيق.

مصمم لمن يعيش أو يدرس أو يعمل أو يسافر في الخارج:
- اتصل بخدمة عملاء بنكك من الخارج، بما في ذلك الأرقام الأمريكية المجانية 1-800 و888 و877 التي لا تصل إليها معظم الهواتف من خارج البلاد
- اتصل بالجهات الحكومية في بلدك: مصلحة الضرائب، والجوازات والهجرة، والتأمينات والمعاشات، وقروض الطلاب
- اتصل بالهاتف الأرضي أو المحمول لعائلتك
- اعثر على الرقم الصحيح في دليل البنوك والجهات والمكاتب، واتصل به بلمسة واحدة
- اختر رقمًا من جهات الاتصال

ادفع فقط مقابل ما تتحدث. اشترِ رصيد المكالمات داخل التطبيق؛ لا تنتهي صلاحيته ولا يوجد اشتراك. يظهر سعر الدقيقة لكل رقم قبل أن يرن، والمكالمة التي لا يرد عليها أحد لا تكلف شيئًا.

بلا عقد، وبلا شريحة SIM، ودون الحاجة إلى رقم هاتف خاص بك. يُحفظ رصيدك ومكالماتك في حسابك على InternationalCall.co، الذي يعمل أيضًا على internationalcall.co في أي متصفح.

لا يستطيع InternationalCall الاتصال بأرقام الطوارئ (911 و112 و999). احتفظ دائمًا بهاتف عادي لحالات الطوارئ."""

BN_BD_DESCRIPTION = """পৃথিবীর যেকোনো জায়গা থেকে দেশে কল করুন: পরিবারের ল্যান্ডফোন, আপনার ব্যাংক, কোনো সরকারি অফিস বা আমেরিকার টোল-ফ্রি 1-800 নম্বর, আপনার iPhone থেকে Wi-Fi বা মোবাইল ডেটা দিয়ে।

InternationalCall 200টিরও বেশি দেশের মোবাইল ও ল্যান্ডফোনে আসল ফোন কল করে। যাঁকে বা যে অফিসে কল করছেন, তাঁরা নিজেদের সাধারণ ফোনেই ধরবেন, কোনো অ্যাপ লাগবে না।

যাঁরা বিদেশে থাকেন, পড়াশোনা করেন, কাজ করেন বা ঘুরতে যান, তাঁদের জন্য:
- বিদেশ থেকে আপনার ব্যাংকের কাস্টমার কেয়ারে কল করুন, আমেরিকার টোল-ফ্রি 1-800, 888 ও 877 নম্বরেও, যেগুলোতে উত্তর আমেরিকার বাইরে থেকে বেশিরভাগ ফোন পৌঁছাতে পারে না
- দেশের অফিসে কল করুন: কর অফিস, পাসপোর্ট ও ইমিগ্রেশন, পেনশন অফিস
- পরিবারের ল্যান্ডফোন বা মোবাইলে কল করুন
- ব্যাংক, সরকারি দপ্তর ও অফিসের ডিরেক্টরিতে সঠিক নম্বর খুঁজে এক ট্যাপে কল করুন
- পরিচিতি থেকে নম্বর বেছে নিন

যতটুকু কথা, ততটুকু খরচ। অ্যাপের ভেতরেই কলিং ক্রেডিট কিনুন; এর মেয়াদ কখনো শেষ হয় না, কোনো সাবস্ক্রিপশন নেই। প্রতিটি নম্বরের প্রতি মিনিটের রেট রিং হওয়ার আগেই দেখা যায়, আর কেউ না ধরলে কোনো খরচ নেই।

চুক্তি নেই, সিম কার্ড নেই, নিজের ফোন নম্বরও লাগে না। আপনার ক্রেডিট ও কল আপনার InternationalCall.co অ্যাকাউন্টে থাকে, যা যেকোনো ব্রাউজারে internationalcall.co-তেও চলে।

InternationalCall জরুরি নম্বরে (999, 112, 911) কল করতে পারে না। জরুরি প্রয়োজনের জন্য সবসময় একটি সাধারণ ফোন সাথে রাখুন।"""

CA_DESCRIPTION = """Truca a casa des de qualsevol lloc del món: al fix de la teva família, al teu banc, a una oficina de l'administració o a un número gratuït 1-800 dels Estats Units, des del teu iPhone per wifi o dades mòbils.

InternationalCall fa trucades telefòniques reals a mòbils i fixos de més de 200 països. La persona o l'oficina a qui truques respon des del seu telèfon de sempre i no necessita cap app.

Pensada per a qui viu, estudia, treballa o viatja a l'estranger:
- Truca al servei d'atenció al client del teu banc des de l'estranger, també als números gratuïts 1-800, 888 i 877 dels Estats Units, als quals la majoria de telèfons no arriben des de fora del país
- Truca a les oficines de casa: Hisenda, la Seguretat Social i la pensió, el passaport i el DNI
- Truca al fix o al mòbil de la teva família
- Troba el número correcte al directori de bancs, organismes i oficines, i truca-hi amb un toc
- Tria un número dels teus Contactes

Paga només el que parles. Compra saldo per trucar a l'app; no caduca mai i no hi ha cap subscripció. El preu per minut de cada número es veu abans que soni, i una trucada que ningú no respon no costa res.

Sense contracte, sense targeta SIM i sense número propi. El teu saldo i les teves trucades es guarden al teu compte d'InternationalCall.co, que també funciona a internationalcall.co des de qualsevol navegador.

InternationalCall no pot trucar a números d'emergència (112, 911). Tingues sempre a mà un telèfon normal per a les emergències."""

ZH_HANS_DESCRIPTION = """在世界任何地方都能打国际电话：打给家人的座机、你的银行、政府部门，或美国的 1-800 免费电话，用 iPhone 通过 Wi-Fi 或移动数据就能拨打。

InternationalCall 拨打的是真正的电话，可以打到 200 多个国家和地区的手机和座机。你打给的人或机构用平常的电话直接接听，不需要安装任何应用。

专为在海外生活、留学、工作或旅行的人设计：
- 在海外拨打银行客服，包括美国的 1-800、888 和 877 免费电话，大多数手机在北美以外都打不通这些号码
- 拨打各类机构：税务部门、出入境和护照服务、养老金和助学贷款机构
- 拨打家人的座机或手机
- 在银行、政府部门和机构的号码目录里找到正确号码，轻点一下即可拨打
- 从通讯录中选择号码

只为通话付费。在应用内购买通话余额；余额永不过期，也没有订阅。每个号码的每分钟价格在响铃前就会显示，无人接听的电话不收费。

无需合约，无需 SIM 卡，也不需要自己的电话号码。你的余额和通话记录保存在你的 InternationalCall.co 账户中，该账户也可以在任何浏览器中通过 internationalcall.co 使用。

InternationalCall 无法拨打紧急电话（如 112、911、999）。请始终备好一部普通电话以应对紧急情况。"""

ZH_HANT_DESCRIPTION = """在世界任何地方都能打電話回家：打給家裡的市話、你的銀行、政府機關，或美國的 1-800 免付費電話，用 iPhone 透過 Wi-Fi 或行動數據就能撥打。

InternationalCall 撥打的是真正的電話，可以打到 200 多個國家和地區的手機和市話。你打給的人或機構用平常的電話直接接聽，不需要安裝任何 App。

專為在國外生活、留學、工作或旅行的人設計：
- 在國外撥打銀行客服，包括美國的 1-800、888 和 877 免付費電話，大多數手機在北美以外都打不通這些號碼
- 撥打家鄉的機關：稅務機關、出入境與護照業務、年金或退休金機構、學貸
- 撥打家人的市話或手機
- 在銀行、政府機關與機構的號碼目錄中找到正確號碼，輕點一下就能撥打
- 從聯絡人中選擇號碼

講多少付多少。在 App 內購買通話餘額；餘額永不過期，也沒有訂閱。每個號碼的每分鐘價格在響鈴前就會顯示，沒人接聽的電話不收費。

不用綁約、不用 SIM 卡，也不需要自己的電話號碼。你的餘額和通話記錄存放在你的 InternationalCall.co 帳戶中，這個帳戶也能在任何瀏覽器透過 internationalcall.co 使用。

InternationalCall 無法撥打緊急電話（如 110、119、999、112、911）。請隨時準備一支一般電話以備緊急情況。"""

HR_DESCRIPTION = """Nazovite kući s bilo kojeg mjesta na svijetu: fiksni telefon obitelji, svoju banku, državni ured ili američki besplatni broj 1-800, sa svog iPhonea putem Wi-Fi mreže ili mobilnih podataka.

InternationalCall obavlja prave telefonske pozive na mobitele i fiksne brojeve u više od 200 zemalja. Osoba ili ured koji zovete javlja se na svoj obični telefon i ne treba nikakvu aplikaciju.

Za sve koji žive, studiraju, rade ili putuju u inozemstvu:
- Nazovite korisničku službu svoje banke iz inozemstva, pa i američke besplatne brojeve 1-800, 888 i 877, koje većina telefona izvan zemlje ne može dobiti
- Nazovite urede kod kuće: Poreznu upravu, policiju za putovnicu, HZMO za mirovinu, HZZO
- Nazovite obitelj na fiksni telefon ili mobitel
- Pronađite pravi broj u imeniku banaka, institucija i ureda i nazovite ga jednim dodirom
- Odaberite broj iz svojih Kontakata

Plaćate samo ono što razgovarate. Kredit kupujete u aplikaciji; nikad ne istječe i nema pretplate. Cijena po minuti za svaki broj vidi se prije nego što zazvoni, a poziv na koji se nitko ne javi ne košta ništa.

Bez ugovora, bez SIM kartice i bez vlastitog broja. Vaš kredit i pozivi spremljeni su na vašem računu InternationalCall.co, koji radi i na internationalcall.co u bilo kojem pregledniku.

InternationalCall ne može zvati brojeve za hitne slučajeve (112, 192, 911). Za hitne slučajeve uvijek imajte pri ruci običan telefon."""

CS_DESCRIPTION = """Volejte domů odkudkoli na světě: na pevnou linku rodiny, do své banky, na úřad nebo na americké bezplatné číslo 1-800, ze svého iPhonu přes Wi-Fi nebo mobilní data.

InternationalCall uskutečňuje skutečné telefonní hovory na mobily a pevné linky ve více než 200 zemích. Člověk nebo úřad, kterému voláte, to zvedne na svém běžném telefonu a nepotřebuje žádnou aplikaci.

Pro všechny, kdo žijí, studují, pracují nebo cestují v zahraničí:
- Volejte zákaznickou linku své banky ze zahraničí, i americká bezplatná čísla 1-800, 888 a 877, na která se většina telefonů ze zahraničí nedovolá
- Volejte úřady doma: finanční úřad, pasové oddělení, ČSSZ kvůli důchodu, zdravotní pojišťovnu
- Volejte rodině na pevnou linku nebo mobil
- Najděte správné číslo v adresáři bank, úřadů a institucí a zavolejte jedním klepnutím
- Vyberte číslo ze svých Kontaktů

Platíte jen za to, co provoláte. Kredit si koupíte v aplikaci; nikdy nepropadá a není to předplatné. Cenu za minutu každého čísla uvidíte dřív, než začne zvonit, a hovor, který nikdo nezvedne, nic nestojí.

Bez smlouvy, bez SIM karty a bez vlastního čísla. Váš kredit a hovory jsou uložené na vašem účtu InternationalCall.co, který funguje i na internationalcall.co v jakémkoli prohlížeči.

InternationalCall neumí volat na tísňová čísla (112, 155, 911). Na tísňová volání mějte vždy po ruce běžný telefon."""

DA_DESCRIPTION = """Ring hjem fra hele verden: til din families fastnettelefon, din bank, et offentligt kontor eller et amerikansk gratisnummer på 1-800, fra din iPhone over wifi eller mobildata.

InternationalCall foretager rigtige telefonopkald til mobiler og fastnet i mere end 200 lande. Den person eller det kontor, du ringer til, svarer på sin almindelige telefon og skal ikke bruge nogen app.

Lavet til dig, der bor, studerer, arbejder eller rejser i udlandet:
- Ring til din banks kundeservice fra udlandet, også amerikanske gratisnumre på 1-800, 888 og 877, som de fleste telefoner ikke kan nå uden for landet
- Ring til kontorer derhjemme: Skattestyrelsen, borgerservice og pas, pension og SU-lån
- Ring til din families fastnet eller mobil derhjemme
- Find det rigtige nummer i oversigten over banker, myndigheder og kontorer, og ring op med ét tryk
- Vælg et nummer fra dine Kontakter

Betal kun for den tid, du taler. Køb taletid i appen; den udløber aldrig, og der er intet abonnement. Minutprisen for hvert nummer vises, før det ringer, og et opkald, som ingen besvarer, koster ingenting.

Ingen kontrakt, intet SIM-kort og intet eget telefonnummer. Din kredit og dine opkald ligger på din InternationalCall.co-konto, som også virker på internationalcall.co i enhver browser.

InternationalCall kan ikke ringe til alarmnumre (112, 911). Hav altid en almindelig telefon til nødsituationer."""

NL_NL_DESCRIPTION = """Bel naar huis vanaf elke plek ter wereld: de vaste lijn van je familie, je bank, een overheidsinstantie of een gratis 1-800-nummer in de VS, vanaf je iPhone via wifi of mobiele data.

InternationalCall voert echte telefoongesprekken naar mobiele en vaste nummers in meer dan 200 landen. De persoon of instantie die je belt, neemt gewoon op met de eigen telefoon en heeft geen app nodig.

Gemaakt voor iedereen die in het buitenland woont, studeert, werkt of reist:
- Bel de klantenservice van je bank vanuit het buitenland, ook de gratis 1-800-, 888- en 877-nummers in de VS, die de meeste telefoons van buiten het land niet kunnen bereiken
- Bel instanties thuis: de Belastingdienst, de gemeente voor je paspoort, je pensioenfonds of uitkeringsinstantie, DUO voor je studieschuld
- Bel de vaste lijn of mobiel van je familie thuis
- Vind het juiste nummer in de gids met banken, instanties en kantoren en bel het met één tik
- Kies een nummer uit je Contacten

Betaal alleen voor wat je belt. Koop beltegoed in de app; het verloopt nooit en er is geen abonnement. De prijs per minuut van elk nummer zie je voordat het overgaat, en een gesprek dat niemand opneemt, kost niets.

Geen contract, geen simkaart en geen eigen telefoonnummer nodig. Je tegoed en je gesprekken staan op je InternationalCall.co-account, dat ook werkt op internationalcall.co in elke browser.

InternationalCall kan geen alarmnummers bellen (112, 911). Houd voor noodgevallen altijd een gewone telefoon bij de hand."""

EN_AU_DESCRIPTION = """Call home from anywhere in the world: your family's landline, your bank, a government office or a US toll-free 1-800 number, from your iPhone over Wi-Fi or mobile data.

InternationalCall places real phone calls to mobiles and landlines in more than 200 countries. The person or office you call answers on their ordinary phone and needs no app.

Made for Australians living, studying, working or travelling overseas, and anyone else abroad:
- Call your bank's customer service from overseas, including US toll-free 1-800, 888 and 877 numbers that most phones cannot reach from outside North America
- Call offices back home: the ATO, Centrelink and Medicare, passport services, your super fund
- Call your family's landline or mobile at home
- Find the right number in the directory of banks, agencies and offices, then call it with one tap
- Pick a number from your Contacts

Choose a prepaid pack in the app. You see the calling credit in US dollars and the price the App Store will charge before you buy. Credit never expires. There is no monthly subscription or connection fee. Check the rate before you call. Unanswered calls cost nothing.

No contract, no SIM card, no phone number of your own needed. Your credit and calls are kept on your InternationalCall.co account, which also works at internationalcall.co in any browser.

InternationalCall cannot call emergency numbers (000, 112, 911). Always keep a normal phone for emergencies."""

EN_CA_DESCRIPTION = """Call home from anywhere in the world: your family's landline, your bank, a government office or a Canadian or US toll-free 1-800 number, from your iPhone over Wi-Fi or mobile data.

InternationalCall places real phone calls to cellphones and landlines in more than 200 countries. The person or office you call answers on their ordinary phone and needs no app.

Made for people living, studying, working, travelling or wintering abroad:
- Call your bank's customer service from abroad, including Canadian and US toll-free 1-800, 888 and 877 numbers that most phones cannot reach from outside North America
- Call offices back home: the CRA, Service Canada for your pension, EI or passport, student loans
- Call your family's landline or cellphone at home
- Find the right number in the directory of banks, agencies and offices, then call it with one tap
- Pick a number from your Contacts

Choose a prepaid pack in the app. You see the calling credit in US dollars and the price the App Store will charge before you buy. Credit never expires. There is no monthly subscription or connection fee. Check the rate before you call. Unanswered calls cost nothing.

No contract, no SIM card, no phone number of your own needed. Your credit and calls are kept on your InternationalCall.co account, which also works at internationalcall.co in any browser.

InternationalCall cannot call emergency numbers (911, 112). Always keep a normal phone for emergencies."""

EN_GB_DESCRIPTION = """Ring home from anywhere in the world: your family's landline, your bank, a government office or a US toll-free 1-800 number, from your iPhone over Wi-Fi or mobile data.

InternationalCall places real phone calls to mobiles and landlines in more than 200 countries. The person or office you ring answers on their ordinary phone and needs no app.

Made for people living, studying, working or travelling abroad:
- Ring your bank's customer service from abroad, including US toll-free 1-800, 888 and 877 numbers that most phones cannot reach from outside North America
- Ring offices back home: HMRC and other tax offices, passport and immigration lines, the DWP and pension services, student loans
- Ring your family's landline or mobile at home
- Find the right number in the directory of banks, agencies and offices, then ring it with one tap
- Pick a number from your Contacts

Choose a prepaid pack in the app. You see the calling credit in US dollars and the price the App Store will charge before you buy. Credit never expires. There is no monthly subscription or connection fee. Check the rate before you call. Unanswered calls cost nothing.

No contract, no SIM card, no phone number of your own needed. Your credit and calls are kept on your InternationalCall.co account, which also works at internationalcall.co in any browser.

InternationalCall cannot call emergency numbers (999, 112, 911). Always keep a normal phone for emergencies."""

FI_DESCRIPTION = """Soita kotiin mistä päin maailmaa tahansa: perheesi lankapuhelimeen, pankkiisi, virastoon tai Yhdysvaltojen maksuttomaan 1-800-numeroon, iPhonellasi Wi-Fin tai mobiilidatan kautta.

InternationalCall soittaa oikeita puheluita matkapuhelimiin ja lankapuhelimiin yli 200 maassa. Henkilö tai virasto, jolle soitat, vastaa tavallisella puhelimellaan eikä tarvitse mitään sovellusta.

Tehty ulkomailla asuville, opiskeleville, työskenteleville ja matkustaville:
- Soita pankkisi asiakaspalveluun ulkomailta, myös Yhdysvaltojen maksuttomiin 1-800-, 888- ja 877-numeroihin, joihin useimmat puhelimet eivät pääse maan ulkopuolelta
- Soita virastoihin kotimaassa: Verohallinto, passiasiat, Kela, eläke- ja opintolainapalvelut
- Soita perheesi lankapuhelimeen tai matkapuhelimeen kotona
- Löydä oikea numero pankkien, virastojen ja toimistojen hakemistosta ja soita yhdellä napautuksella
- Valitse numero Yhteystiedoistasi

Maksat vain puhumastasi ajasta. Osta puheaikaa sovelluksessa; se ei vanhene koskaan, eikä tilausta ole. Jokaisen numeron minuuttihinta näkyy ennen kuin puhelin soi, ja puhelu, johon kukaan ei vastaa, ei maksa mitään.

Ei sopimusta, ei SIM-korttia eikä omaa puhelinnumeroa. Saldosi ja puhelusi säilyvät InternationalCall.co-tililläsi, joka toimii myös osoitteessa internationalcall.co millä tahansa selaimella.

InternationalCall ei voi soittaa hätänumeroihin (112, 911). Pidä hätätilanteita varten aina mukana tavallinen puhelin."""

FR_CA_DESCRIPTION = """Appelez chez vous de n'importe où dans le monde : le fixe de votre famille, votre banque ou votre caisse, un bureau du gouvernement ou un numéro sans frais 1-800 du Canada ou des États-Unis, depuis votre iPhone par Wi-Fi ou données cellulaires.

InternationalCall fait de vrais appels vers les cellulaires et les fixes de plus de 200 pays. La personne ou le bureau que vous appelez répond sur son téléphone habituel et n'a besoin d'aucune application.

Pensé pour ceux qui vivent, étudient, travaillent, voyagent ou passent l'hiver à l'étranger :
- Appelez le service à la clientèle de votre banque de l'étranger, y compris les numéros sans frais 1-800, 888 et 877 du Canada et des États-Unis, que la plupart des téléphones ne peuvent pas joindre hors de l'Amérique du Nord
- Appelez les bureaux du pays : l'ARC et Revenu Québec, Service Canada pour la pension, l'assurance-emploi ou le passeport, l'aide financière aux études
- Appelez le fixe ou le cellulaire de votre famille
- Trouvez le bon numéro dans l'annuaire des banques, organismes et bureaux, puis appelez d'un toucher
- Choisissez un numéro dans vos Contacts

Avant d’acheter, vérifiez le montant du crédit en dollars américains et le prix facturé par l’App Store. Votre crédit n’expire jamais et il n’y a pas d’abonnement. Le tarif à la minute est indiqué avant chaque appel. Les appels sans réponse ne coûtent rien.

Sans contrat, sans carte SIM, sans numéro à vous. Votre crédit et vos appels restent dans votre compte InternationalCall.co, qui fonctionne aussi sur internationalcall.co dans n'importe quel navigateur.

InternationalCall ne peut pas appeler les numéros d'urgence (911, 112). Gardez toujours un téléphone ordinaire pour les urgences."""

DE_DE_DESCRIPTION = """Rufen Sie von überall auf der Welt zu Hause an: das Festnetz Ihrer Familie, Ihre Bank, eine Behörde oder eine gebührenfreie 1-800-Nummer in den USA, von Ihrem iPhone über WLAN oder mobile Daten.

InternationalCall führt echte Telefonate zu Handys und Festnetzanschlüssen in mehr als 200 Ländern. Die Person oder Stelle, die Sie anrufen, nimmt an ihrem normalen Telefon ab und braucht keine App.

Gemacht für alle, die im Ausland leben, studieren, arbeiten oder reisen:
- Rufen Sie den Kundenservice Ihrer Bank aus dem Ausland an, auch gebührenfreie 1-800-, 888- und 877-Nummern in den USA, die die meisten Telefone von außerhalb des Landes nicht erreichen
- Rufen Sie Ämter in der Heimat an: Finanzamt, Bürgeramt, Rentenversicherung und BAföG-Amt
- Rufen Sie das Festnetz oder Handy Ihrer Familie zu Hause an
- Finden Sie die richtige Nummer im Verzeichnis von Banken, Behörden und Ämtern und rufen Sie sie mit einem Tippen an
- Wählen Sie eine Nummer aus Ihren Kontakten

Vor dem Kauf sehen Sie das Guthaben in US-Dollar und den Preis im App Store. Es gibt kein Abo und das Guthaben verfällt nie. Der Minutenpreis wird vor dem Anruf angezeigt. Wenn niemand abnimmt, zahlen Sie nichts.

Kein Vertrag, keine SIM-Karte und keine eigene Rufnummer nötig. Ihr Guthaben und Ihre Anrufe liegen in Ihrem InternationalCall.co-Konto, das auch auf internationalcall.co in jedem Browser funktioniert.

InternationalCall kann keine Notrufnummern anrufen (112, 110, 911). Halten Sie für Notfälle immer ein normales Telefon bereit."""

EL_DESCRIPTION = """Πάρτε τηλέφωνο στο σπίτι από οπουδήποτε στον κόσμο: στο σταθερό της οικογένειάς σας, στην τράπεζά σας, σε μια δημόσια υπηρεσία ή σε έναν αμερικανικό αριθμό χωρίς χρέωση 1-800, από το iPhone σας μέσω Wi-Fi ή δεδομένων κινητής.

Το InternationalCall κάνει πραγματικές τηλεφωνικές κλήσεις σε κινητά και σταθερά σε περισσότερες από 200 χώρες. Το άτομο ή η υπηρεσία που καλείτε απαντά από το κανονικό του τηλέφωνο και δεν χρειάζεται καμία εφαρμογή.

Για όσους ζουν, σπουδάζουν, εργάζονται ή ταξιδεύουν στο εξωτερικό:
- Καλέστε την εξυπηρέτηση πελατών της τράπεζάς σας από το εξωτερικό, ακόμη και τους αμερικανικούς αριθμούς χωρίς χρέωση 1-800, 888 και 877, που τα περισσότερα τηλέφωνα δεν μπορούν να καλέσουν εκτός της χώρας
- Καλέστε υπηρεσίες στην πατρίδα: την εφορία, το γραφείο διαβατηρίων, τον e-ΕΦΚΑ για τη σύνταξη
- Καλέστε το σταθερό ή το κινητό της οικογένειάς σας
- Βρείτε τον σωστό αριθμό στον κατάλογο τραπεζών, υπηρεσιών και γραφείων και καλέστε με ένα πάτημα
- Επιλέξτε έναν αριθμό από τις Επαφές σας

Πληρώνετε μόνο όσο μιλάτε. Αγοράζετε υπόλοιπο μέσα στην εφαρμογή. Δεν λήγει ποτέ και δεν υπάρχει συνδρομή. Η τιμή ανά λεπτό κάθε αριθμού φαίνεται πριν χτυπήσει, και μια κλήση που δεν απαντά κανείς δεν κοστίζει τίποτα.

Χωρίς συμβόλαιο, χωρίς κάρτα SIM και χωρίς δικό σας αριθμό. Το υπόλοιπο και οι κλήσεις σας βρίσκονται στον λογαριασμό σας στο InternationalCall.co, που λειτουργεί και στο internationalcall.co από οποιοδήποτε πρόγραμμα περιήγησης.

Το InternationalCall δεν μπορεί να καλέσει αριθμούς έκτακτης ανάγκης (112, 100, 911). Έχετε πάντα ένα κανονικό τηλέφωνο για επείγουσες περιπτώσεις."""

GU_IN_DESCRIPTION = """દુનિયામાં ક્યાંયથી પણ ઘરે કૉલ કરો: પરિવારનો લેન્ડલાઇન, તમારી બેંક, કોઈ સરકારી કચેરી કે અમેરિકાનો ટોલ-ફ્રી 1-800 નંબર, તમારા iPhoneથી Wi-Fi કે મોબાઇલ ડેટા દ્વારા.

InternationalCall 200થી વધુ દેશોના મોબાઇલ અને લેન્ડલાઇન નંબર પર સાચા ફોન કૉલ કરે છે. તમે જે વ્યક્તિ કે કચેરીને કૉલ કરો તે પોતાના સામાન્ય ફોન પર જ ઉપાડે છે; તેમને કોઈ ઍપની જરૂર નથી.

વિદેશમાં રહેતા, ભણતા, કામ કરતા કે ફરવા ગયેલા લોકો માટે:
- વિદેશથી તમારી બેંકના કસ્ટમર કેરને કૉલ કરો, અમેરિકાના ટોલ-ફ્રી 1-800, 888 અને 877 નંબર પર પણ, જ્યાં ઉત્તર અમેરિકાની બહારથી મોટાભાગના ફોન પહોંચી શકતા નથી
- વતનની કચેરીઓને કૉલ કરો: આવકવેરા વિભાગ, પાસપોર્ટ સેવા, પેન્શન અને પીએફ ઓફિસ
- પરિવારના લેન્ડલાઇન કે મોબાઇલ પર કૉલ કરો
- બેંકો, સરકારી વિભાગો અને કચેરીઓની ડિરેક્ટરીમાં સાચો નંબર શોધો અને એક ટૅપમાં કૉલ કરો
- તમારા સંપર્કોમાંથી નંબર પસંદ કરો

જેટલી વાત, એટલું જ ચૂકવો. કૉલિંગ ક્રેડિટ ઍપમાં જ ખરીદો; તેની મુદત ક્યારેય પૂરી થતી નથી અને કોઈ સબ્સ્ક્રિપ્શન નથી. દરેક નંબરનો પ્રતિ મિનિટ દર રિંગ વાગે તે પહેલાં દેખાય છે, અને કોઈ ન ઉપાડે તે કૉલનો કોઈ ખર્ચ નથી.

કોઈ કરાર નહીં, સિમ કાર્ડ નહીં, પોતાના ફોન નંબરની પણ જરૂર નહીં. તમારું ક્રેડિટ અને કૉલ તમારા InternationalCall.co એકાઉન્ટમાં રહે છે, જે કોઈ પણ બ્રાઉઝરમાં internationalcall.co પર પણ ચાલે છે.

InternationalCall ઇમરજન્સી નંબર (112, 911) પર કૉલ કરી શકતું નથી. ઇમરજન્સી માટે હંમેશા એક સામાન્ય ફોન સાથે રાખો."""

HE_DESCRIPTION = """מתקשרים הביתה מכל מקום בעולם: לטלפון הקווי של המשפחה, לבנק, למשרד ממשלתי או למספר חיוג חינם אמריקאי 1-800, מה-iPhone דרך Wi-Fi או גלישה סלולרית.

InternationalCall מבצע שיחות טלפון אמיתיות לניידים ולקווים נייחים ביותר מ-200 מדינות. האדם או המשרד שאליו מתקשרים עונה בטלפון הרגיל שלו ולא צריך שום אפליקציה.

בשביל מי שגר, לומד, עובד או מטייל בחו"ל:
- מתקשרים לשירות הלקוחות של הבנק מחו"ל, כולל מספרי חיוג חינם אמריקאיים 1-800, 888 ו-877, שרוב הטלפונים לא מגיעים אליהם מחוץ למדינה
- מתקשרים למשרדים בארץ: מס הכנסה, רשות האוכלוסין וההגירה, ביטוח לאומי וקרן הפנסיה, קופת החולים
- מתקשרים לטלפון הקווי או לנייד של המשפחה
- מוצאים את המספר הנכון במדריך הבנקים, הרשויות והמשרדים, ומתקשרים בנגיעה אחת
- בוחרים מספר מאנשי הקשר

משלמים רק על מה שמדברים. קונים קרדיט לשיחות באפליקציה; הוא לא פג אף פעם ואין מנוי. המחיר לדקה של כל מספר מופיע לפני שהטלפון מצלצל, ושיחה שאף אחד לא ענה עליה לא עולה כלום.

בלי חוזה, בלי כרטיס SIM ובלי מספר טלפון משלכם. הקרדיט והשיחות שלכם שמורים בחשבון InternationalCall.co שלכם, שעובד גם ב-internationalcall.co בכל דפדפן.

InternationalCall לא יכול לחייג למספרי חירום (100, 101, 112, 911). תמיד החזיקו טלפון רגיל למקרי חירום."""

HI_DESCRIPTION = """दुनिया में कहीं से भी घर कॉल करें: परिवार का लैंडलाइन, आपका बैंक, कोई सरकारी दफ़्तर या अमेरिका का टोल-फ़्री 1-800 नंबर, अपने iPhone से Wi-Fi या मोबाइल डेटा पर।

InternationalCall 200 से ज़्यादा देशों के मोबाइल और लैंडलाइन नंबरों पर असली फ़ोन कॉल करता है। जिस व्यक्ति या दफ़्तर को आप कॉल करते हैं, वह अपने सामान्य फ़ोन पर ही कॉल उठाता है, उसे किसी ऐप की ज़रूरत नहीं।

विदेश में रहने, पढ़ने, काम करने या घूमने वालों के लिए:
- विदेश से अपने बैंक के कस्टमर केयर पर कॉल करें, अमेरिका के टोल-फ़्री 1-800, 888 और 877 नंबरों पर भी, जिन तक उत्तर अमेरिका के बाहर से ज़्यादातर फ़ोन नहीं पहुँच पाते
- भारत के दफ़्तरों को कॉल करें: आयकर विभाग, पासपोर्ट सेवा, पेंशन और पीएफ़ दफ़्तर, एजुकेशन लोन
- परिवार के लैंडलाइन या मोबाइल पर कॉल करें
- बैंकों, सरकारी विभागों और दफ़्तरों की डायरेक्टरी में सही नंबर ढूँढें और एक टैप में कॉल करें
- अपने संपर्कों से नंबर चुनें

जितनी बात, उतना भुगतान। कॉलिंग क्रेडिट ऐप में ही खरीदें; यह कभी एक्सपायर नहीं होता और कोई सब्सक्रिप्शन नहीं। हर नंबर का प्रति मिनट रेट घंटी बजने से पहले दिखता है, और जो कॉल कोई न उठाए, उसका कोई पैसा नहीं लगता।

न कॉन्ट्रैक्ट, न SIM कार्ड, न अपना फ़ोन नंबर चाहिए। आपका क्रेडिट और कॉल आपके InternationalCall.co खाते में रहते हैं, जो किसी भी ब्राउज़र में internationalcall.co पर भी चलता है।

InternationalCall इमरजेंसी नंबरों (112, 911) पर कॉल नहीं कर सकता। इमरजेंसी के लिए हमेशा एक सामान्य फ़ोन साथ रखें।"""

HU_DESCRIPTION = """Telefonálj haza a világ bármely pontjáról: a családod vezetékes telefonjára, a bankodba, egy hivatalba vagy egy amerikai ingyenes 1-800-as számra, az iPhone-odról Wi-Fi-n vagy mobilneten.

Az InternationalCall valódi telefonhívásokat indít mobil- és vezetékes számokra több mint 200 országban. Akit vagy amelyik hivatalt hívod, a saját megszokott telefonján veszi fel, és nem kell hozzá semmilyen alkalmazás.

Azoknak, akik külföldön élnek, tanulnak, dolgoznak vagy utaznak:
- Hívd a bankod ügyfélszolgálatát külföldről, az amerikai ingyenes 1-800-as, 888-as és 877-es számokat is, amelyeket a legtöbb telefon az országon kívülről nem ér el
- Hívd az otthoni hivatalokat: a NAV-ot, a kormányablakot útlevél ügyben, a nyugdíjfolyósítót, a Diákhitelt
- Hívd a családod vezetékes vagy mobilszámát
- Keresd meg a megfelelő számot a bankok, hivatalok és intézmények jegyzékében, és hívd egyetlen koppintással
- Válassz számot a Kontaktjaid közül

Csak azért fizetsz, amennyit beszélsz. Egyenleget az alkalmazásban veszel; soha nem jár le, és nincs előfizetés. Minden szám percdíja látszik, mielőtt kicsengne, és a meg nem válaszolt hívás semmibe sem kerül.

Nincs szerződés, nem kell SIM-kártya és saját telefonszám sem. Az egyenleged és a hívásaid az InternationalCall.co-fiókodban vannak, amely bármely böngészőben az internationalcall.co oldalon is működik.

Az InternationalCall nem tud segélyhívó számokat hívni (112, 911). Vészhelyzetekre mindig legyen kéznél egy hagyományos telefon."""

ID_DESCRIPTION = """Telepon ke rumah dari mana saja di dunia: telepon rumah keluarga Anda, bank Anda, kantor pemerintah, atau nomor bebas pulsa 1-800 Amerika Serikat, dari iPhone Anda lewat Wi-Fi atau data seluler.

InternationalCall melakukan panggilan telepon sungguhan ke ponsel dan telepon rumah di lebih dari 200 negara. Orang atau kantor yang Anda hubungi menjawab di telepon biasanya dan tidak perlu aplikasi apa pun.

Dibuat untuk Anda yang tinggal, kuliah, bekerja, atau bepergian di luar negeri:
- Hubungi layanan pelanggan bank Anda dari luar negeri, termasuk nomor bebas pulsa 1-800, 888, dan 877 Amerika Serikat yang tidak bisa dijangkau sebagian besar telepon dari luar Amerika Utara
- Hubungi kantor di tanah air: kantor pajak, imigrasi dan paspor, BPJS dan dana pensiun
- Hubungi telepon rumah atau ponsel keluarga Anda
- Temukan nomor yang tepat di direktori bank, instansi, dan kantor, lalu telepon dengan satu ketukan
- Pilih nomor dari Kontak Anda

Bayar hanya untuk waktu bicara. Beli saldo telepon di aplikasi; saldo tidak pernah kedaluwarsa dan tanpa langganan. Tarif per menit setiap nomor tampil sebelum berdering, dan panggilan yang tidak dijawab tidak dikenai biaya.

Tanpa kontrak, tanpa kartu SIM, dan tanpa nomor telepon sendiri. Saldo dan riwayat panggilan Anda tersimpan di akun InternationalCall.co Anda, yang juga bisa dipakai di internationalcall.co lewat browser apa pun.

InternationalCall tidak bisa menelepon nomor darurat (112, 110, 911). Selalu siapkan telepon biasa untuk keadaan darurat."""

IT_DESCRIPTION = """Chiama casa da qualsiasi parte del mondo: il fisso della tua famiglia, la tua banca, un ufficio pubblico o un numero verde 1-800 degli Stati Uniti, dal tuo iPhone con il Wi-Fi o i dati mobili.

InternationalCall fa vere telefonate verso cellulari e fissi in oltre 200 paesi. La persona o l'ufficio che chiami risponde dal suo solito telefono e non ha bisogno di nessuna app.

Pensata per chi vive, studia, lavora o viaggia all'estero:
- Chiama il servizio clienti della tua banca dall'estero, anche i numeri verdi 1-800, 888 e 877 degli Stati Uniti, che dalla maggior parte dei telefoni non si raggiungono da fuori del paese
- Chiama gli uffici di casa: l'Agenzia delle Entrate, il Comune e l'anagrafe, l'INPS per la pensione
- Chiama il fisso o il cellulare della tua famiglia
- Trova il numero giusto nella rubrica di banche, enti e uffici e chiamalo con un tocco
- Scegli un numero dai tuoi Contatti

Paghi solo quello che parli. Compra credito nell'app; non scade mai e non c'è nessun abbonamento. Il prezzo al minuto di ogni numero si vede prima che squilli, e una chiamata senza risposta non costa nulla.

Nessun contratto, nessuna SIM e nessun numero tuo. Il tuo credito e le tue chiamate restano sul tuo account InternationalCall.co, che funziona anche su internationalcall.co da qualsiasi browser.

InternationalCall non può chiamare i numeri di emergenza (112, 911). Tieni sempre a portata di mano un telefono normale per le emergenze."""

JA_DESCRIPTION = """世界のどこからでも実家に電話できます。家族の固定電話、銀行、役所、アメリカのフリーダイヤル（1-800番号）にも、iPhoneからWi-Fiやモバイルデータでかけられます。

InternationalCallは、200以上の国と地域の携帯電話と固定電話に本物の電話をかけます。かけた相手や窓口はいつもの電話で受けるだけで、アプリは必要ありません。

海外で暮らす方、留学中の方、海外で働く方、旅行中の方のために：
- 海外から銀行のカスタマーサービスに電話。北米の外からはほとんどの電話でかけられない、アメリカのフリーダイヤル（1-800、888、877）にもつながります
- 日本の役所に電話：税務署、パスポートや出入国の窓口、年金事務所、奨学金の窓口
- 家族の固定電話や携帯電話に電話
- 銀行、官公庁、窓口の電話番号一覧から正しい番号を見つけて、ワンタップで発信
- 連絡先から番号を選択

話した分だけのお支払い。通話クレジットはアプリ内で購入できます。有効期限はなく、サブスクリプションもありません。番号ごとの1分あたりの料金は呼び出し前に表示され、誰も出なかった通話は無料です。

契約もSIMカードも、ご自身の電話番号も不要です。クレジットと通話履歴はInternationalCall.coのアカウントに保存され、このアカウントはどのブラウザでもinternationalcall.coで使えます。

InternationalCallは緊急通報番号（110、119、112、911）には発信できません。緊急時のために、必ず通常の電話もお持ちください。"""

KN_IN_DESCRIPTION = """ಜಗತ್ತಿನ ಎಲ್ಲಿಂದಲಾದರೂ ಮನೆಗೆ ಕರೆ ಮಾಡಿ: ಕುಟುಂಬದ ಲ್ಯಾಂಡ್‌ಲೈನ್, ನಿಮ್ಮ ಬ್ಯಾಂಕ್, ಯಾವುದೇ ಸರ್ಕಾರಿ ಕಚೇರಿ ಅಥವಾ ಅಮೆರಿಕದ ಟೋಲ್-ಫ್ರೀ 1-800 ನಂಬರ್, ನಿಮ್ಮ iPhone ನಿಂದ Wi-Fi ಅಥವಾ ಮೊಬೈಲ್ ಡೇಟಾ ಮೂಲಕ.

InternationalCall 200ಕ್ಕೂ ಹೆಚ್ಚು ದೇಶಗಳ ಮೊಬೈಲ್ ಮತ್ತು ಲ್ಯಾಂಡ್‌ಲೈನ್ ನಂಬರ್‌ಗಳಿಗೆ ನಿಜವಾದ ಫೋನ್ ಕರೆಗಳನ್ನು ಮಾಡುತ್ತದೆ. ನೀವು ಕರೆ ಮಾಡುವ ವ್ಯಕ್ತಿ ಅಥವಾ ಕಚೇರಿ ತಮ್ಮ ಸಾಮಾನ್ಯ ಫೋನ್‌ನಲ್ಲೇ ಉತ್ತರಿಸುತ್ತಾರೆ; ಅವರಿಗೆ ಯಾವುದೇ ಆ್ಯಪ್ ಬೇಕಿಲ್ಲ.

ವಿದೇಶದಲ್ಲಿ ವಾಸಿಸುವ, ಓದುವ, ಕೆಲಸ ಮಾಡುವ ಅಥವಾ ಪ್ರಯಾಣಿಸುವವರಿಗಾಗಿ:
- ವಿದೇಶದಿಂದ ನಿಮ್ಮ ಬ್ಯಾಂಕ್‌ನ ಗ್ರಾಹಕ ಸೇವೆಗೆ ಕರೆ ಮಾಡಿ, ಉತ್ತರ ಅಮೆರಿಕದ ಹೊರಗಿನಿಂದ ಹೆಚ್ಚಿನ ಫೋನ್‌ಗಳು ತಲುಪಲಾಗದ ಅಮೆರಿಕದ ಟೋಲ್-ಫ್ರೀ 1-800, 888 ಮತ್ತು 877 ನಂಬರ್‌ಗಳಿಗೂ
- ಊರಿನ ಕಚೇರಿಗಳಿಗೆ ಕರೆ ಮಾಡಿ: ಆದಾಯ ತೆರಿಗೆ ಇಲಾಖೆ, ಪಾಸ್‌ಪೋರ್ಟ್ ಸೇವೆ, ಪಿಂಚಣಿ ಮತ್ತು ಪಿಎಫ್ ಕಚೇರಿ
- ಕುಟುಂಬದ ಲ್ಯಾಂಡ್‌ಲೈನ್ ಅಥವಾ ಮೊಬೈಲ್‌ಗೆ ಕರೆ ಮಾಡಿ
- ಬ್ಯಾಂಕ್‌ಗಳು, ಸರ್ಕಾರಿ ಇಲಾಖೆಗಳು ಮತ್ತು ಕಚೇರಿಗಳ ಡೈರೆಕ್ಟರಿಯಲ್ಲಿ ಸರಿಯಾದ ನಂಬರ್ ಹುಡುಕಿ, ಒಂದೇ ಟ್ಯಾಪ್‌ನಲ್ಲಿ ಕರೆ ಮಾಡಿ
- ನಿಮ್ಮ ಸಂಪರ್ಕಗಳಿಂದ ನಂಬರ್ ಆಯ್ಕೆ ಮಾಡಿ

ಮಾತನಾಡಿದಷ್ಟಕ್ಕೆ ಮಾತ್ರ ಪಾವತಿ. ಕರೆ ಕ್ರೆಡಿಟ್ ಅನ್ನು ಆ್ಯಪ್‌ನಲ್ಲೇ ಖರೀದಿಸಿ; ಅದು ಎಂದಿಗೂ ಅವಧಿ ಮೀರುವುದಿಲ್ಲ, ಚಂದಾದಾರಿಕೆ ಇಲ್ಲ. ಪ್ರತಿ ನಂಬರ್‌ನ ನಿಮಿಷದ ದರ ರಿಂಗ್ ಆಗುವ ಮೊದಲೇ ಕಾಣುತ್ತದೆ, ಯಾರೂ ಎತ್ತದ ಕರೆಗೆ ಶುಲ್ಕವಿಲ್ಲ.

ಒಪ್ಪಂದ ಇಲ್ಲ, SIM ಕಾರ್ಡ್ ಇಲ್ಲ, ಸ್ವಂತ ಫೋನ್ ನಂಬರ್ ಕೂಡ ಬೇಕಿಲ್ಲ. ನಿಮ್ಮ ಕ್ರೆಡಿಟ್ ಮತ್ತು ಕರೆಗಳು ನಿಮ್ಮ InternationalCall.co ಖಾತೆಯಲ್ಲಿರುತ್ತವೆ; ಆ ಖಾತೆ ಯಾವುದೇ ಬ್ರೌಸರ್‌ನಲ್ಲಿ internationalcall.co ನಲ್ಲೂ ಕೆಲಸ ಮಾಡುತ್ತದೆ.

InternationalCall ತುರ್ತು ನಂಬರ್‌ಗಳಿಗೆ (112, 911) ಕರೆ ಮಾಡಲಾಗುವುದಿಲ್ಲ. ತುರ್ತು ಸಂದರ್ಭಗಳಿಗಾಗಿ ಯಾವಾಗಲೂ ಒಂದು ಸಾಮಾನ್ಯ ಫೋನ್ ಇಟ್ಟುಕೊಳ್ಳಿ."""

KO_DESCRIPTION = """세계 어디서나 집에 전화하세요. 가족의 집 전화, 은행, 관공서, 미국의 1-800 수신자 부담 번호까지 iPhone에서 Wi-Fi나 모바일 데이터로 걸 수 있습니다.

InternationalCall은 200개가 넘는 나라의 휴대폰과 유선전화로 진짜 전화를 겁니다. 전화를 받는 사람이나 기관은 평소 쓰는 전화로 받으면 되고, 앱이 필요 없습니다.

해외에서 생활하거나 유학, 근무, 여행 중인 분들을 위해 만들었습니다:
- 해외에서 은행 고객센터에 전화하세요. 북미 밖에서는 대부분의 전화로 걸 수 없는 미국 수신자 부담 번호 1-800, 888, 877도 연결됩니다
- 한국의 관공서에 전화하세요: 세무서, 여권·출입국 민원, 국민연금, 학자금 대출 상담
- 가족의 집 전화나 휴대폰으로 전화하세요
- 은행, 관공서, 기관 전화번호 목록에서 맞는 번호를 찾아 한 번 탭으로 전화하세요
- 연락처에서 번호를 고르세요

통화한 만큼만 내세요. 통화 크레딧은 앱 안에서 구입할 수 있고, 유효기간이 없으며 구독도 없습니다. 번호마다 분당 요금이 벨이 울리기 전에 표시되고, 아무도 받지 않은 전화는 요금이 없습니다.

약정도, SIM 카드도, 내 전화번호도 필요 없습니다. 크레딧과 통화 기록은 InternationalCall.co 계정에 저장되며, 이 계정은 어떤 브라우저에서든 internationalcall.co에서도 쓸 수 있습니다.

InternationalCall은 긴급 전화(112, 119, 911)를 걸 수 없습니다. 긴급 상황에 대비해 항상 일반 전화를 갖고 계세요."""

MS_DESCRIPTION = """Telefon ke rumah dari mana-mana sahaja di dunia: talian tetap keluarga anda, bank anda, pejabat kerajaan atau nombor bebas tol 1-800 Amerika Syarikat, dari iPhone anda melalui Wi-Fi atau data mudah alih.

InternationalCall membuat panggilan telefon sebenar ke telefon bimbit dan talian tetap di lebih 200 negara. Orang atau pejabat yang anda hubungi menjawab di telefon biasa mereka dan tidak memerlukan sebarang aplikasi.

Dibina untuk mereka yang tinggal, belajar, bekerja atau melancong di luar negara:
- Hubungi khidmat pelanggan bank anda dari luar negara, termasuk nombor bebas tol 1-800, 888 dan 877 Amerika Syarikat yang tidak dapat dihubungi oleh kebanyakan telefon dari luar Amerika Utara
- Hubungi pejabat di tanah air: LHDN, imigresen dan pasport, KWSP dan PERKESO, PTPTN
- Hubungi talian tetap atau telefon bimbit keluarga anda
- Cari nombor yang betul dalam direktori bank, agensi dan pejabat, kemudian hubungi dengan satu ketikan
- Pilih nombor daripada Kenalan anda

Bayar hanya untuk masa bercakap. Beli kredit panggilan dalam aplikasi; kredit tidak pernah luput dan tiada langganan. Harga seminit bagi setiap nombor dipaparkan sebelum ia berdering, dan panggilan yang tidak dijawab tidak dikenakan bayaran.

Tanpa kontrak, tanpa kad SIM dan tanpa nombor telefon sendiri. Kredit dan panggilan anda disimpan dalam akaun InternationalCall.co anda, yang juga boleh digunakan di internationalcall.co dalam mana-mana pelayar.

InternationalCall tidak boleh membuat panggilan ke nombor kecemasan (999, 112, 911). Sentiasa sediakan telefon biasa untuk kecemasan."""

ML_IN_DESCRIPTION = """ലോകത്ത് എവിടെനിന്നും നാട്ടിലേക്ക് വിളിക്കാം: വീട്ടിലെ ലാൻഡ്‌ലൈൻ, നിങ്ങളുടെ ബാങ്ക്, ഒരു സർക്കാർ ഓഫീസ്, അല്ലെങ്കിൽ അമേരിക്കയിലെ ടോൾ ഫ്രീ 1-800 നമ്പർ, നിങ്ങളുടെ iPhone-ൽ നിന്ന് Wi-Fi അല്ലെങ്കിൽ മൊബൈൽ ഡാറ്റ വഴി.

InternationalCall 200-ലധികം രാജ്യങ്ങളിലെ മൊബൈൽ, ലാൻഡ്‌ലൈൻ നമ്പറുകളിലേക്ക് യഥാർത്ഥ ഫോൺ കോളുകൾ ചെയ്യുന്നു. നിങ്ങൾ വിളിക്കുന്ന ആളോ ഓഫീസോ സാധാരണ ഫോണിൽ തന്നെ എടുക്കും; അവർക്ക് ഒരു ആപ്പും വേണ്ട.

വിദേശത്ത് താമസിക്കുന്നവർക്കും പഠിക്കുന്നവർക്കും ജോലി ചെയ്യുന്നവർക്കും യാത്ര ചെയ്യുന്നവർക്കും വേണ്ടി:
- വിദേശത്തുനിന്ന് നിങ്ങളുടെ ബാങ്കിന്റെ കസ്റ്റമർ കെയറിലേക്ക് വിളിക്കാം, വടക്കേ അമേരിക്കയ്ക്ക് പുറത്തുനിന്ന് മിക്ക ഫോണുകൾക്കും എത്താനാകാത്ത അമേരിക്കയിലെ ടോൾ ഫ്രീ 1-800, 888, 877 നമ്പറുകളിലേക്കും
- നാട്ടിലെ ഓഫീസുകളിലേക്ക് വിളിക്കാം: ആദായനികുതി വകുപ്പ്, പാസ്‌പോർട്ട് സേവ, പെൻഷൻ, പിഎഫ് ഓഫീസ്
- വീട്ടുകാരുടെ ലാൻഡ്‌ലൈനിലേക്കോ മൊബൈലിലേക്കോ വിളിക്കാം
- ബാങ്കുകൾ, സർക്കാർ വകുപ്പുകൾ, ഓഫീസുകൾ എന്നിവയുടെ ഡയറക്ടറിയിൽ ശരിയായ നമ്പർ കണ്ടെത്തി ഒറ്റ ടാപ്പിൽ വിളിക്കാം
- നിങ്ങളുടെ കോൺടാക്റ്റുകളിൽ നിന്ന് നമ്പർ തിരഞ്ഞെടുക്കാം

സംസാരിക്കുന്നതിന് മാത്രം പണം. കോളിംഗ് ക്രെഡിറ്റ് ആപ്പിൽ തന്നെ വാങ്ങാം; അതിന് കാലാവധി തീരില്ല, സബ്സ്ക്രിപ്ഷനുമില്ല. ഓരോ നമ്പറിന്റെയും മിനിറ്റ് നിരക്ക് റിംഗ് ചെയ്യുന്നതിന് മുമ്പേ കാണാം, ആരും എടുക്കാത്ത കോളിന് ഒന്നും ഈടാക്കില്ല.

കരാറില്ല, SIM കാർഡില്ല, സ്വന്തം ഫോൺ നമ്പറും വേണ്ട. നിങ്ങളുടെ ക്രെഡിറ്റും കോളുകളും നിങ്ങളുടെ InternationalCall.co അക്കൗണ്ടിലാണ്; ആ അക്കൗണ്ട് ഏത് ബ്രൗസറിലും internationalcall.co-ലും പ്രവർത്തിക്കും.

InternationalCall-ന് എമർജൻസി നമ്പറുകളിലേക്ക് (112, 911) വിളിക്കാനാകില്ല. അടിയന്തര ആവശ്യങ്ങൾക്കായി എപ്പോഴും ഒരു സാധാരണ ഫോൺ കരുതുക."""

MR_IN_DESCRIPTION = """जगात कुठूनही घरी कॉल करा: कुटुंबाचा लँडलाइन, तुमची बँक, एखादे सरकारी कार्यालय किंवा अमेरिकेचा टोल-फ्री 1-800 नंबर, तुमच्या iPhone वरून Wi-Fi किंवा मोबाइल डेटाद्वारे.

InternationalCall 200 पेक्षा जास्त देशांतील मोबाइल आणि लँडलाइन नंबरवर खरे फोन कॉल करते. तुम्ही ज्या व्यक्तीला किंवा कार्यालयाला कॉल करता ते त्यांच्या नेहमीच्या फोनवरच उचलतात; त्यांना कोणत्याही ॲपची गरज नाही.

परदेशात राहणाऱ्या, शिकणाऱ्या, नोकरी करणाऱ्या किंवा प्रवास करणाऱ्यांसाठी:
- परदेशातून तुमच्या बँकेच्या कस्टमर केअरला कॉल करा, अमेरिकेच्या टोल-फ्री 1-800, 888 आणि 877 नंबरवरही, जिथे उत्तर अमेरिकेबाहेरून बहुतेक फोन पोहोचू शकत नाहीत
- भारतातील कार्यालयांना कॉल करा: आयकर विभाग, पासपोर्ट सेवा, पेन्शन आणि पीएफ कार्यालय
- कुटुंबाच्या लँडलाइन किंवा मोबाइलवर कॉल करा
- बँका, सरकारी विभाग आणि कार्यालयांच्या निर्देशिकेत योग्य नंबर शोधा आणि एका टॅपमध्ये कॉल करा
- तुमच्या संपर्कांमधून नंबर निवडा

जितके बोलाल, तितकेच पैसे. कॉलिंग क्रेडिट ॲपमध्येच खरेदी करा; त्याची मुदत कधीच संपत नाही आणि कोणतेही सबस्क्रिप्शन नाही. प्रत्येक नंबरचा प्रति मिनिट दर रिंग वाजण्याआधीच दिसतो, आणि कोणी न उचललेल्या कॉलचे काहीही पैसे लागत नाहीत.

करार नाही, सिम कार्ड नाही, स्वतःचा फोन नंबरही लागत नाही. तुमचे क्रेडिट आणि कॉल तुमच्या InternationalCall.co खात्यात राहतात, जे कोणत्याही ब्राउझरमध्ये internationalcall.co वरही चालते.

InternationalCall आपत्कालीन नंबरवर (112, 911) कॉल करू शकत नाही. आपत्कालीन परिस्थितीसाठी नेहमी एक साधा फोन जवळ ठेवा."""

NO_DESCRIPTION = """Ring hjem fra hele verden: til familiens fasttelefon, banken din, et offentlig kontor eller et amerikansk gratisnummer på 1-800, fra iPhonen din via wifi eller mobildata.

InternationalCall setter opp ekte telefonsamtaler til mobiler og fasttelefoner i over 200 land. Personen eller kontoret du ringer, svarer på sin vanlige telefon og trenger ingen app.

Laget for deg som bor, studerer, jobber eller reiser i utlandet:
- Ring kundeservice i banken din fra utlandet, også amerikanske gratisnumre på 1-800, 888 og 877, som de fleste telefoner ikke når fra utenfor landet
- Ring kontorer hjemme: Skatteetaten, politiet for pass, NAV og pensjon, Lånekassen
- Ring familiens fasttelefon eller mobil hjemme
- Finn riktig nummer i katalogen over banker, etater og kontorer, og ring med ett trykk
- Velg et nummer fra Kontakter

Betal bare for det du snakker. Kjøp ringekreditt i appen; den utløper aldri, og det er ikke noe abonnement. Minuttprisen for hvert nummer vises før det ringer, og en samtale ingen svarer på, koster ingenting.

Ingen kontrakt, uten SIM-kort og uten eget telefonnummer. Kreditten og samtalene dine ligger på InternationalCall.co-kontoen din, som også fungerer på internationalcall.co i hvilken som helst nettleser.

InternationalCall kan ikke ringe nødnumre (112, 113, 911). Ha alltid en vanlig telefon for nødsituasjoner."""

OR_IN_DESCRIPTION = """ଦୁନିଆର ଯେକୌଣସି ସ୍ଥାନରୁ ଘରକୁ କଲ୍ କରନ୍ତୁ: ପରିବାରର ଲ୍ୟାଣ୍ଡଲାଇନ୍, ଆପଣଙ୍କ ବ୍ୟାଙ୍କ, କୌଣସି ସରକାରୀ ଅଫିସ୍ କିମ୍ବା ଆମେରିକାର ଟୋଲ୍-ଫ୍ରି 1-800 ନମ୍ବର, ଆପଣଙ୍କ iPhoneରୁ Wi-Fi କିମ୍ବା ମୋବାଇଲ୍ ଡାଟା ମାଧ୍ୟମରେ।

InternationalCall 200ରୁ ଅଧିକ ଦେଶର ମୋବାଇଲ୍ ଓ ଲ୍ୟାଣ୍ଡଲାଇନ୍ ନମ୍ବରକୁ ପ୍ରକୃତ ଫୋନ୍ କଲ୍ କରେ। ଆପଣ ଯେଉଁ ବ୍ୟକ୍ତି ବା ଅଫିସକୁ କଲ୍ କରନ୍ତି, ସେମାନେ ନିଜର ସାଧାରଣ ଫୋନରେ ହିଁ ଉଠାନ୍ତି; ସେମାନଙ୍କୁ କୌଣସି ଆପ୍ ଦରକାର ନାହିଁ।

ବିଦେଶରେ ରହୁଥିବା, ପଢ଼ୁଥିବା, କାମ କରୁଥିବା କିମ୍ବା ବୁଲୁଥିବା ଲୋକଙ୍କ ପାଇଁ:
- ବିଦେଶରୁ ଆପଣଙ୍କ ବ୍ୟାଙ୍କର ଗ୍ରାହକ ସେବାକୁ କଲ୍ କରନ୍ତୁ, ଆମେରିକାର ଟୋଲ୍-ଫ୍ରି 1-800, 888 ଓ 877 ନମ୍ବରକୁ ମଧ୍ୟ, ଯାହାକୁ ଉତ୍ତର ଆମେରିକା ବାହାରୁ ଅଧିକାଂଶ ଫୋନ୍ ପହଞ୍ଚିପାରନ୍ତି ନାହିଁ
- ନିଜ ଦେଶର ଅଫିସକୁ କଲ୍ କରନ୍ତୁ: ଆୟକର ବିଭାଗ, ପାସପୋର୍ଟ ସେବା, ପେନସନ୍ ଓ ପିଏଫ୍ ଅଫିସ୍
- ପରିବାରର ଲ୍ୟାଣ୍ଡଲାଇନ୍ କିମ୍ବା ମୋବାଇଲକୁ କଲ୍ କରନ୍ତୁ
- ବ୍ୟାଙ୍କ, ସରକାରୀ ବିଭାଗ ଓ ଅଫିସଗୁଡ଼ିକର ନିର୍ଦ୍ଦେଶିକାରେ ଠିକ୍ ନମ୍ବର ଖୋଜି ଗୋଟିଏ ଟାପରେ କଲ୍ କରନ୍ତୁ
- ଆପଣଙ୍କ ସମ୍ପର୍କ ତାଲିକାରୁ ନମ୍ବର ବାଛନ୍ତୁ

ଯେତିକି କଥା, ସେତିକି ଦେୟ। କଲିଂ କ୍ରେଡିଟ୍ ଆପ୍ ଭିତରେ ହିଁ କିଣନ୍ତୁ; ଏହାର ମିଆଦ କେବେ ଶେଷ ହୁଏ ନାହିଁ ଏବଂ କୌଣସି ସବସ୍କ୍ରିପସନ୍ ନାହିଁ। ପ୍ରତ୍ୟେକ ନମ୍ବରର ମିନିଟ୍ ପିଛା ଦର ରିଙ୍ଗ ହେବା ପୂର୍ବରୁ ଦେଖାଯାଏ, ଏବଂ କେହି ଉଠାଇନଥିବା କଲ୍ ପାଇଁ କିଛି ଖର୍ଚ୍ଚ ନାହିଁ।

ଚୁକ୍ତି ନାହିଁ, SIM କାର୍ଡ ନାହିଁ, ନିଜର ଫୋନ୍ ନମ୍ବର ମଧ୍ୟ ଦରକାର ନାହିଁ। ଆପଣଙ୍କ କ୍ରେଡିଟ୍ ଓ କଲ୍ ଆପଣଙ୍କ InternationalCall.co ଆକାଉଣ୍ଟରେ ରହେ, ଯାହା ଯେକୌଣସି ବ୍ରାଉଜରରେ internationalcall.coରେ ମଧ୍ୟ ଚାଲେ।

InternationalCall ଜରୁରୀକାଳୀନ ନମ୍ବର (112, 911)କୁ କଲ୍ କରିପାରିବ ନାହିଁ। ଜରୁରୀ ପରିସ୍ଥିତି ପାଇଁ ସର୍ବଦା ଗୋଟିଏ ସାଧାରଣ ଫୋନ୍ ପାଖରେ ରଖନ୍ତୁ।"""

PL_DESCRIPTION = """Dzwoń do domu z każdego miejsca na świecie: na telefon stacjonarny rodziny, do swojego banku, do urzędu albo na amerykański bezpłatny numer 1-800, ze swojego iPhone'a przez Wi-Fi lub dane komórkowe.

InternationalCall wykonuje prawdziwe połączenia telefoniczne na komórki i telefony stacjonarne w ponad 200 krajach. Osoba lub urząd, do którego dzwonisz, odbiera na swoim zwykłym telefonie i nie potrzebuje żadnej aplikacji.

Dla tych, którzy mieszkają, studiują, pracują lub podróżują za granicą:
- Dzwoń na infolinię swojego banku z zagranicy, także na amerykańskie bezpłatne numery 1-800, 888 i 877, do których większość telefonów spoza kraju się nie dodzwoni
- Dzwoń do urzędów w kraju: urzędu skarbowego, urzędu paszportowego, ZUS w sprawie emerytury
- Dzwoń na telefon stacjonarny lub komórkę rodziny
- Znajdź właściwy numer w katalogu banków, urzędów i instytucji i zadzwoń jednym dotknięciem
- Wybierz numer z Kontaktów

Płacisz tylko za to, ile rozmawiasz. Środki na rozmowy kupujesz w aplikacji; nigdy nie wygasają i nie ma abonamentu. Cenę za minutę każdego numeru widzisz, zanim zadzwoni, a połączenie, którego nikt nie odbierze, nic nie kosztuje.

Bez umowy, bez karty SIM i bez własnego numeru. Twoje środki i połączenia są na Twoim koncie InternationalCall.co, które działa też na internationalcall.co w każdej przeglądarce.

InternationalCall nie może dzwonić na numery alarmowe (112, 911). Na nagłe wypadki zawsze miej pod ręką zwykły telefon."""

PT_PT_DESCRIPTION = """Ligue para casa de qualquer parte do mundo: para o telefone fixo da sua família, para o seu banco, para um serviço público ou para um número gratuito 1-800 dos Estados Unidos, a partir do seu iPhone por Wi-Fi ou dados móveis.

O InternationalCall faz chamadas telefónicas reais para telemóveis e telefones fixos em mais de 200 países. A pessoa ou o serviço para quem liga atende no telefone de sempre e não precisa de nenhuma aplicação.

Feito para quem vive, estuda, trabalha ou viaja no estrangeiro:
- Ligue para o apoio ao cliente do seu banco a partir do estrangeiro, incluindo os números gratuitos 1-800, 888 e 877 dos Estados Unidos, que a maioria dos telefones não consegue marcar de fora do país
- Ligue para os serviços do seu país: Finanças, Segurança Social e pensões, cartão de cidadão e passaporte
- Ligue para o fixo ou o telemóvel da sua família
- Encontre o número certo no diretório de bancos, serviços públicos e entidades e ligue com um toque
- Escolha um número dos seus Contactos

Pague só o que falar. Compre saldo na aplicação; nunca expira e não há subscrição. O preço por minuto de cada número aparece antes de tocar, e uma chamada que ninguém atende não custa nada.

Sem contrato, sem cartão SIM e sem número próprio. O seu saldo e as suas chamadas ficam na sua conta InternationalCall.co, que também funciona em internationalcall.co em qualquer navegador.

O InternationalCall não liga para números de emergência (112, 911). Tenha sempre um telefone normal para emergências."""

PA_IN_DESCRIPTION = """ਦੁਨੀਆ ਵਿੱਚ ਕਿਤੋਂ ਵੀ ਘਰ ਕਾਲ ਕਰੋ: ਪਰਿਵਾਰ ਦਾ ਲੈਂਡਲਾਈਨ, ਤੁਹਾਡਾ ਬੈਂਕ, ਕੋਈ ਸਰਕਾਰੀ ਦਫ਼ਤਰ ਜਾਂ ਅਮਰੀਕਾ ਦਾ ਟੋਲ-ਫ੍ਰੀ 1-800 ਨੰਬਰ, ਆਪਣੇ iPhone ਤੋਂ Wi-Fi ਜਾਂ ਮੋਬਾਈਲ ਡਾਟਾ ਰਾਹੀਂ।

InternationalCall 200 ਤੋਂ ਵੱਧ ਦੇਸ਼ਾਂ ਦੇ ਮੋਬਾਈਲ ਅਤੇ ਲੈਂਡਲਾਈਨ ਨੰਬਰਾਂ 'ਤੇ ਅਸਲੀ ਫ਼ੋਨ ਕਾਲਾਂ ਕਰਦਾ ਹੈ। ਜਿਸ ਵਿਅਕਤੀ ਜਾਂ ਦਫ਼ਤਰ ਨੂੰ ਤੁਸੀਂ ਕਾਲ ਕਰਦੇ ਹੋ, ਉਹ ਆਪਣੇ ਆਮ ਫ਼ੋਨ 'ਤੇ ਹੀ ਚੁੱਕਦਾ ਹੈ; ਉਸ ਨੂੰ ਕਿਸੇ ਐਪ ਦੀ ਲੋੜ ਨਹੀਂ।

ਵਿਦੇਸ਼ ਵਿੱਚ ਰਹਿਣ, ਪੜ੍ਹਨ, ਕੰਮ ਕਰਨ ਜਾਂ ਘੁੰਮਣ ਵਾਲਿਆਂ ਲਈ:
- ਵਿਦੇਸ਼ ਤੋਂ ਆਪਣੇ ਬੈਂਕ ਦੇ ਕਸਟਮਰ ਕੇਅਰ 'ਤੇ ਕਾਲ ਕਰੋ, ਅਮਰੀਕਾ ਦੇ ਟੋਲ-ਫ੍ਰੀ 1-800, 888 ਅਤੇ 877 ਨੰਬਰਾਂ 'ਤੇ ਵੀ, ਜਿਨ੍ਹਾਂ ਤੱਕ ਉੱਤਰੀ ਅਮਰੀਕਾ ਤੋਂ ਬਾਹਰੋਂ ਜ਼ਿਆਦਾਤਰ ਫ਼ੋਨ ਨਹੀਂ ਪਹੁੰਚਦੇ
- ਦੇਸ਼ ਦੇ ਦਫ਼ਤਰਾਂ ਨੂੰ ਕਾਲ ਕਰੋ: ਆਮਦਨ ਕਰ ਵਿਭਾਗ, ਪਾਸਪੋਰਟ ਸੇਵਾ, ਪੈਨਸ਼ਨ ਅਤੇ ਪੀਐਫ ਦਫ਼ਤਰ
- ਪਰਿਵਾਰ ਦੇ ਲੈਂਡਲਾਈਨ ਜਾਂ ਮੋਬਾਈਲ 'ਤੇ ਕਾਲ ਕਰੋ
- ਬੈਂਕਾਂ, ਸਰਕਾਰੀ ਵਿਭਾਗਾਂ ਅਤੇ ਦਫ਼ਤਰਾਂ ਦੀ ਡਾਇਰੈਕਟਰੀ ਵਿੱਚ ਸਹੀ ਨੰਬਰ ਲੱਭੋ ਅਤੇ ਇੱਕ ਟੈਪ ਨਾਲ ਕਾਲ ਕਰੋ
- ਆਪਣੇ ਸੰਪਰਕਾਂ ਵਿੱਚੋਂ ਨੰਬਰ ਚੁਣੋ

ਜਿੰਨੀ ਗੱਲ, ਓਨਾ ਭੁਗਤਾਨ। ਕਾਲਿੰਗ ਕ੍ਰੈਡਿਟ ਐਪ ਵਿੱਚ ਹੀ ਖ਼ਰੀਦੋ; ਇਸ ਦੀ ਮਿਆਦ ਕਦੇ ਖ਼ਤਮ ਨਹੀਂ ਹੁੰਦੀ ਅਤੇ ਕੋਈ ਸਬਸਕ੍ਰਿਪਸ਼ਨ ਨਹੀਂ। ਹਰ ਨੰਬਰ ਦਾ ਪ੍ਰਤੀ ਮਿੰਟ ਰੇਟ ਘੰਟੀ ਵੱਜਣ ਤੋਂ ਪਹਿਲਾਂ ਦਿਸਦਾ ਹੈ, ਅਤੇ ਜੋ ਕਾਲ ਕੋਈ ਨਾ ਚੁੱਕੇ ਉਸ ਦਾ ਕੋਈ ਖ਼ਰਚਾ ਨਹੀਂ।

ਨਾ ਕੰਟਰੈਕਟ, ਨਾ ਸਿਮ ਕਾਰਡ, ਨਾ ਆਪਣਾ ਫ਼ੋਨ ਨੰਬਰ ਚਾਹੀਦਾ। ਤੁਹਾਡਾ ਕ੍ਰੈਡਿਟ ਅਤੇ ਕਾਲਾਂ ਤੁਹਾਡੇ InternationalCall.co ਖਾਤੇ ਵਿੱਚ ਰਹਿੰਦੀਆਂ ਹਨ, ਜੋ ਕਿਸੇ ਵੀ ਬ੍ਰਾਊਜ਼ਰ ਵਿੱਚ internationalcall.co 'ਤੇ ਵੀ ਚੱਲਦਾ ਹੈ।

InternationalCall ਐਮਰਜੈਂਸੀ ਨੰਬਰਾਂ (112, 911) 'ਤੇ ਕਾਲ ਨਹੀਂ ਕਰ ਸਕਦਾ। ਐਮਰਜੈਂਸੀ ਲਈ ਹਮੇਸ਼ਾ ਇੱਕ ਆਮ ਫ਼ੋਨ ਕੋਲ ਰੱਖੋ।"""

RO_DESCRIPTION = """Sună acasă de oriunde din lume: la telefonul fix al familiei, la banca ta, la o instituție publică sau la un număr gratuit 1-800 din SUA, de pe iPhone, prin Wi-Fi sau date mobile.

InternationalCall face apeluri telefonice reale către mobile și telefoane fixe din peste 200 de țări. Persoana sau instituția pe care o suni răspunde la telefonul obișnuit și nu are nevoie de nicio aplicație.

Gândită pentru cei care locuiesc, studiază, lucrează sau călătoresc în străinătate:
- Sună la serviciul de relații cu clienții al băncii tale din străinătate, inclusiv la numerele gratuite 1-800, 888 și 877 din SUA, pe care majoritatea telefoanelor nu le pot apela din afara țării
- Sună la instituțiile de acasă: ANAF, serviciul de pașapoarte, casa de pensii, evidența populației
- Sună la telefonul fix sau mobil al familiei
- Găsește numărul corect în ghidul de bănci, instituții și birouri și sună cu o singură atingere
- Alege un număr din Contacte

Plătești doar cât vorbești. Cumperi credit în aplicație; nu expiră niciodată și nu există abonament. Prețul pe minut al fiecărui număr apare înainte să sune, iar un apel la care nu răspunde nimeni nu costă nimic.

Fără contract, fără cartelă SIM și fără număr propriu. Creditul și apelurile tale sunt în contul tău InternationalCall.co, care funcționează și pe internationalcall.co în orice browser.

InternationalCall nu poate apela numerele de urgență (112, 911). Păstrează mereu un telefon obișnuit pentru urgențe."""

RU_DESCRIPTION = """Звоните домой из любой точки мира: на домашний телефон семьи, в свой банк, в госучреждение или на бесплатный американский номер 1-800, со своего iPhone через Wi-Fi или мобильный интернет.

InternationalCall совершает настоящие телефонные звонки на мобильные и стационарные номера в более чем 200 странах. Человек или учреждение, которому вы звоните, отвечает на свой обычный телефон, и никакое приложение ему не нужно.

Для тех, кто живёт, учится, работает или путешествует за границей:
- Звоните в службу поддержки своего банка из-за границы, в том числе на бесплатные американские номера 1-800, 888 и 877, до которых большинство телефонов не может дозвониться из-за пределов страны
- Звоните в учреждения на родине: в налоговую, паспортный стол, пенсионный фонд
- Звоните семье на домашний или мобильный
- Найдите нужный номер в справочнике банков, ведомств и учреждений и позвоните одним касанием
- Выберите номер из Контактов

Платите только за разговор. Баланс пополняется покупкой в приложении; он никогда не сгорает, подписки нет. Цена минуты для каждого номера видна до гудков, а звонок, на который никто не ответил, ничего не стоит.

Без договора, без SIM-карты и без собственного номера. Баланс и звонки хранятся в вашем аккаунте InternationalCall.co, который также работает на internationalcall.co в любом браузере.

InternationalCall не может звонить на номера экстренных служб (112, 911). Для экстренных случаев всегда держите под рукой обычный телефон."""

SK_DESCRIPTION = """Volajte domov odkiaľkoľvek na svete: na pevnú linku rodiny, do svojej banky, na úrad alebo na americké bezplatné číslo 1-800, zo svojho iPhonu cez Wi-Fi alebo mobilné dáta.

InternationalCall uskutočňuje skutočné telefonické hovory na mobily a pevné linky vo viac ako 200 krajinách. Človek alebo úrad, ktorému voláte, to zdvihne na svojom bežnom telefóne a nepotrebuje žiadnu aplikáciu.

Pre všetkých, ktorí žijú, študujú, pracujú alebo cestujú v zahraničí:
- Volajte zákaznícku linku svojej banky zo zahraničia, aj americké bezplatné čísla 1-800, 888 a 877, na ktoré sa väčšina telefónov zo zahraničia nedovolá
- Volajte úrady doma: daňový úrad, Sociálnu poisťovňu kvôli dôchodku, pasové oddelenie, zdravotnú poisťovňu
- Volajte rodine na pevnú linku alebo mobil
- Nájdite správne číslo v adresári bánk, úradov a inštitúcií a zavolajte jedným ťuknutím
- Vyberte číslo zo svojich Kontaktov

Platíte len za to, čo prevoláte. Kredit si kúpite v aplikácii; nikdy nepropadne a nie je to predplatné. Cenu za minútu každého čísla uvidíte skôr, ako začne zvoniť, a hovor, ktorý nikto nezdvihne, nič nestojí.

Bez zmluvy, bez SIM karty a bez vlastného čísla. Váš kredit a hovory sú uložené na vašom účte InternationalCall.co, ktorý funguje aj na internationalcall.co v akomkoľvek prehliadači.

InternationalCall nedokáže volať na tiesňové čísla (112, 155, 911). Na tiesňové volania majte vždy poruke bežný telefón."""

SL_SI_DESCRIPTION = """Pokličite domov od koder koli na svetu: na stacionarni telefon družine, v svojo banko, na urad ali na ameriško brezplačno številko 1-800, s svojega iPhona prek Wi-Fi omrežja ali mobilnih podatkov.

InternationalCall opravlja prave telefonske klice na mobilne in stacionarne številke v več kot 200 državah. Oseba ali urad, ki ga kličete, se oglasi na svojem običajnem telefonu in ne potrebuje nobene aplikacije.

Za vse, ki živijo, študirajo, delajo ali potujejo v tujini:
- Pokličite službo za stranke svoje banke iz tujine, tudi ameriške brezplačne številke 1-800, 888 in 877, ki jih večina telefonov zunaj države ne doseže
- Pokličite urade doma: davčni urad, upravno enoto za potni list, ZPIZ za pokojnino, zdravstveno zavarovalnico
- Pokličite družino na stacionarni telefon ali mobilnik
- Poiščite pravo številko v imeniku bank, ustanov in uradov ter jo pokličite z enim dotikom
- Izberite številko iz svojih Stikov

Plačate samo to, kar se pogovarjate. Dobroimetje kupite v aplikaciji; nikoli ne poteče in ni naročnine. Cena na minuto za vsako številko se pokaže, preden zazvoni, in klic, na katerega se nihče ne oglasi, ne stane nič.

Brez pogodbe, brez kartice SIM in brez lastne številke. Vaše dobroimetje in klici so shranjeni v vašem računu InternationalCall.co, ki deluje tudi na internationalcall.co v katerem koli brskalniku.

InternationalCall ne more klicati številk za klic v sili (112, 113, 911). Za nujne primere imejte vedno pri roki običajen telefon."""

SV_DESCRIPTION = """Ring hem från hela världen: till familjens fasta telefon, din bank, en myndighet eller ett avgiftsfritt 1-800-nummer i USA, från din iPhone via wifi eller mobildata.

InternationalCall kopplar riktiga telefonsamtal till mobiler och fasta telefoner i över 200 länder. Personen eller kontoret du ringer svarar i sin vanliga telefon och behöver ingen app.

Gjord för dig som bor, studerar, arbetar eller reser utomlands:
- Ring din banks kundtjänst från utlandet, även avgiftsfria 1-800-, 888- och 877-nummer i USA, som de flesta telefoner inte når utanför landet
- Ring myndigheter hemma: Skatteverket, polisen för pass, Pensionsmyndigheten och CSN
- Ring familjens fasta telefon eller mobil hemma
- Hitta rätt nummer i katalogen över banker, myndigheter och kontor och ring med ett tryck
- Välj ett nummer bland dina Kontakter

Betala bara för det du pratar. Köp samtalskredit i appen; den går aldrig ut och det finns inget abonnemang. Minutpriset för varje nummer syns innan det ringer, och ett samtal som ingen svarar på kostar ingenting.

Inget avtal, inget SIM-kort och inget eget telefonnummer. Din kredit och dina samtal finns på ditt InternationalCall.co-konto, som också fungerar på internationalcall.co i vilken webbläsare som helst.

InternationalCall kan inte ringa nödnummer (112, 911). Ha alltid en vanlig telefon för nödsituationer."""

TA_IN_DESCRIPTION = """உலகின் எந்த இடத்திலிருந்தும் ஊருக்கு அழையுங்கள்: குடும்பத்தின் லேண்ட்லைன், உங்கள் வங்கி, ஓர் அரசு அலுவலகம் அல்லது அமெரிக்காவின் டோல்-ஃப்ரீ 1-800 எண், உங்கள் iPhone இலிருந்து Wi-Fi அல்லது மொபைல் டேட்டா மூலம்.

InternationalCall 200க்கும் மேற்பட்ட நாடுகளில் உள்ள மொபைல், லேண்ட்லைன் எண்களுக்கு உண்மையான போன் அழைப்புகளைச் செய்கிறது. நீங்கள் அழைக்கும் நபரோ அலுவலகமோ தங்கள் வழக்கமான போனிலேயே எடுப்பார்கள்; அவர்களுக்கு எந்த ஆப்பும் தேவையில்லை.

வெளிநாட்டில் வசிப்பவர்கள், படிப்பவர்கள், வேலை செய்பவர்கள், பயணம் செய்பவர்களுக்காக:
- வெளிநாட்டிலிருந்து உங்கள் வங்கியின் வாடிக்கையாளர் சேவையை அழையுங்கள்; வட அமெரிக்காவுக்கு வெளியிலிருந்து பெரும்பாலான போன்களால் அடைய முடியாத அமெரிக்காவின் டோல்-ஃப்ரீ 1-800, 888, 877 எண்களையும்
- ஊரில் உள்ள அலுவலகங்களை அழையுங்கள்: வருமான வரித் துறை, பாஸ்போர்ட் சேவை, ஓய்வூதியம் மற்றும் பிஎஃப் அலுவலகம்
- குடும்பத்தின் லேண்ட்லைன் அல்லது மொபைலை அழையுங்கள்
- வங்கிகள், அரசுத் துறைகள், அலுவலகங்களின் கோப்பகத்தில் சரியான எண்ணைக் கண்டுபிடித்து ஒரே தட்டலில் அழையுங்கள்
- உங்கள் தொடர்புகளிலிருந்து எண்ணைத் தேர்ந்தெடுங்கள்

பேசுவதற்கு மட்டும் கட்டணம். அழைப்புக் கிரெடிட்டை ஆப்பிலேயே வாங்குங்கள்; அது ஒருபோதும் காலாவதியாகாது, சந்தா இல்லை. ஒவ்வொரு எண்ணின் நிமிடக் கட்டணமும் மணி அடிப்பதற்கு முன்பே தெரியும்; யாரும் எடுக்காத அழைப்புக்குக் கட்டணம் இல்லை.

ஒப்பந்தம் இல்லை, SIM கார்டு இல்லை, சொந்த போன் எண்ணும் தேவையில்லை. உங்கள் கிரெடிட்டும் அழைப்புகளும் உங்கள் InternationalCall.co கணக்கில் இருக்கும்; அந்தக் கணக்கு எந்த பிரவுசரிலும் internationalcall.co இல் வேலை செய்யும்.

InternationalCall அவசர எண்களை (112, 911) அழைக்க முடியாது. அவசரத் தேவைகளுக்கு எப்போதும் ஒரு சாதாரண போனை வைத்திருங்கள்."""

TE_IN_DESCRIPTION = """ప్రపంచంలో ఎక్కడి నుంచైనా ఇంటికి కాల్ చేయండి: కుటుంబం ల్యాండ్‌లైన్, మీ బ్యాంక్, ఏదైనా ప్రభుత్వ ఆఫీసు లేదా అమెరికా టోల్-ఫ్రీ 1-800 నంబర్, మీ iPhone నుంచి Wi-Fi లేదా మొబైల్ డేటాతో.

InternationalCall 200కి పైగా దేశాల్లోని మొబైల్, ల్యాండ్‌లైన్ నంబర్లకు నిజమైన ఫోన్ కాల్స్ చేస్తుంది. మీరు కాల్ చేసే వ్యక్తి లేదా ఆఫీసు తమ మామూలు ఫోన్‌లోనే ఎత్తుతారు; వారికి ఏ యాప్ అవసరం లేదు.

విదేశంలో ఉంటున్న, చదువుతున్న, ఉద్యోగం చేస్తున్న లేదా ప్రయాణిస్తున్న వారి కోసం:
- విదేశం నుంచి మీ బ్యాంక్ కస్టమర్ కేర్‌కు కాల్ చేయండి, ఉత్తర అమెరికా బయట నుంచి చాలా ఫోన్లు చేరలేని అమెరికా టోల్-ఫ్రీ 1-800, 888, 877 నంబర్లకు కూడా
- స్వదేశంలోని ఆఫీసులకు కాల్ చేయండి: ఆదాయపు పన్ను శాఖ, పాస్‌పోర్ట్ సేవ, పెన్షన్ మరియు పీఎఫ్ కార్యాలయం
- కుటుంబం ల్యాండ్‌లైన్ లేదా మొబైల్‌కు కాల్ చేయండి
- బ్యాంకులు, ప్రభుత్వ శాఖలు, ఆఫీసుల డైరెక్టరీలో సరైన నంబర్ కనుగొని ఒక్క ట్యాప్‌తో కాల్ చేయండి
- మీ పరిచయాల నుంచి నంబర్ ఎంచుకోండి

మాట్లాడినంతకే చెల్లించండి. కాలింగ్ క్రెడిట్‌ను యాప్‌లోనే కొనండి; అది ఎప్పటికీ ఎక్స్‌పైర్ కాదు, సబ్‌స్క్రిప్షన్ లేదు. ప్రతి నంబర్ నిమిషం ధర రింగ్ అయ్యే ముందే కనిపిస్తుంది, ఎవరూ ఎత్తని కాల్‌కు ఖర్చు లేదు.

కాంట్రాక్ట్ లేదు, SIM కార్డ్ లేదు, సొంత ఫోన్ నంబర్ కూడా అవసరం లేదు. మీ క్రెడిట్, కాల్స్ మీ InternationalCall.co ఖాతాలో ఉంటాయి; ఆ ఖాతా ఏ బ్రౌజర్‌లోనైనా internationalcall.co లో కూడా పనిచేస్తుంది.

InternationalCall అత్యవసర నంబర్లకు (112, 911) కాల్ చేయలేదు. అత్యవసర పరిస్థితుల కోసం ఎప్పుడూ ఒక మామూలు ఫోన్ దగ్గర ఉంచుకోండి."""

TH_DESCRIPTION = """โทรกลับบ้านได้จากทุกที่ในโลก ทั้งเบอร์บ้านของครอบครัว ธนาคาร หน่วยงานราชการ หรือเบอร์โทรฟรี 1-800 ของสหรัฐฯ จาก iPhone ของคุณผ่าน Wi-Fi หรือเน็ตมือถือ

InternationalCall โทรออกเป็นสายโทรศัพท์จริงไปยังมือถือและเบอร์บ้านในกว่า 200 ประเทศ คนหรือหน่วยงานที่คุณโทรหารับสายจากโทรศัพท์ปกติได้เลย ไม่ต้องใช้แอปใด ๆ

สร้างมาเพื่อคนที่อาศัย เรียน ทำงาน หรือเดินทางอยู่ต่างประเทศ:
- โทรหาศูนย์บริการลูกค้าของธนาคารจากต่างประเทศ รวมถึงเบอร์โทรฟรี 1-800, 888 และ 877 ของสหรัฐฯ ที่โทรศัพท์ส่วนใหญ่โทรไม่ได้จากนอกอเมริกาเหนือ
- โทรหาหน่วยงานที่เมืองไทย: กรมสรรพากร งานหนังสือเดินทาง ประกันสังคม และกองทุนกู้ยืมเพื่อการศึกษา
- โทรหาเบอร์บ้านหรือมือถือของครอบครัว
- หาเบอร์ที่ถูกต้องในรายชื่อธนาคาร หน่วยงาน และสำนักงาน แล้วโทรได้ในแตะเดียว
- เลือกเบอร์จากรายชื่อผู้ติดต่อ

จ่ายเฉพาะเวลาที่คุย ซื้อเครดิตโทรในแอป เครดิตไม่มีวันหมดอายุ และไม่มีการสมัครสมาชิกรายเดือน ราคาต่อนาทีของทุกเบอร์แสดงก่อนปลายสายดัง และสายที่ไม่มีคนรับไม่เสียเงิน

ไม่ต้องทำสัญญา ไม่ต้องใช้ซิมการ์ด และไม่ต้องมีเบอร์ของตัวเอง เครดิตและประวัติการโทรเก็บไว้ในบัญชี InternationalCall.co ของคุณ ซึ่งใช้ได้ที่ internationalcall.co บนเบราว์เซอร์ใดก็ได้ด้วย

InternationalCall โทรหาเบอร์ฉุกเฉินไม่ได้ (191, 1669, 112, 911) โปรดมีโทรศัพท์ปกติไว้สำหรับเหตุฉุกเฉินเสมอ"""

TR_DESCRIPTION = """Dünyanın her yerinden evi arayın: ailenizin sabit hattını, bankanızı, bir devlet dairesini ya da ABD'deki ücretsiz 1-800 numaralarını, iPhone'unuzdan Wi-Fi veya mobil veriyle.

InternationalCall, 200'den fazla ülkede cep telefonlarına ve sabit hatlara gerçek telefon aramaları yapar. Aradığınız kişi ya da kurum kendi normal telefonundan açar, hiçbir uygulamaya ihtiyacı yoktur.

Yurt dışında yaşayan, okuyan, çalışan ya da seyahat edenler için:
- Bankanızın müşteri hizmetlerini yurt dışından arayın; çoğu telefonun ülke dışından ulaşamadığı ABD'nin ücretsiz 1-800, 888 ve 877 numaraları dahil
- Memleketteki kurumları arayın: vergi dairesi, nüfus ve pasaport işleri, SGK ve emeklilik, öğrenim kredisi
- Ailenizin sabit hattını ya da cep telefonunu arayın
- Bankalar, kurumlar ve ofisler rehberinde doğru numarayı bulun ve tek dokunuşla arayın
- Kişiler'den bir numara seçin

Sadece konuştuğunuz kadar ödeyin. Arama kredisini uygulamanın içinden alın; süresi hiç dolmaz ve abonelik yoktur. Her numaranın dakika ücreti çalmadan önce görünür, kimsenin açmadığı arama hiçbir ücret tutmaz.

Sözleşme, SIM kart ya da size ait bir numara gerekmez. Krediniz ve aramalarınız InternationalCall.co hesabınızda durur; bu hesap herhangi bir tarayıcıda internationalcall.co adresinde de çalışır.

InternationalCall acil durum numaralarını (112, 911) arayamaz. Acil durumlar için her zaman normal bir telefon bulundurun."""

UK_DESCRIPTION = """Дзвоніть додому з будь-якої точки світу: на стаціонарний телефон родини, у свій банк, до державної установи або на безкоштовний американський номер 1-800, зі свого iPhone через Wi-Fi або мобільний інтернет.

InternationalCall здійснює справжні телефонні дзвінки на мобільні та стаціонарні номери в понад 200 країнах. Людина чи установа, якій ви телефонуєте, відповідає на свій звичайний телефон, і їй не потрібен жоден застосунок.

Для тих, хто живе, навчається, працює чи подорожує за кордоном:
- Телефонуйте на гарячу лінію свого банку з-за кордону, зокрема на безкоштовні американські номери 1-800, 888 і 877, на які більшість телефонів не може додзвонитися з-за меж країни
- Телефонуйте до установ удома: податкової, паспортного сервісу, Пенсійного фонду
- Телефонуйте родині на стаціонарний чи мобільний
- Знайдіть потрібний номер у довіднику банків, відомств і установ і зателефонуйте одним дотиком
- Виберіть номер із Контактів

Платите лише за розмову. Баланс поповнюється покупкою в застосунку; він ніколи не згорає, підписки немає. Ціну хвилини для кожного номера видно до гудків, а дзвінок, на який ніхто не відповів, нічого не коштує.

Без договору, без SIM-картки і без власного номера. Баланс і дзвінки зберігаються у вашому акаунті InternationalCall.co, який також працює на internationalcall.co в будь-якому браузері.

InternationalCall не може дзвонити на номери екстрених служб (112, 911). Для екстрених випадків завжди тримайте під рукою звичайний телефон."""

UR_PK_DESCRIPTION = """دنیا میں کہیں سے بھی گھر کال کریں: گھر والوں کا لینڈ لائن، آپ کا بینک، کوئی سرکاری دفتر یا امریکہ کا ٹول فری 1-800 نمبر، اپنے iPhone سے Wi-Fi یا موبائل ڈیٹا پر۔

InternationalCall 200 سے زیادہ ممالک کے موبائل اور لینڈ لائن نمبروں پر اصلی فون کال کرتا ہے۔ جس شخص یا دفتر کو آپ کال کرتے ہیں وہ اپنے عام فون پر ہی جواب دیتا ہے، اسے کسی ایپ کی ضرورت نہیں۔

بیرون ملک رہنے، پڑھنے، کام کرنے یا سفر کرنے والوں کے لیے:
- بیرون ملک سے اپنے بینک کی ہیلپ لائن پر کال کریں، امریکہ کے ٹول فری 1-800، 888 اور 877 نمبروں پر بھی، جن تک شمالی امریکہ سے باہر زیادہ تر فون نہیں پہنچ پاتے
- پاکستان کے دفاتر کو کال کریں: ایف بی آر، نادرا اور پاسپورٹ آفس، پنشن اور ای او بی آئی
- گھر والوں کے لینڈ لائن یا موبائل پر کال کریں
- بینکوں، سرکاری محکموں اور دفاتر کی ڈائریکٹری میں درست نمبر تلاش کریں اور ایک ٹیپ سے کال کریں
- اپنے کانٹیکٹس سے نمبر چنیں

جتنی بات، اتنی ادائیگی۔ کالنگ کریڈٹ ایپ میں ہی خریدیں؛ اس کی میعاد کبھی ختم نہیں ہوتی اور کوئی سبسکرپشن نہیں۔ ہر نمبر کا فی منٹ ریٹ گھنٹی بجنے سے پہلے نظر آتا ہے، اور جو کال کوئی نہ اٹھائے اس کا کوئی خرچ نہیں۔

نہ کنٹریکٹ، نہ SIM کارڈ، نہ اپنا فون نمبر چاہیے۔ آپ کا کریڈٹ اور کالز آپ کے InternationalCall.co اکاؤنٹ میں رہتی ہیں، جو کسی بھی براؤزر میں internationalcall.co پر بھی چلتا ہے۔

InternationalCall ایمرجنسی نمبروں (15، 1122، 112، 911) پر کال نہیں کر سکتا۔ ایمرجنسی کے لیے ہمیشہ ایک عام فون پاس رکھیں۔"""

VI_DESCRIPTION = """Gọi về nhà từ bất cứ đâu trên thế giới: số cố định của gia đình, ngân hàng, cơ quan nhà nước hay số miễn phí 1-800 của Mỹ, từ iPhone của bạn qua Wi-Fi hoặc dữ liệu di động.

InternationalCall thực hiện cuộc gọi điện thoại thật đến số di động và cố định ở hơn 200 quốc gia. Người hoặc cơ quan bạn gọi nghe máy bằng điện thoại thường của họ và không cần ứng dụng nào.

Dành cho những ai đang sống, học tập, làm việc hoặc du lịch ở nước ngoài:
- Gọi tổng đài chăm sóc khách hàng của ngân hàng từ nước ngoài, kể cả các số miễn phí 1-800, 888 và 877 của Mỹ mà hầu hết điện thoại không gọi được từ ngoài Bắc Mỹ
- Gọi các cơ quan ở quê nhà: cơ quan thuế, xuất nhập cảnh và hộ chiếu, bảo hiểm xã hội và lương hưu
- Gọi số cố định hoặc di động của gia đình
- Tìm đúng số trong danh bạ ngân hàng, cơ quan và văn phòng, rồi gọi chỉ với một chạm
- Chọn số từ Danh bạ của bạn

Nói bao nhiêu trả bấy nhiêu. Mua tiền gọi ngay trong ứng dụng; không bao giờ hết hạn và không có gói thuê bao. Giá mỗi phút của từng số hiện ra trước khi đổ chuông, và cuộc gọi không ai nghe máy thì không mất tiền.

Không hợp đồng, không cần SIM, không cần số điện thoại riêng. Tiền gọi và lịch sử cuộc gọi được lưu trong tài khoản InternationalCall.co của bạn, tài khoản này cũng dùng được tại internationalcall.co trên mọi trình duyệt.

InternationalCall không thể gọi các số khẩn cấp (113, 114, 115, 112, 911). Hãy luôn có sẵn một điện thoại thông thường cho trường hợp khẩn cấp."""

LOCALES = {
    "ar-SA": {
        "name": "InternationalCall: اتصال دولي",
        "subtitle": "اتصل بأهلك وبنكك وأرقام 1-800",
        "keywords": "مكالمات,الخارج,رخيص,هاتف أرضي,جوال,بنك,سفارة,قنصلية,مجاني,أمريكا,السعودية,مصر,العائلة,voip",
        "promo": "اتصل بالبنوك والجهات الحكومية وأرقام 1-800 والهاتف الأرضي لعائلتك من أي بلد. ترى سعر الدقيقة قبل أن يرن، والمكالمة التي لا يُرد عليها لا تكلف شيئًا.",
        "description": AR_SA_DESCRIPTION,
        "whats_new": "- اشترِ رصيد المكالمات مباشرة من صفحة InternationalCall في App Store.\n- رقم الهاتف الذي تلمسه داخل التطبيق يُفتح الآن في لوحة الاتصال الخاصة بالتطبيق مع سعر الدقيقة، بدلًا من لوحة اتصال هاتفك.",
    },
    "bn-BD": {
        "name": "InternationalCall: দেশে কল",
        "subtitle": "ব্যাংক, সরকারি অফিস ও US 1-800",
        "keywords": "বিদেশ,প্রবাসী,আন্তর্জাতিক,সস্তা,ল্যান্ডফোন,মোবাইল,বাংলাদেশ,দূতাবাস,পরিবার,টোল ফ্রি,আমেরিকা,voip",
        "promo": "যেকোনো দেশ থেকে ব্যাংক, সরকারি অফিস, আমেরিকার 1-800 নম্বর ও পরিবারের ল্যান্ডফোনে কল করুন। রিং হওয়ার আগেই প্রতি মিনিটের রেট দেখুন।",
        "description": BN_BD_DESCRIPTION,
        "whats_new": "- এখন App Store-এ InternationalCall-এর পেজ থেকেই কলিং ক্রেডিট কিনুন।\n- অ্যাপে ট্যাপ করা ফোন নম্বর এখন ফোনের ডায়ালারের বদলে অ্যাপের নিজস্ব ডায়ালারে প্রতি মিনিটের রেটসহ খোলে।",
    },
    "ca": {
        "name": "InternationalCall: Trucades",
        "subtitle": "Truca a casa, bancs i 1-800",
        "keywords": "trucar,estranger,trucada internacional,fix,mòbil,barat,eua,hisenda,consolat,família,voip,expatriat",
        "promo": "Truca a bancs, oficines de l'administració, números 1-800 i al fix de la família des de qualsevol país. Veus el preu per minut abans que soni.",
        "description": CA_DESCRIPTION,
        "whats_new": "- Compra saldo per trucar directament des de la pàgina d'InternationalCall a l'App Store.\n- Un número de telèfon que toques a l'app ara s'obre al marcador de l'app, amb el seu preu per minut, en lloc del marcador del telèfon.",
    },
    "zh-Hans": {
        "name": "InternationalCall: 国际电话",
        "subtitle": "海外打银行、座机和美国1-800",
        "keywords": "网络电话,长途电话,留学生,手机,便宜,免费电话,加拿大,新加坡,马来西亚,大使馆,领事馆,税务局,养老金,家人,华人,打电话,银行客服,海外电话,护照,报税,学生贷款,voip",
        "promo": "在任何国家都能拨打银行、政府部门、美国 1-800 免费电话和家人的座机。响铃前就能看到每分钟价格，无人接听不收费。",
        "description": ZH_HANS_DESCRIPTION,
        "whats_new": "- 现在可以直接在 App Store 的 InternationalCall 页面购买通话余额。\n- 在应用内点按的电话号码现在会在应用自己的拨号盘中打开并显示每分钟价格，而不是在手机的拨号盘中打开。",
    },
    "zh-Hant": {
        "name": "InternationalCall: 國際電話",
        "subtitle": "在國外打電話回家、銀行、1-800",
        "keywords": "長途電話,網路電話,市話,固網,手機,便宜,台灣,香港,美國,加拿大,免付費,免費電話,留學,駐外館處,領事館,報稅,家人,銀行客服,海外電話,護照,學貸,voip",
        "promo": "從任何國家撥打銀行、政府機關、美國 1-800 免付費電話和家裡的市話。響鈴前就能看到每分鐘價格，沒人接聽不收費。",
        "description": ZH_HANT_DESCRIPTION,
        "whats_new": "- 現在可以直接在 App Store 的 InternationalCall 頁面購買通話餘額。\n- 在 App 內點一下的電話號碼，現在會在 App 自己的撥號鍵盤中開啟並顯示每分鐘價格，而不是在手機的撥號鍵盤中開啟。",
    },
    "hr": {
        "name": "InternationalCall: Pozivi",
        "subtitle": "Nazovite kući, banku i 1-800",
        "keywords": "inozemstvo,međunarodni poziv,jeftino,fiksni,mobitel,konzulat,obitelj,besplatni,sad,voip,hrvatska",
        "promo": "Nazovite banke, urede, brojeve 1-800 i fiksni telefon obitelji iz bilo koje zemlje. Cijenu po minuti vidite prije nego što zazvoni.",
        "description": HR_DESCRIPTION,
        "whats_new": "- Kredit sada možete kupiti izravno na stranici InternationalCalla u App Storeu.\n- Telefonski broj koji dodirnete u aplikaciji sada se otvara u njezinu brojčaniku s cijenom po minuti, a ne u brojčaniku telefona.",
    },
    "cs": {
        "name": "InternationalCall: Volání",
        "subtitle": "Volejte domů, do banky i 1-800",
        "keywords": "zahraničí,mezinárodní hovor,levně,pevná linka,mobil,finanční úřad,konzulát,rodina,bezplatné,usa,voip",
        "promo": "Volejte bankám, úřadům, na čísla 1-800 a rodině na pevnou linku z jakékoli země. Cenu za minutu uvidíte dřív, než začne zvonit.",
        "description": CS_DESCRIPTION,
        "whats_new": "- Kredit si teď koupíte přímo na stránce InternationalCall v App Storu.\n- Telefonní číslo, na které v aplikaci klepnete, se teď otevře v jejím vlastním číselníku i s cenou za minutu, ne v číselníku telefonu.",
    },
    "da": {
        "name": "InternationalCall: Opkald",
        "subtitle": "Ring hjem, til banken og 1-800",
        "keywords": "udlandet,international,billig,fastnet,mobil,skat,konsulat,familie,gratisnummer,usa,voip,taletid",
        "promo": "Ring til banker, myndigheder, 1-800-numre og familiens fastnet fra ethvert land. Du ser minutprisen, før det ringer.",
        "description": DA_DESCRIPTION,
        "whats_new": "- Køb taletid direkte fra InternationalCalls side i App Store.\n- Et telefonnummer, du trykker på i appen, åbner nu i appens eget tastatur med minutprisen i stedet for i telefonens.",
    },
    "nl-NL": {
        "name": "InternationalCall: Bellen",
        "subtitle": "Bel naar huis, bank en 1-800",
        "keywords": "buitenland,internationaal,telefoneren,goedkoop,vaste lijn,beltegoed,belasting,consulaat,familie,voip",
        "promo": "Bel banken, instanties, 1-800-nummers en de vaste lijn van je familie vanuit elk land. Je ziet de prijs per minuut voordat het overgaat.",
        "description": NL_NL_DESCRIPTION,
        "whats_new": "- Koop beltegoed direct vanaf de pagina van InternationalCall in de App Store.\n- Een telefoonnummer waarop je in de app tikt, opent nu in de eigen kiezer van de app, met de prijs per minuut, in plaats van in de kiezer van je telefoon.",
    },
    "en-AU": {
        "name": "InternationalCall: Call Home",
        "subtitle": "Banks, the ATO and Centrelink",
        "keywords": "overseas,abroad,international,cheap,landline,mobile,expat,medicare,super,tax,usa,toll free,voip",
        "promo": "Call Aussie banks, the ATO, Centrelink and your family's landline from any country. See each number's price before it rings; unanswered calls cost nothing.",
        "description": EN_AU_DESCRIPTION,
        "whats_new": "- Buy calling credit straight from InternationalCall's page on the App Store.\n- A phone number you tap in the app now opens in the app's own dialler, with its price per minute, instead of your phone's dialler.",
    },
    "en-CA": {
        "name": "InternationalCall: Call Canada",
        "subtitle": "Banks, CRA, 1-800 from abroad",
        "keywords": "overseas,international,cheap,landline,cellphone,service,pension,toll free,usa,snowbird,voip,expat",
        "promo": "Call Canadian 1-800 lines, your bank, the CRA and your family's landline from any country. See each number's price before it rings; unanswered calls cost nothing.",
        "description": EN_CA_DESCRIPTION,
        "whats_new": "- Buy calling credit straight from InternationalCall's page on the App Store.\n- A phone number you tap in the app now opens in the app's own dialer, with its price per minute, instead of your phone's dialer.",
    },
    "en-GB": {
        "name": "InternationalCall: Ring Home",
        "subtitle": "Banks, HMRC, US 1-800 numbers",
        "keywords": "abroad,overseas,international,cheap,mobile,expat,dwp,pension,freephone,landline,voip,dialler,tax",
        "promo": "Ring home for Christmas and New Year. Choose a contact and check the rate before you call. Your family answers on their usual phone, with no app to install.",
        "description": EN_GB_DESCRIPTION,
        "whats_new": "- Buy calling credit straight from InternationalCall's page on the App Store.\n- A phone number you tap in the app now opens in the app's own dialler, with its price per minute, instead of your phone's dialler.",
    },
    "fi": {
        "name": "InternationalCall: Puhelut",
        "subtitle": "Soita kotiin, pankkiin, 1-800",
        "keywords": "ulkomailta,ulkomaanpuhelu,halpa,lankapuhelin,suomeen,verotoimisto,kela,konsulaatti,maksuton,usa,voip",
        "promo": "Soita pankkeihin, virastoihin, 1-800-numeroihin ja perheen lankapuhelimeen mistä maasta tahansa. Näet minuuttihinnan ennen kuin puhelin soi.",
        "description": FI_DESCRIPTION,
        "whats_new": "- Osta puheaikaa suoraan InternationalCallin App Store -sivulta.\n- Sovelluksessa napautettu puhelinnumero avautuu nyt sovelluksen omaan numeronvalitsimeen minuuttihinnan kanssa, ei puhelimesi numeronvalitsimeen.",
    },
    "fr-CA": {
        "name": "InternationalCall: Appels",
        "subtitle": "Appelez banques, ARC et 1-800",
        "keywords": "étranger,appel international,pas cher,fixe,cellulaire,revenu québec,sans frais,canada,caisse,voip",
        "promo": "Appelez votre banque, l'ARC, les numéros sans frais 1-800 et le fixe de votre famille de n'importe quel pays. Le prix à la minute s'affiche avant que ça sonne.",
        "description": FR_CA_DESCRIPTION,
        "whats_new": "- Achetez du crédit directement à partir de la page d'InternationalCall dans l'App Store.\n- Un numéro de téléphone touché dans l'app s'ouvre maintenant dans le clavier de l'app, avec son prix à la minute, plutôt que dans celui de votre téléphone.",
    },
    "de-DE": {
        "name": "InternationalCall: Anrufe",
        "subtitle": "Nach Hause, zur Bank, 1-800",
        "keywords": "ausland,telefonieren,auslandsgespräch,günstig,festnetz,finanzamt,konsulat,gebührenfrei,usa,voip",
        "promo": "Zu Weihnachten und Silvester zu Hause anrufen. Kontakt wählen, Tarif prüfen und Familie auf dem Festnetz oder Handy erreichen. Sie braucht keine App.",
        "description": DE_DE_DESCRIPTION,
        "whats_new": "- Kaufen Sie Guthaben direkt auf der Seite von InternationalCall im App Store.\n- Eine Telefonnummer, die Sie in der App antippen, öffnet sich jetzt im eigenen Wählfeld der App mit ihrem Minutenpreis statt im Wählfeld Ihres Telefons.",
    },
    "el": {
        "name": "InternationalCall: Κλήσεις",
        "subtitle": "Πάρτε σπίτι, τράπεζα και 1-800",
        "keywords": "εξωτερικό,διεθνείς,τηλέφωνο,φθηνά,σταθερό,κινητό,εφορία,προξενείο,οικογένεια,δωρεάν,ηπα,voip,ελλάδα",
        "promo": "Καλέστε τράπεζες, δημόσιες υπηρεσίες, αριθμούς 1-800 και το σταθερό της οικογένειας από κάθε χώρα. Βλέπετε την τιμή ανά λεπτό πριν χτυπήσει.",
        "description": EL_DESCRIPTION,
        "whats_new": "- Αγοράστε υπόλοιπο απευθείας από τη σελίδα του InternationalCall στο App Store.\n- Ένας αριθμός τηλεφώνου που πατάτε μέσα στην εφαρμογή ανοίγει τώρα στο πληκτρολόγιο της εφαρμογής με την τιμή ανά λεπτό, αντί για το πληκτρολόγιο του τηλεφώνου.",
    },
    "gu-IN": {
        "name": "InternationalCall: વિદેશ કૉલ",
        "subtitle": "ભારતની બેંક, ઘર અને US 1-800",
        "keywords": "ગુજરાત,ભારત,સસ્તું,લેન્ડલાઇન,મોબાઇલ,પરિવાર,દૂતાવાસ,પાસપોર્ટ,ટોલ ફ્રી,અમેરિકા,આવકવેરા,nri,isd,voip",
        "promo": "કોઈ પણ દેશથી બેંક, સરકારી કચેરી, અમેરિકાના 1-800 નંબર અને પરિવારના લેન્ડલાઇન પર કૉલ કરો. રિંગ વાગે તે પહેલાં પ્રતિ મિનિટ દર જુઓ.",
        "description": GU_IN_DESCRIPTION,
        "whats_new": "- હવે App Store પર InternationalCallના પેજ પરથી જ કૉલિંગ ક્રેડિટ ખરીદો.\n- ઍપમાં ટૅપ કરેલો ફોન નંબર હવે ફોનના ડાયલરને બદલે ઍપના પોતાના ડાયલરમાં પ્રતિ મિનિટ દર સાથે ખૂલે છે.",
    },
    "he": {
        "name": 'InternationalCall: שיחות לחו"ל',
        "subtitle": 'מחו"ל לארץ: בנק, ביטוח לאומי',
        "keywords": 'חיוג,ישראל,בינלאומי,זול,קווי,נייד,מס הכנסה,קופת חולים,שגרירות,משפחה,חינם,ארה"ב,פנסיה,voip',
        "promo": "מתקשרים לבנקים, למשרדי ממשלה, למספרי 1-800 ולטלפון הקווי של המשפחה מכל מדינה. רואים את המחיר לדקה לפני שמצלצל.",
        "description": HE_DESCRIPTION,
        "whats_new": "- קונים קרדיט לשיחות ישירות מהעמוד של InternationalCall ב-App Store.\n- מספר טלפון שנוגעים בו באפליקציה נפתח עכשיו בחייגן של האפליקציה, עם המחיר לדקה, במקום בחייגן של הטלפון.",
    },
    "hi": {
        "name": "InternationalCall: विदेश कॉल",
        "subtitle": "भारत के बैंक, घर और US 1-800",
        "keywords": "अंतरराष्ट्रीय,सस्ता,लैंडलाइन,मोबाइल,आयकर,पीएफ,दूतावास,परिवार,टोल फ्री,अमेरिका,isd,india call,voip",
        "promo": "किसी भी देश से बैंक, सरकारी दफ़्तर, अमेरिका के 1-800 नंबर और परिवार के लैंडलाइन पर कॉल करें। घंटी बजने से पहले प्रति मिनट रेट दिखता है।",
        "description": HI_DESCRIPTION,
        "whats_new": "- अब App Store पर InternationalCall के पेज से ही कॉलिंग क्रेडिट खरीदें।\n- ऐप में टैप किया गया फ़ोन नंबर अब फ़ोन के डायलर की जगह ऐप के अपने डायलर में प्रति मिनट रेट के साथ खुलता है।",
    },
    "hu": {
        "name": "InternationalCall: Hívások",
        "subtitle": "Hazatelefonálás, bank, 1-800",
        "keywords": "külföldről,nemzetközi hívás,olcsó,vezetékes,mobil,adóhivatal,konzulátus,család,ingyenes,usa,voip",
        "promo": "Hívj bankokat, hivatalokat, 1-800-as számokat és a családod vezetékes telefonját bármely országból. A percdíjat még kicsengés előtt látod.",
        "description": HU_DESCRIPTION,
        "whats_new": "- Egyenleget most közvetlenül az InternationalCall App Store-oldaláról is vehetsz.\n- Az alkalmazásban megérintett telefonszám most az alkalmazás saját tárcsázójában nyílik meg a percdíjjal, nem a telefonod tárcsázójában.",
    },
    "id": {
        "name": "InternationalCall: Telepon",
        "subtitle": "Hubungi rumah, bank dan 1-800",
        "keywords": "luar negeri,murah,ponsel,indonesia,pmi,bpjs,kedutaan,konsulat,keluarga,bebas pulsa,amerika,voip",
        "promo": "Telepon bank, kantor pemerintah, nomor 1-800, dan telepon rumah keluarga dari negara mana pun. Tarif per menit tampil sebelum berdering; tidak dijawab, tidak bayar.",
        "description": ID_DESCRIPTION,
        "whats_new": "- Beli saldo telepon langsung dari halaman InternationalCall di App Store.\n- Nomor telepon yang Anda ketuk di aplikasi kini terbuka di papan panggil aplikasi sendiri, lengkap dengan tarif per menit, bukan di papan panggil ponsel.",
    },
    "it": {
        "name": "InternationalCall: Chiamate",
        "subtitle": "Chiama casa, banca e 1-800",
        "keywords": "estero,chiamare,internazionale,fisso,cellulare,economico,inps,consolato,famiglia,numero verde,usa",
        "promo": "Chiama banche, uffici pubblici, numeri verdi 1-800 e il fisso della tua famiglia da qualsiasi paese. Vedi il prezzo al minuto prima che squilli.",
        "description": IT_DESCRIPTION,
        "whats_new": "- Compra credito direttamente dalla pagina di InternationalCall sull'App Store.\n- Un numero di telefono che tocchi nell'app ora si apre nel tastierino dell'app, con il suo prezzo al minuto, invece che in quello del telefono.",
    },
    "ja": {
        "name": "InternationalCall: 国際電話・海外通話",
        "subtitle": "海外から日本へ：銀行・役所・米国1-800",
        "keywords": "固定電話,携帯,格安,フリーダイヤル,アメリカ,留学,駐在,ワーホリ,大使館,領事館,税務署,年金,実家,家族,ネット電話,ip電話,パスポート,奨学金,通話アプリ,電話代,voip",
        "promo": "銀行、役所、アメリカの1-800番号、実家の固定電話に、どの国からでも電話できます。1分あたりの料金は呼び出し前に表示。出なかった通話は無料です。",
        "description": JA_DESCRIPTION,
        "whats_new": "- App StoreのInternationalCallのページから、通話クレジットを直接購入できるようになりました。\n- アプリ内でタップした電話番号が、iPhoneの電話アプリではなく、1分あたりの料金とともにアプリ自身のダイヤル画面で開くようになりました。",
    },
    "kn-IN": {
        "name": "InternationalCall: ವಿದೇಶಿ ಕರೆ",
        "subtitle": "ಬ್ಯಾಂಕ್, ಕಚೇರಿ, US 1-800",
        "keywords": "ವಿದೇಶ,ಊರಿಗೆ,ಭಾರತ,ಕರ್ನಾಟಕ,ಲ್ಯಾಂಡ್‌ಲೈನ್,ಮೊಬೈಲ್,ಕುಟುಂಬ,ರಾಯಭಾರ,ಪಾಸ್‌ಪೋರ್ಟ್,ಟೋಲ್ ಫ್ರೀ,ಅಮೆರಿಕ,isd,voip",
        "promo": "ಯಾವುದೇ ದೇಶದಿಂದ ಬ್ಯಾಂಕ್‌ಗಳು, ಸರ್ಕಾರಿ ಕಚೇರಿಗಳು, ಅಮೆರಿಕದ 1-800 ನಂಬರ್‌ಗಳು ಮತ್ತು ಕುಟುಂಬದ ಲ್ಯಾಂಡ್‌ಲೈನ್‌ಗೆ ಕರೆ ಮಾಡಿ. ರಿಂಗ್ ಆಗುವ ಮೊದಲೇ ನಿಮಿಷದ ದರ ನೋಡಿ.",
        "description": KN_IN_DESCRIPTION,
        "whats_new": "- ಈಗ App Store ನಲ್ಲಿರುವ InternationalCall ಪುಟದಿಂದಲೇ ಕರೆ ಕ್ರೆಡಿಟ್ ಖರೀದಿಸಿ.\n- ಆ್ಯಪ್‌ನಲ್ಲಿ ನೀವು ಟ್ಯಾಪ್ ಮಾಡುವ ಫೋನ್ ನಂಬರ್ ಈಗ ಫೋನ್‌ನ ಡಯಲರ್ ಬದಲು ಆ್ಯಪ್‌ನ ಸ್ವಂತ ಡಯಲರ್‌ನಲ್ಲಿ ನಿಮಿಷದ ದರದೊಂದಿಗೆ ತೆರೆಯುತ್ತದೆ.",
    },
    "ko": {
        "name": "InternationalCall: 국제전화",
        "subtitle": "해외에서 한국 은행·관공서·미국 1-800",
        "keywords": "국제통화,해외전화,인터넷전화,집전화,휴대폰,저렴한,통화료,수신자부담,유학,교민,대사관,영사관,세무서,국민연금,가족,해외로밍,은행전화,여권,학자금,voip",
        "promo": "어느 나라에서든 은행, 관공서, 미국 1-800 번호, 가족의 집 전화로 전화하세요. 분당 요금은 벨이 울리기 전에 보이고, 받지 않은 전화는 무료입니다.",
        "description": KO_DESCRIPTION,
        "whats_new": "- App Store의 InternationalCall 페이지에서 바로 통화 크레딧을 구입할 수 있습니다.\n- 앱에서 탭한 전화번호가 이제 휴대폰의 다이얼 대신 앱 자체 다이얼에서 분당 요금과 함께 열립니다.",
    },
    "ms": {
        "name": "InternationalCall: Panggilan",
        "subtitle": "Telefon rumah, bank, 1-800 AS",
        "keywords": "luar negara,murah,talian tetap,bimbit,malaysia,lhdn,kwsp,kedutaan,keluarga,percuma,amerika,voip",
        "promo": "Hubungi bank, pejabat kerajaan, nombor 1-800 AS dan talian tetap keluarga dari mana-mana negara. Harga seminit dipaparkan sebelum berdering; tidak dijawab, tiada caj.",
        "description": MS_DESCRIPTION,
        "whats_new": "- Beli kredit panggilan terus dari halaman InternationalCall di App Store.\n- Nombor telefon yang anda ketik dalam aplikasi kini dibuka dalam pendail aplikasi itu sendiri bersama harga seminit, bukan dalam pendail telefon anda.",
    },
    "ml-IN": {
        "name": "InternationalCall: വിദേശ കോൾ",
        "subtitle": "ബാങ്ക്, ഓഫീസ്, US 1-800",
        "keywords": "നാട്ടിലേക്ക്,പ്രവാസി,ഗൾഫ്,കേരളം,ഇന്ത്യ,ലാൻഡ്‌ലൈൻ,മൊബൈൽ,കുടുംബം,എംബസി,പാസ്‌പോർട്ട്,ടോൾ ഫ്രീ,isd,voip",
        "promo": "ഏത് രാജ്യത്തുനിന്നും ബാങ്കുകൾ, സർക്കാർ ഓഫീസുകൾ, അമേരിക്കയിലെ 1-800 നമ്പറുകൾ, വീട്ടിലെ ലാൻഡ്‌ലൈൻ എന്നിവയിലേക്ക് വിളിക്കാം. റിംഗിന് മുമ്പേ മിനിറ്റ് നിരക്ക് കാണാം.",
        "description": ML_IN_DESCRIPTION,
        "whats_new": "- ഇനി App Store-ലെ InternationalCall പേജിൽ നിന്ന് തന്നെ കോളിംഗ് ക്രെഡിറ്റ് വാങ്ങാം.\n- ആപ്പിൽ നിങ്ങൾ ടാപ്പ് ചെയ്യുന്ന ഫോൺ നമ്പർ ഇനി ഫോണിന്റെ ഡയലറിന് പകരം ആപ്പിന്റെ സ്വന്തം ഡയലറിൽ മിനിറ്റ് നിരക്കോടെ തുറക്കും.",
    },
    "mr-IN": {
        "name": "InternationalCall: परदेशी कॉल",
        "subtitle": "भारतातील बँक, घर आणि US 1-800",
        "keywords": "परदेश,महाराष्ट्र,भारत,स्वस्त,लँडलाइन,मोबाइल,कुटुंब,दूतावास,पासपोर्ट,टोल फ्री,अमेरिका,आयकर,isd,voip",
        "promo": "कोणत्याही देशातून बँका, सरकारी कार्यालये, अमेरिकेचे 1-800 नंबर आणि कुटुंबाच्या लँडलाइनवर कॉल करा. रिंग वाजण्याआधी प्रति मिनिट दर पाहा.",
        "description": MR_IN_DESCRIPTION,
        "whats_new": "- आता App Store वरील InternationalCall च्या पेजवरूनच कॉलिंग क्रेडिट खरेदी करा.\n- ॲपमध्ये टॅप केलेला फोन नंबर आता फोनच्या डायलरऐवजी ॲपच्या स्वतःच्या डायलरमध्ये प्रति मिनिट दरासह उघडतो.",
    },
    "no": {
        "name": "InternationalCall: Samtaler",
        "subtitle": "Ring hjem, til banken og 1-800",
        "keywords": "utlandet,utenlands,billig,fasttelefon,mobil,skatteetaten,nav,konsulat,familie,gratisnummer,usa,voip",
        "promo": "Ring banker, offentlige kontorer, 1-800-numre og familiens fasttelefon fra hvilket som helst land. Du ser minuttprisen før det ringer.",
        "description": NO_DESCRIPTION,
        "whats_new": "- Kjøp ringekreditt rett fra InternationalCalls side i App Store.\n- Et telefonnummer du trykker på i appen, åpnes nå i appens eget tastatur med minuttprisen, i stedet for i telefonens.",
    },
    "or-IN": {
        "name": "InternationalCall: ବିଦେଶ କଲ୍",
        "subtitle": "ବ୍ୟାଙ୍କ, ଅଫିସ୍, US 1-800",
        "keywords": "ଘରକୁ,ଓଡ଼ିଶା,ଭାରତ,ଶସ୍ତା,ଲ୍ୟାଣ୍ଡଲାଇନ୍,ମୋବାଇଲ୍,ପରିବାର,ଦୂତାବାସ,ପାସପୋର୍ଟ,ଟୋଲ୍ ଫ୍ରି,ଆମେରିକା,isd,voip",
        "promo": "ଯେକୌଣସି ଦେଶରୁ ବ୍ୟାଙ୍କ, ସରକାରୀ ଅଫିସ୍, ଆମେରିକାର 1-800 ନମ୍ବର ଓ ପରିବାରର ଲ୍ୟାଣ୍ଡଲାଇନ୍‌କୁ କଲ୍ କରନ୍ତୁ। ରିଙ୍ଗ ହେବା ପୂର୍ବରୁ ମିନିଟ୍ ପିଛା ଦର ଦେଖନ୍ତୁ।",
        "description": OR_IN_DESCRIPTION,
        "whats_new": "- ଏବେ App Storeରେ InternationalCallର ପୃଷ୍ଠାରୁ ହିଁ କଲିଂ କ୍ରେଡିଟ୍ କିଣନ୍ତୁ।\n- ଆପରେ ଟାପ୍ କରାଯାଇଥିବା ଫୋନ୍ ନମ୍ବର ଏବେ ଫୋନର ଡାଏଲର ବଦଳରେ ଆପର ନିଜସ୍ୱ ଡାଏଲରରେ ମିନିଟ୍ ପିଛା ଦର ସହିତ ଖୋଲେ।",
    },
    "pl": {
        "name": "InternationalCall: Połączenia",
        "subtitle": "Dzwoń do domu, banku i 1-800",
        "keywords": "zagranica,rozmowy międzynarodowe,stacjonarny,komórka,urząd skarbowy,zus,konsulat,rodzina,usa,voip",
        "promo": "Dzwoń do banków, urzędów, na numery 1-800 i na telefon stacjonarny rodziny z każdego kraju. Cenę za minutę widzisz, zanim zadzwoni.",
        "description": PL_DESCRIPTION,
        "whats_new": "- Środki na rozmowy kupisz teraz prosto ze strony InternationalCall w App Store.\n- Numer telefonu dotknięty w aplikacji otwiera się teraz w jej własnej klawiaturze z ceną za minutę, a nie w klawiaturze telefonu.",
    },
    "pt-PT": {
        "name": "InternationalCall: Chamadas",
        "subtitle": "Ligue para casa, banco e 1-800",
        "keywords": "ligar,estrangeiro,internacional,fixo,telemóvel,barato,finanças,consulado,família,emigrante,eua",
        "promo": "Ligue para bancos, serviços públicos, números 1-800 e para o fixo da sua família de qualquer país. Veja o preço por minuto antes de tocar.",
        "description": PT_PT_DESCRIPTION,
        "whats_new": "- Compre saldo diretamente na página do InternationalCall na App Store.\n- Um número de telefone em que toque na aplicação abre agora no marcador da própria aplicação, com o preço por minuto, em vez do marcador do telefone.",
    },
    "pa-IN": {
        "name": "InternationalCall: ਵਿਦੇਸ਼ ਕਾਲ",
        "subtitle": "ਇੰਡੀਆ ਦੇ ਬੈਂਕ, ਘਰ ਅਤੇ US 1-800",
        "keywords": "ਪੰਜਾਬ,ਭਾਰਤ,ਸਸਤੀ,ਲੈਂਡਲਾਈਨ,ਮੋਬਾਈਲ,ਪਰਿਵਾਰ,ਦੂਤਾਵਾਸ,ਪਾਸਪੋਰਟ,ਟੋਲ ਫ੍ਰੀ,ਅਮਰੀਕਾ,ਕੈਨੇਡਾ,punjab call,isd,voip",
        "promo": "ਕਿਸੇ ਵੀ ਦੇਸ਼ ਤੋਂ ਬੈਂਕਾਂ, ਸਰਕਾਰੀ ਦਫ਼ਤਰਾਂ, ਅਮਰੀਕਾ ਦੇ 1-800 ਨੰਬਰਾਂ ਅਤੇ ਪਰਿਵਾਰ ਦੇ ਲੈਂਡਲਾਈਨ 'ਤੇ ਕਾਲ ਕਰੋ। ਘੰਟੀ ਵੱਜਣ ਤੋਂ ਪਹਿਲਾਂ ਪ੍ਰਤੀ ਮਿੰਟ ਰੇਟ ਵੇਖੋ।",
        "description": PA_IN_DESCRIPTION,
        "whats_new": "- ਹੁਣ App Store 'ਤੇ InternationalCall ਦੇ ਪੰਨੇ ਤੋਂ ਹੀ ਕਾਲਿੰਗ ਕ੍ਰੈਡਿਟ ਖ਼ਰੀਦੋ।\n- ਐਪ ਵਿੱਚ ਟੈਪ ਕੀਤਾ ਫ਼ੋਨ ਨੰਬਰ ਹੁਣ ਫ਼ੋਨ ਦੇ ਡਾਇਲਰ ਦੀ ਥਾਂ ਐਪ ਦੇ ਆਪਣੇ ਡਾਇਲਰ ਵਿੱਚ ਪ੍ਰਤੀ ਮਿੰਟ ਰੇਟ ਨਾਲ ਖੁੱਲ੍ਹਦਾ ਹੈ।",
    },
    "ro": {
        "name": "InternationalCall: Apeluri",
        "subtitle": "Sună acasă, la bancă și 1-800",
        "keywords": "străinătate,apel internațional,ieftin,fix,mobil,anaf,consulat,familie,gratuit,sua,voip,moldova",
        "promo": "Sună la bănci, instituții publice, numere 1-800 și la telefonul fix al familiei din orice țară. Vezi prețul pe minut înainte să sune.",
        "description": RO_DESCRIPTION,
        "whats_new": "- Cumperi credit direct de pe pagina InternationalCall din App Store.\n- Un număr de telefon pe care îl atingi în aplicație se deschide acum în tastatura aplicației, cu prețul pe minut, nu în cea a telefonului.",
    },
    "ru": {
        "name": "InternationalCall: Звонки",
        "subtitle": "Звоните домой, в банк и 1-800",
        "keywords": "за границей,международные,стационарный,мобильный,налоговая,консульство,семья,бесплатный,сша,voip",
        "promo": "Звоните в банки, госучреждения, на номера 1-800 и на домашний телефон семьи из любой страны. Цену минуты видно до гудков.",
        "description": RU_DESCRIPTION,
        "whats_new": "- Покупайте баланс прямо на странице InternationalCall в App Store.\n- Номер телефона, на который вы нажали в приложении, теперь открывается в его собственном наборе номера с ценой минуты, а не в наборе телефона.",
    },
    "sk": {
        "name": "InternationalCall: Volania",
        "subtitle": "Volajte domov, do banky, 1-800",
        "keywords": "zahraničie,medzinárodný hovor,lacno,pevná linka,mobil,daňový úrad,konzulát,rodina,bezplatné,usa,voip",
        "promo": "Volajte bankám, úradom, na čísla 1-800 a rodine na pevnú linku z akejkoľvek krajiny. Cenu za minútu uvidíte skôr, ako začne zvoniť.",
        "description": SK_DESCRIPTION,
        "whats_new": "- Kredit si teraz kúpite priamo na stránke InternationalCall v App Store.\n- Telefónne číslo, na ktoré v aplikácii ťuknete, sa teraz otvorí v jej vlastnom číselníku aj s cenou za minútu, nie v číselníku telefónu.",
    },
    "sl-SI": {
        "name": "InternationalCall: Klici",
        "subtitle": "Kličite domov, banko in 1-800",
        "keywords": "tujina,mednarodni klic,poceni,stacionarni,mobilni,davčni urad,konzulat,družina,brezplačne,zda,voip",
        "promo": "Pokličite banke, urade, številke 1-800 in stacionarni telefon družine iz katere koli države. Ceno na minuto vidite, preden zazvoni.",
        "description": SL_SI_DESCRIPTION,
        "whats_new": "- Dobroimetje zdaj kupite neposredno na strani InternationalCall v trgovini App Store.\n- Telefonska številka, ki se je dotaknete v aplikaciji, se zdaj odpre v njeni številčnici s ceno na minuto, ne v številčnici telefona.",
    },
    "sv": {
        "name": "InternationalCall: Samtal",
        "subtitle": "Ring hem, banker och 1-800",
        "keywords": "utlandet,utomlands,billigt,fast telefon,mobil,skatteverket,konsulat,familj,avgiftsfritt,usa,voip",
        "promo": "Ring banker, myndigheter, 1-800-nummer och familjens fasta telefon från vilket land som helst. Du ser minutpriset innan det ringer.",
        "description": SV_DESCRIPTION,
        "whats_new": "- Köp samtalskredit direkt från InternationalCalls sida i App Store.\n- Ett telefonnummer du trycker på i appen öppnas nu i appens egen knappsats med minutpriset, i stället för i telefonens.",
    },
    "ta-IN": {
        "name": "InternationalCall: ஊருக்கு அழை",
        "subtitle": "வங்கி, அரசு அலுவலகம், US 1-800",
        "keywords": "வெளிநாடு,இந்தியா,தமிழ்நாடு,லேண்ட்லைன்,மொபைல்,தூதரகம்,பாஸ்போர்ட்,டோல் ஃப்ரீ,அமெரிக்கா,isd,voip",
        "promo": "எந்த நாட்டிலிருந்தும் வங்கிகள், அரசு அலுவலகங்கள், அமெரிக்காவின் 1-800 எண்கள், குடும்பத்தின் லேண்ட்லைனை அழையுங்கள். மணி அடிப்பதற்கு முன்பே நிமிடக் கட்டணம் தெரியும்.",
        "description": TA_IN_DESCRIPTION,
        "whats_new": "- இப்போது App Store இல் உள்ள InternationalCall பக்கத்திலிருந்தே அழைப்புக் கிரெடிட்டை வாங்கலாம்.\n- ஆப்பில் நீங்கள் தட்டும் போன் எண் இனி போனின் டயலருக்குப் பதிலாக ஆப்பின் சொந்த டயலரில் நிமிடக் கட்டணத்துடன் திறக்கும்.",
    },
    "te-IN": {
        "name": "InternationalCall: ఇంటికి కాల్",
        "subtitle": "బ్యాంకులు, ఆఫీసులు, US 1-800",
        "keywords": "విదేశం,ఇండియా,తెలుగు,చౌక,ల్యాండ్‌లైన్,మొబైల్,కుటుంబం,ఎంబసీ,పాస్‌పోర్ట్,టోల్ ఫ్రీ,అమెరికా,isd,voip",
        "promo": "ఏ దేశం నుంచైనా బ్యాంకులు, ప్రభుత్వ ఆఫీసులు, అమెరికా 1-800 నంబర్లు, కుటుంబం ల్యాండ్‌లైన్‌కు కాల్ చేయండి. రింగ్ అయ్యే ముందే నిమిషం ధర చూడండి.",
        "description": TE_IN_DESCRIPTION,
        "whats_new": "- ఇప్పుడు App Store లోని InternationalCall పేజీ నుంచే కాలింగ్ క్రెడిట్ కొనండి.\n- యాప్‌లో మీరు ట్యాప్ చేసిన ఫోన్ నంబర్ ఇప్పుడు ఫోన్ డయలర్‌కు బదులుగా యాప్ సొంత డయలర్‌లో నిమిషం ధరతో తెరుచుకుంటుంది.",
    },
    "th": {
        "name": "InternationalCall: โทรกลับไทย",
        "subtitle": "ธนาคาร หน่วยงานรัฐ และ 1-800",
        "keywords": "โทรต่างประเทศ,เบอร์บ้าน,มือถือ,อเมริกา,นักเรียนนอก,สถานทูต,ประกันสังคม,สรรพากร,ครอบครัว,โทรฟรี,voip",
        "promo": "โทรหาธนาคาร หน่วยงานราชการ เบอร์ 1-800 และเบอร์บ้านของครอบครัวได้จากทุกประเทศ เห็นราคาต่อนาทีก่อนปลายสายดัง สายที่ไม่มีคนรับไม่เสียเงิน",
        "description": TH_DESCRIPTION,
        "whats_new": "- ซื้อเครดิตโทรได้โดยตรงจากหน้า InternationalCall ใน App Store\n- เบอร์โทรที่แตะในแอปจะเปิดในแป้นโทรของแอปเองพร้อมราคาต่อนาที แทนแป้นโทรของโทรศัพท์",
    },
    "tr": {
        "name": "InternationalCall: Yurt Dışı",
        "subtitle": "Eve, bankaya ve 1-800'e arama",
        "keywords": "uluslararası,ucuz,sabit hat,cep telefonu,türkiye,vergi dairesi,sgk,konsolosluk,ücretsiz,abd,voip",
        "promo": "Bankaları, devlet dairelerini, 1-800 numaralarını ve ailenizin sabit hattını her ülkeden arayın. Dakika ücretini çalmadan önce görürsünüz.",
        "description": TR_DESCRIPTION,
        "whats_new": "- Arama kredisini doğrudan InternationalCall'ın App Store sayfasından alın.\n- Uygulamada dokunduğunuz bir telefon numarası artık telefonunuzun tuş takımı yerine, dakika ücretiyle birlikte uygulamanın kendi tuş takımında açılır.",
    },
    "uk": {
        "name": "InternationalCall: Дзвінки",
        "subtitle": "Дзвоніть додому, в банк, 1-800",
        "keywords": "україна,з-за кордону,міжнародні,стаціонарний,мобільний,податкова,консульство,безкоштовний,сша,voip",
        "promo": "Дзвоніть у банки, держустанови, на номери 1-800 і на домашній телефон родини з будь-якої країни. Ціну хвилини видно до гудків.",
        "description": UK_DESCRIPTION,
        "whats_new": "- Поповнюйте баланс просто на сторінці InternationalCall в App Store.\n- Номер телефону, якого ви торкнулися в застосунку, тепер відкривається в його власному наборі номера з ціною хвилини, а не в наборі телефона.",
    },
    "ur-PK": {
        "name": "InternationalCall: پاکستان کال",
        "subtitle": "بینک، سرکاری دفاتر اور 1-800",
        "keywords": "بیرون ملک,اوورسیز,انٹرنیشنل,سستی,لینڈ لائن,موبائل,نادرا,ایف بی آر,سفارت خانہ,گھر,ٹول فری,امریکہ,voip",
        "promo": "کسی بھی ملک سے بینک، سرکاری دفاتر، امریکی 1-800 نمبر اور گھر کے لینڈ لائن پر کال کریں۔ گھنٹی بجنے سے پہلے فی منٹ ریٹ دیکھیں۔",
        "description": UR_PK_DESCRIPTION,
        "whats_new": "- اب App Store پر InternationalCall کے صفحے سے ہی کالنگ کریڈٹ خریدیں۔\n- ایپ میں ٹیپ کیا گیا فون نمبر اب فون کے ڈائلر کے بجائے ایپ کے اپنے ڈائلر میں فی منٹ ریٹ کے ساتھ کھلتا ہے۔",
    },
    "vi": {
        "name": "InternationalCall: Gọi quốc tế",
        "subtitle": "Về nhà, ngân hàng và số 1-800",
        "keywords": "điện thoại,nước ngoài,giá rẻ,cố định,di động,việt nam,du học,đại sứ quán,mỹ,miễn phí,gia đình,voip",
        "promo": "Gọi ngân hàng, cơ quan nhà nước, số 1-800 và số cố định của gia đình từ bất kỳ nước nào. Thấy giá mỗi phút trước khi đổ chuông; không ai nghe máy thì không mất tiền.",
        "description": VI_DESCRIPTION,
        "whats_new": "- Mua tiền gọi ngay trên trang InternationalCall trong App Store.\n- Số điện thoại bạn chạm vào trong ứng dụng giờ mở trong bàn phím gọi của chính ứng dụng, kèm giá mỗi phút, thay vì bàn phím gọi của điện thoại.",
    },
}

# What's New of version 1.0.1 in the five languages listing.py and locales.py write.
WHATS_NEW_ELSEWHERE = {
    "en-US": "- Buy calling credit straight from InternationalCall's page on the App Store.\n- A phone number you tap in the app now opens in the app's own dialer, with its price per minute, instead of your phone's dialer.",
    "es-MX": "- Compra saldo directamente desde la página de InternationalCall en el App Store.\n- Un número de teléfono que tocas en la app ahora se abre en el marcador de la propia app, con su precio por minuto, en lugar del marcador de tu teléfono.",
    "es-ES": "- Compra saldo directamente desde la página de InternationalCall en el App Store.\n- Un número de teléfono que tocas en la app ahora se abre en el marcador de la propia app, con su precio por minuto, en lugar del marcador de tu teléfono.",
    "pt-BR": "- Compre crédito direto na página do InternationalCall na App Store.\n- Um número de telefone tocado no app agora abre no discador do próprio app, com o preço por minuto, em vez do discador do seu telefone.",
    "fr-FR": "- Achetez du crédit directement depuis la page d'InternationalCall sur l'App Store.\n- Un numéro de téléphone touché dans l'app s'ouvre désormais dans le clavier de l'app, avec son prix à la minute, au lieu de celui de votre téléphone.",
}

# Apple's limits, in characters. Keywords: Apple's search guide says 100 characters; its App Store Connect reference
# says 100 bytes, which published non-Latin keyword fields exceed, so characters are what the field enforces.
LIMITS = {"name": 30, "subtitle": 30, "keywords": 100, "promo": 170, "description": 4000, "whats_new": 4000}
EM_DASH = chr(0x2014)  # written as a code point so this file holds no em-dash itself
# Word boundaries for the keyword-repeat check (spaces and the punctuation of the scripts above).
WORD_SPLIT = re.compile("[\\s,.:;!?()\\[\\]/&+·・、，：。|\\-–،؛।]+")
# Scripts written without spaces between words: there a keyword repeats the name when it is a substring of it.
NO_SPACE_SCRIPT = re.compile("[฀-๿぀-ヿ㐀-鿿豈-﫿]")


def problems(code: str, t: dict) -> list:
    """Everything about one locale's texts that Apple would refuse or that breaks this listing's rules."""
    if set(t) != set(LIMITS):
        return [f"{code}: fields {sorted(t)}"]
    out = []
    for field, limit in LIMITS.items():
        value = t[field]
        if not isinstance(value, str) or not value.strip():
            out.append(f"{code} {field}: empty")
            continue
        if len(value) > limit:
            out.append(f"{code} {field}: {len(value)} characters, Apple's limit is {limit}")
        if EM_DASH in value:
            out.append(f"{code} {field}: contains an em-dash")
        if re.search(r"android|google", value, re.I):
            out.append(f"{code} {field}: names another platform")
        if value != value.strip():
            out.append(f"{code} {field}: leading or trailing whitespace")
    if "InternationalCall" not in t["name"]:
        out.append(f"{code} name: lacks InternationalCall")
    if "internationalcall.co" not in t["description"].lower():
        out.append(f"{code} description: lacks the account sentence")
    if "112" not in t["description"] and "911" not in t["description"]:
        out.append(f"{code} description: lacks the emergency-number sentence")
    terms = t["keywords"].split(",")
    if any(term != term.strip() or not term for term in terms):
        out.append(f"{code} keywords: an empty term or a space around a comma")
    low = [term.strip().lower() for term in terms]
    if len(set(low)) != len(low):
        out.append(f"{code} keywords: a term repeats")
    if "internationalcall" in t["keywords"].lower():
        out.append(f"{code} keywords: repeat the app name")
    title = (t["name"] + " " + t["subtitle"]).lower()
    taken = {w for w in WORD_SPLIT.split(title) if len(w) > 1}
    for term in low:
        for word in WORD_SPLIT.split(term):
            if len(word) > 1 and word in taken:
                out.append(f"{code} keywords: '{word}' is already in the name or subtitle")
        if NO_SPACE_SCRIPT.search(term) and term in title.replace(" ", ""):
            out.append(f"{code} keywords: '{term}' is already in the name or subtitle")
    return out


def check() -> None:
    """The assertion pass: every App Store locale is covered exactly once and every text is within Apple's limits."""
    bad = []
    missing = set(APP_STORE_LOCALES) - set(WRITTEN_ELSEWHERE) - set(LOCALES)
    extra = set(LOCALES) - (set(APP_STORE_LOCALES) - set(WRITTEN_ELSEWHERE))
    if missing or extra:
        bad.append(f"locales missing {sorted(missing)}, not App Store locales or written elsewhere {sorted(extra)}")
    if set(WHATS_NEW_ELSEWHERE) != set(WRITTEN_ELSEWHERE):
        bad.append(f"WHATS_NEW_ELSEWHERE covers {sorted(WHATS_NEW_ELSEWHERE)}")
    for code, t in LOCALES.items():
        bad += problems(code, t)
    for code, text in WHATS_NEW_ELSEWHERE.items():
        if len(text) > LIMITS["whats_new"] or EM_DASH in text:
            bad.append(f"{code} whats_new: too long or contains an em-dash")
    with open(os.path.abspath(__file__), encoding="utf-8") as source:
        if EM_DASH in source.read():
            bad.append("this file contains an em-dash")
    assert not bad, "\n".join(bad)
    print(f"{len(LOCALES)} locales checked (+ What's New for {len(WHATS_NEW_ELSEWHERE)} more): all within Apple's "
          f"limits, no em-dash; with listing.py and locales.py, all {len(APP_STORE_LOCALES)} App Store locales")


EDITABLE_VERSION = ("PREPARE_FOR_SUBMISSION", "DEVELOPER_REJECTED", "REJECTED", "METADATA_REJECTED", "INVALID_BINARY")
EDITABLE_INFO = ("PREPARE_FOR_SUBMISSION", "DEVELOPER_REJECTED", "REJECTED")
RELEASED = ("READY_FOR_DISTRIBUTION", "READY_FOR_SALE", "REPLACED_WITH_NEW_VERSION", "PROCESSING_FOR_DISTRIBUTION",
            "PROCESSING_FOR_APP_STORE", "PENDING_APPLE_RELEASE", "PENDING_DEVELOPER_RELEASE")


def _state(attributes: dict):
    return attributes.get("appVersionState") or attributes.get("state") or attributes.get("appStoreState")


def _locales(path: str) -> dict:
    return {item["attributes"]["locale"]: item["id"] for item in asc("GET", path)["data"]}


def main(version_id: str) -> None:
    check()
    version = asc("GET", f"/v1/appStoreVersions/{version_id}?include=app")["data"]
    if _state(version["attributes"]) not in EDITABLE_VERSION:
        raise SystemExit(f"version {version['attributes']['versionString']} is {_state(version['attributes'])}: "
                         "its page can no longer be edited")
    app_id = version["relationships"]["app"]["data"]["id"]
    # What's New exists only once an earlier version has been released (Apple refuses it on the first version).
    update = any(_state(v["attributes"]) in RELEASED
                 for v in asc("GET", f"/v1/apps/{app_id}/appStoreVersions?limit=200")["data"] if v["id"] != version_id)
    # A new version opens a new, editable app info beside the live one: names and subtitles go there.
    info_id = next((i["id"] for i in asc("GET", f"/v1/apps/{app_id}/appInfos")["data"]
                    if _state(i["attributes"]) in EDITABLE_INFO), None)
    if not info_id:
        raise SystemExit("no editable app info: names and subtitles can change only while a new version is open")
    info_path = f"/v1/appInfos/{info_id}/appInfoLocalizations?limit=200"
    version_path = f"/v1/appStoreVersions/{version_id}/appStoreVersionLocalizations?limit=200"
    info_locs, version_locs = _locales(info_path), _locales(version_path)
    marketing = f"{SITE}/?utm_source=app-store&utm_medium=listing"  # the site has no section in these languages
    failed = []
    for code, t in LOCALES.items():
        try:
            info_attrs = {"name": t["name"], "subtitle": t["subtitle"], "privacyPolicyUrl": f"{SITE}/legal/privacy"}
            if code in info_locs:
                asc("PATCH", f"/v1/appInfoLocalizations/{info_locs[code]}", {"data": {
                    "type": "appInfoLocalizations", "id": info_locs[code], "attributes": info_attrs}})
            else:
                asc("POST", "/v1/appInfoLocalizations", {"data": {"type": "appInfoLocalizations",
                    "attributes": {"locale": code, **info_attrs},
                    "relationships": {"appInfo": {"data": {"type": "appInfos", "id": info_id}}}}})
                # Adding a language to the app adds it to the version too: read the version's languages again.
                version_locs = _locales(version_path)
            version_attrs = {"description": t["description"], "keywords": t["keywords"], "promotionalText": t["promo"],
                             "supportUrl": f"{SITE}/support", "marketingUrl": marketing}
            if update:
                version_attrs["whatsNew"] = t["whats_new"]
            if code in version_locs:
                asc("PATCH", f"/v1/appStoreVersionLocalizations/{version_locs[code]}", {"data": {
                    "type": "appStoreVersionLocalizations", "id": version_locs[code], "attributes": version_attrs}})
            else:
                asc("POST", "/v1/appStoreVersionLocalizations", {"data": {"type": "appStoreVersionLocalizations",
                    "attributes": {"locale": code, **version_attrs},
                    "relationships": {"appStoreVersion": {"data": {"type": "appStoreVersions", "id": version_id}}}}})
            print(code, t["name"], "|", t["subtitle"])
        except SystemExit as refused:  # one refused locale must not stop the other 44; re-running retries it
            failed.append(f"{code}: {refused}")
            print(code, "REFUSED", refused)
    if update:
        for code, text in WHATS_NEW_ELSEWHERE.items():
            if code not in version_locs:
                print(code, "not on this version: run listing.py / locales.py, then this again")
                continue
            asc("PATCH", f"/v1/appStoreVersionLocalizations/{version_locs[code]}", {"data": {
                "type": "appStoreVersionLocalizations", "id": version_locs[code], "attributes": {"whatsNew": text}}})
            print(code, "What's New")
    if failed:
        raise SystemExit("refused:\n" + "\n".join(failed))


if __name__ == "__main__":
    main(sys.argv[1])
