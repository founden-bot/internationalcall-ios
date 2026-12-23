#!/usr/bin/env python3
"""The words the App Store finds InternationalCall by, in every one of its 50 languages: name, subtitle and keywords.
This is their one source; listing.py, locales.py and locales_more.py read them from here.

  search_words.py                      checks the words only, touches no API
  search_words.py <version-id>         writes them, and What's New, onto that (editable) version and its app info

Why they read the way they do (measured 22 Dec 2026 with Apple's search API, 1.0.1 live, no ratings yet):
- The App Store matches whole words, and "InternationalCall" is one word: the app was absent from the results for
  "international calls" in the US, UK, Canada and India, while apps with no rating at all stood 9th to 16th in Turkey,
  the UK and Australia because their title says "International Calls". So the title writes the name as two words.
- What people type in their own language ("llamadas internacionales", "Auslandsgespräche", "Panggilan internasional")
  was in none of the title, subtitle or keywords in Spanish, French, German, Italian, Portuguese or Dutch, and the app
  was absent there too. So the subtitle carries that phrase exactly, and the keywords the other ways to say it.
- Apple reads name, subtitle and keywords together, so a word stands in one of them only. The one-word spelling stays
  findable through the English keywords ("internationalcall").
- Words about price ("cheap", "günstig") stay in the keywords, never in a name or subtitle: Apple's guideline 2.3.7, and
  Apple refused 1.0.1 on 11 and 16 Dec 2026 over price wording on the promoted packs.
- 23 Dec 2026, with "Translate this call" live: "call translator" and its equivalents are searched for and thinly held. In
  Italy, the Netherlands, Russia, Indonesia, Saudi Arabia, Germany and Brazil 10 to 19 of the first 20 apps had no rating
  at all, all of them with the phrase in their title, and we were in none. The title's second half was a word the subtitle
  already had ("Llamadas", "Appels"), so it now says "Translator"; the phrase for international calls stays whole in the
  subtitle. Where the title carries that phrase itself (he, vi, the languages of India, ur) "translator" is a keyword.
- The description is not searched on the App Store; Google Play does search it (.attachments/android/play-words.mjs).
"""
import os
import re
import sys

BRAND = "International Call"  # the name as two words, which is what the App Store can match

# code: (what follows the name, subtitle, keywords)
_W = {
    "en-US": ("Translator", "Calls abroad, banks and 1-800", "phone,translate,interpreter,live,calling,home,cheap,internationalcall,wifi,esim,landline,irs,mexico"),
    "en-GB": ("Translator", "Calls abroad, banks and 1-800", "phone,translate,interpreter,live,calling,home,cheap,internationalcall,wifi,esim,landline,0800,hmrc"),
    "en-AU": ("Translator", "Calls abroad, banks and 1-800", "phone,translate,interpreter,live,calling,home,cheap,internationalcall,wifi,esim,landline,centrelink"),
    "en-CA": ("Translator", "Calls abroad, banks and 1-800", "phone,translate,interpreter,live,calling,home,cheap,internationalcall,wifi,esim,landline,cra,canada"),
    "es-ES": ("Traductor", "Llamadas internacionales y 800", "traducir,llamada,teléfono,intérprete,llamar,extranjero,internacional,barato,fijo,móvil,banco,wifi"),
    "es-MX": ("Traductor", "Llamadas internacionales y 800", "traducir,llamada,teléfono,intérprete,llamar,extranjero,internacional,barato,fijo,celular,eeuu,wifi"),
    "pt-BR": ("Tradutor", "Ligação internacional e 1-800", "ligações,traduzir,intérprete,telefone,ligar,exterior,chamadas,internacionais,fixo,celular,banco,ddi"),
    "pt-PT": ("Tradutor", "Chamadas internacionais e 800", "chamada,traduzir,intérprete,telefone,ligar,estrangeiro,barato,fixo,telemóvel,banco,emigrante,wifi"),
    "fr-FR": ("Traducteur", "Appels internationaux et 1-800", "appel,traduction,traduire,interprète,téléphone,appeler,étranger,pas cher,fixe,mobile,banque,wifi"),
    "fr-CA": ("Traducteur", "Appels internationaux et 1-800", "appel,traduction,interprète,téléphone,étranger,interurbain,pas cher,cellulaire,banque,arc,canada"),
    "de-DE": ("Übersetzer", "Auslandsgespräche, Bank, 1-800", "anruf,anrufübersetzer,übersetzen,dolmetscher,telefon,ausland,telefonieren,günstig,festnetz,wlan"),
    "it": ("Traduttore", "Chiamate internazionali, 1-800", "chiamata,tradurre,interprete,telefono,telefonate,chiamare,estero,economico,fisso,cellulare,wifi,inps"),
    "nl-NL": ("Vertaler", "Internationaal bellen, 1-800", "vertalen,gesprek,telefoongesprek,tolk,buitenland,telefoneren,goedkoop,vast,mobiel,wifi,esim,bank"),
    "da": ("Oversætter", "Internationale opkald, 1-800", "oversæt,tolk,telefon,samtale,udlandet,udlandsopkald,billig,ringe,fastnet,mobil,bank,familie,usa"),
    "no": ("Oversetter", "Internasjonale samtaler, 1-800", "oversett,tolk,telefon,samtale,utlandet,utenlandssamtaler,ringe,billig,fasttelefon,mobil,bank,nav"),
    "sv": ("Översättare", "Utlandssamtal, bank och 1-800", "översätt,tolk,samtal,telefonsamtal,utlandet,ringa,utomlands,internationella,billigt,mobil,familj"),
    "fi": ("Kääntäjä", "Ulkomaanpuhelut ja 1-800", "käännä,tulkki,puhelu,puhelut,puhelin,ulkomaille,soittaa,halpa,kansainväliset,lankapuhelin,pankki"),
    "pl": ("Tłumacz", "Rozmowy międzynarodowe i 1-800", "rozmów,tłumaczenie,połączenia,telefon,dzwonić,zagranica,za granicę,tanie,stacjonarny,komórka,wifi"),
    "cs": ("Překladač", "Mezinárodní hovory a 1-800", "hovorů,překlad,tlumočník,volání,telefon,zahraničí,levně,telefonování,pevná linka,mobil,banka,usa"),
    "sk": ("Prekladač", "Medzinárodné hovory a 1-800", "hovorov,preklad,tlmočník,volania,telefón,zahraničie,do zahraničia,lacno,pevná linka,mobil,banka"),
    "sl-SI": ("Prevajalnik", "Mednarodni klici in 1-800", "klicev,prevod,tolmač,telefon,tujina,v tujino,poceni,stacionarni,mobilni,banka,konzulat,družina"),
    "hr": ("Prevoditelj", "Međunarodni pozivi i 1-800", "poziva,prijevod,tumač,telefon,inozemstvo,u inozemstvo,zvati,jeftino,fiksni,mobitel,banka,obitelj"),
    "hu": ("Fordító", "Nemzetközi hívások és 1-800", "hívás,fordítás,tolmács,telefon,külföld,külföldre,külföldről,olcsó,telefonálás,vezetékes,mobil,bank"),
    "ro": ("Traducător", "Apeluri internaționale, 1-800", "apel,traducere,interpret,telefon,străinătate,suna,ieftin,fix,mobil,bancă,familie,moldova,românia"),
    "el": ("Μεταφραστής", "Διεθνείς κλήσεις και 1-800", "κλήσεων,μετάφραση,διερμηνέας,τηλέφωνο,εξωτερικό,φθηνά,σταθερό,κινητό,τράπεζα,οικογένεια,ελλάδα"),
    "ru": ("Переводчик", "Международные звонки и 1-800", "звонков,перевод,телефон,за границу,из-за границы,дешево,позвонить,стационарный,мобильный,банк,сша"),
    "uk": ("Перекладач", "Міжнародні дзвінки та 1-800", "дзвінків,переклад,телефон,україна,за кордон,з-за кордону,дешево,стаціонарний,мобільний,банк,сша"),
    "tr": ("Çeviri", "Yurtdışı arama, banka ve 1-800", "çevirmen,tercüman,telefon,görüşme,yurt dışı,uluslararası,ucuz,sabit hat,cep,türkiye,sgk,abd,voip"),
    "id": ("Penerjemah", "Panggilan internasional, 1-800", "telepon,terjemahan,terjemah,luar negeri,murah,nelpon,ponsel,bank,indonesia,pmi,bpjs,kedutaan,voip"),
    "ms": ("Penterjemah", "Panggilan antarabangsa & 1-800", "terjemah,terjemahan,telefon,luar negara,murah,talian tetap,bimbit,malaysia,bank,kwsp,kedutaan"),
    "vi": ("Gọi quốc tế", "Về nhà, ngân hàng và số 1-800", "dịch,phiên,cuộc,điện thoại,nước ngoài,giá rẻ,cố định,di động,việt nam,du học,mỹ,gia đình,voip"),
    "th": ("โทรพร้อมแปล", "โทรต่างประเทศ ธนาคาร 1-800", "แปลภาษา,แปลสาย,ล่าม,โทรกลับไทย,โทรระหว่างประเทศ,เบอร์บ้าน,มือถือ,อเมริกา,สถานทูต,ครอบครัว"),
    "ar-SA": ("اتصال مترجم", "مكالمات دولية للأهل والبنوك", "ترجمة,المكالمات,فوري,دولي,الخارج,رخيص,هاتف أرضي,جوال,بنك,سفارة,مجاني,أمريكا,السعودية,مصر,الهند"),
    "he": ("שיחות לחו\"ל", "מחו\"ל לארץ: בנק, ביטוח לאומי", "תרגום,שיחה,מתרגם,טלפון,חיוג,ישראל,בינלאומי,זול,קווי,נייד,מס הכנסה,קופת חולים,שגרירות,משפחה,ארה\"ב"),
    "ja": ("国際電話・通話翻訳", "海外から日本へ：銀行・役所・米国1-800", "通訳,電話翻訳,リアルタイム翻訳,英語,海外通話,固定電話,携帯,格安,フリーダイヤル,アメリカ,留学,駐在,大使館,領事館,税務署,年金,実家,家族,ネット電話,ip電話,通話アプリ"),
    "ko": ("국제전화·통화 번역", "해외에서 한국 은행·관공서·미국 1-800", "통역,전화번역,실시간,영어,해외전화,국제통화,인터넷전화,집전화,휴대폰,저렴한,유학,교민,대사관,영사관,세무서,국민연금,가족,해외로밍,은행전화,여권"),
    "zh-Hans": ("国际电话·通话翻译", "海外打银行、座机和美国1-800", "电话翻译,实时翻译,同声传译,口译,网络电话,长途电话,留学生,手机,便宜,免费电话,加拿大,新加坡,大使馆,领事馆,税务局,养老金,家人,华人,打电话,银行客服,海外电话,护照"),
    "zh-Hant": ("國際電話·通話翻譯", "在國外打電話回家、銀行、1-800", "電話翻譯,即時翻譯,口譯,英文,長途電話,網路電話,市話,固網,手機,便宜,台灣,香港,加拿大,免付費,留學,駐外館處,領事館,報稅,家人,銀行客服,海外電話,護照"),
    "ca": ("Traductor", "Trucades internacionals i 800", "traduir,trucada,intèrpret,telèfon,trucar,estranger,casa,banc,fix,mòbil,barat,eua,consolat,família"),
    "hi": ("विदेश कॉल", "भारत के बैंक, घर और US 1-800", "अनुवादक,ट्रांसलेटर,translator,अंतरराष्ट्रीय,सस्ता,लैंडलाइन,मोबाइल,दूतावास,परिवार,अमेरिका,isd"),
    "bn-BD": ("দেশে কল", "ব্যাংক, সরকারি অফিস ও US 1-800", "বিদেশ,প্রবাসী,আন্তর্জাতিক,সস্তা,ল্যান্ডফোন,মোবাইল,বাংলাদেশ,দূতাবাস,পরিবার,টোল ফ্রি,আমেরিকা,voip"),
    "gu-IN": ("વિદેશ કૉલ", "ભારતની બેંક, ઘર અને US 1-800", "અનુવાદ,translator,ગુજરાત,ભારત,સસ્તું,લેન્ડલાઇન,મોબાઇલ,પરિવાર,દૂતાવાસ,ટોલ ફ્રી,અમેરિકા,nri,isd,voip"),
    "kn-IN": ("ವಿದೇಶಿ ಕರೆ", "ಬ್ಯಾಂಕ್, ಕಚೇರಿ, US 1-800", "ಅನುವಾದ,translator,ವಿದೇಶ,ಊರಿಗೆ,ಭಾರತ,ಕರ್ನಾಟಕ,ಲ್ಯಾಂಡ್‌ಲೈನ್,ಮೊಬೈಲ್,ಕುಟುಂಬ,ರಾಯಭಾರ,ಅಮೆರಿಕ,isd,voip"),
    "ml-IN": ("വിദേശ കോൾ", "ബാങ്ക്, ഓഫീസ്, US 1-800", "വിവർത്തനം,translator,നാട്ടിലേക്ക്,പ്രവാസി,ഗൾഫ്,കേരളം,ഇന്ത്യ,ലാൻഡ്‌ലൈൻ,മൊബൈൽ,കുടുംബം,എംബസി,isd"),
    "mr-IN": ("परदेशी कॉल", "भारतातील बँक, घर आणि US 1-800", "भाषांतर,अनुवादक,translator,परदेश,महाराष्ट्र,भारत,स्वस्त,लँडलाइन,मोबाइल,कुटुंब,दूतावास,अमेरिका,isd"),
    "or-IN": ("ବିଦେଶ କଲ୍", "ବ୍ୟାଙ୍କ, ଅଫିସ୍, US 1-800", "ଘରକୁ,ଓଡ଼ିଶା,ଭାରତ,ଶସ୍ତା,ଲ୍ୟାଣ୍ଡଲାଇନ୍,ମୋବାଇଲ୍,ପରିବାର,ଦୂତାବାସ,ପାସପୋର୍ଟ,ଟୋଲ୍ ଫ୍ରି,ଆମେରିକା,isd,voip"),
    "pa-IN": ("ਵਿਦੇਸ਼ ਕਾਲ", "ਇੰਡੀਆ ਦੇ ਬੈਂਕ, ਘਰ ਅਤੇ US 1-800", "ਅਨੁਵਾਦ,translator,ਪੰਜਾਬ,ਭਾਰਤ,ਸਸਤੀ,ਲੈਂਡਲਾਈਨ,ਮੋਬਾਈਲ,ਪਰਿਵਾਰ,ਦੂਤਾਵਾਸ,ਅਮਰੀਕਾ,ਕੈਨੇਡਾ,punjab,isd,voip"),
    "ta-IN": ("ஊருக்கு அழை", "வங்கி, அரசு அலுவலகம், US 1-800", "மொழிபெயர்ப்பு,translator,வெளிநாடு,இந்தியா,தமிழ்நாடு,லேண்ட்லைன்,மொபைல்,தூதரகம்,அமெரிக்கா,isd,voip"),
    "te-IN": ("ఇంటికి కాల్", "బ్యాంకులు, ఆఫీసులు, US 1-800", "అనువాదం,translator,విదేశం,ఇండియా,తెలుగు,చౌక,ల్యాండ్‌లైన్,మొబైల్,కుటుంబం,ఎంబసీ,అమెరికా,isd,voip"),
    "ur-PK": ("پاکستان کال", "بینک، سرکاری دفاتر اور 1-800", "مترجم,ترجمہ,translator,بیرون ملک,اوورسیز,انٹرنیشنل,سستی,لینڈ لائن,موبائل,نادرا,سفارت خانہ,امریکہ"),
}


def _name(tail: str) -> str:
    """'International Call: X', or with a full-width hyphen where the space would take it past Apple's 30."""
    colon = f"{BRAND}: {tail}"
    return colon if len(colon) <= 30 else f"{BRAND}－{tail}"


WORDS = {code: {"name": _name(tail), "subtitle": subtitle, "keywords": keywords}
         for code, (tail, subtitle, keywords) in _W.items()}

# What the switch "Translate this call" in the dialer does: What's New for 1.0.3, and the second paragraph of every page.
# The translator does not speak Bengali or Odia yet (lib/calling/translate/languages.ts of the site): those two say so.
TRANSLATES = {
    "en-US": "Call someone who does not speak your language: switch on “Translate this call” and each of you hears the other in your own language, live. Whoever answers is told first, and nothing is recorded.",
    "es-ES": "Llama a alguien que no habla tu idioma: activa «Traducir esta llamada» y cada uno oye al otro en su propio idioma, en directo. A quien contesta se le avisa primero y no se graba nada.",
    "pt-BR": "Ligue para quem não fala o seu idioma: ative “Traduzir esta ligação” e cada um ouve o outro no próprio idioma, ao vivo. Quem atende é avisado primeiro e nada é gravado.",
    "pt-PT": "Ligue a quem não fala a sua língua: ative a tradução da chamada e cada um ouve o outro na sua própria língua, em direto. Quem atende é avisado primeiro e nada é gravado.",
    "fr-FR": "Appelez quelqu'un qui ne parle pas votre langue : activez la traduction de l'appel et chacun entend l'autre dans sa propre langue, en direct. La personne qui répond est prévenue d'abord et rien n'est enregistré.",
    "de-DE": "Rufen Sie jemanden an, der Ihre Sprache nicht spricht: Übersetzung einschalten, und jeder hört den anderen live in der eigenen Sprache. Wer abnimmt, wird zuerst informiert, und nichts wird aufgezeichnet.",
    "it": "Chiama chi non parla la tua lingua: attiva la traduzione della chiamata e ognuno sente l'altro nella propria lingua, dal vivo. Chi risponde viene avvisato per primo e non viene registrato nulla.",
    "nl-NL": "Bel iemand die jouw taal niet spreekt: zet de vertaling van het gesprek aan en jullie horen elkaar live in je eigen taal. Wie opneemt wordt eerst ingelicht en er wordt niets opgenomen.",
    "da": "Ring til en, der ikke taler dit sprog: Slå oversættelse af opkaldet til, så hører I hinanden live på jeres eget sprog. Den, der svarer, får det at vide først, og intet optages.",
    "no": "Ring til noen som ikke snakker språket ditt: Slå på oversettelse av samtalen, så hører dere hverandre direkte på deres eget språk. Den som svarer, får beskjed først, og ingenting tas opp.",
    "sv": "Ring någon som inte talar ditt språk: slå på översättning av samtalet så hör ni varandra direkt på ert eget språk. Den som svarar får veta det först och inget spelas in.",
    "fi": "Soita henkilölle, joka ei puhu kieltäsi: kytke puhelun käännös päälle, niin kumpikin kuulee toisen omalla kielellään suorana. Vastaajalle kerrotaan siitä ensin, eikä mitään tallenneta.",
    "pl": "Zadzwoń do kogoś, kto nie mówi w Twoim języku: włącz tłumaczenie rozmowy, a każde z Was usłyszy drugą osobę na żywo we własnym języku. Kto odbierze, dowie się o tym najpierw, i nic nie jest nagrywane.",
    "cs": "Zavolejte někomu, kdo nemluví vaším jazykem: zapněte překlad hovoru a každý z vás uslyší toho druhého živě ve svém jazyce. Kdo hovor přijme, je o tom nejdřív informován a nic se nenahrává.",
    "sk": "Zavolajte niekomu, kto nehovorí vaším jazykom: zapnite preklad hovoru a každý z vás bude počuť druhého naživo vo svojom jazyku. Kto hovor prijme, dozvie sa o tom ako prvý a nič sa nenahráva.",
    "sl-SI": "Pokličite nekoga, ki ne govori vašega jezika: vklopite prevajanje klica in vsak sliši drugega v živo v svojem jeziku. Kdor se oglasi, je o tem najprej obveščen, in nič se ne snema.",
    "hr": "Nazovite nekoga tko ne govori vaš jezik: uključite prijevod poziva i svatko od vas čuje drugoga uživo na svom jeziku. Tko se javi, prvo je obaviješten, i ništa se ne snima.",
    "hu": "Hívjon fel valakit, aki nem beszéli az Ön nyelvét: kapcsolja be a hívás fordítását, és mindketten élőben, a saját nyelvükön hallják egymást. Aki felveszi, azt előbb tájékoztatjuk, és semmit sem rögzítünk.",
    "ro": "Sunați pe cineva care nu vorbește limba dumneavoastră: porniți traducerea apelului și fiecare îl aude pe celălalt în limba lui, în direct. Cine răspunde este anunțat mai întâi și nimic nu se înregistrează.",
    "el": "Καλέστε κάποιον που δεν μιλά τη γλώσσα σας: ενεργοποιήστε τη μετάφραση της κλήσης και ο καθένας ακούει τον άλλον ζωντανά στη δική του γλώσσα. Όποιος απαντά ενημερώνεται πρώτα και τίποτα δεν ηχογραφείται.",
    "ru": "Позвоните тому, кто не говорит на вашем языке: включите перевод звонка, и каждый услышит другого на своём языке в реальном времени. Того, кто ответит, сначала предупредят, и ничего не записывается.",
    "uk": "Зателефонуйте тому, хто не говорить вашою мовою: увімкніть переклад дзвінка, і кожен почує іншого своєю мовою наживо. Того, хто відповість, спершу попередять, і нічого не записується.",
    "tr": "Dilinizi bilmeyen birini arayın: aramanın çevirisini açın, ikiniz de birbirinizi canlı olarak kendi dilinizde duyun. Telefonu açana önce haber verilir ve hiçbir şey kaydedilmez.",
    "id": "Telepon orang yang tidak bisa berbahasa Anda: aktifkan terjemahan panggilan, dan masing-masing mendengar lawan bicara dalam bahasanya sendiri, langsung. Yang mengangkat diberi tahu lebih dulu dan tidak ada yang direkam.",
    "ms": "Telefon seseorang yang tidak bertutur bahasa anda: hidupkan terjemahan panggilan, dan masing-masing mendengar satu sama lain dalam bahasa sendiri, secara langsung. Orang yang menjawab dimaklumkan dahulu dan tiada apa-apa dirakam.",
    "vi": "Gọi cho người không nói ngôn ngữ của bạn: bật tính năng dịch cuộc gọi và mỗi người nghe người kia bằng ngôn ngữ của mình, ngay khi đang nói. Người nghe máy được báo trước và không có gì bị ghi âm.",
    "th": "โทรหาคนที่พูดคนละภาษากับคุณ: เปิดการแปลสายสนทนา แล้วต่างฝ่ายจะได้ยินกันเป็นภาษาของตัวเองแบบสด ผู้รับสายจะได้รับแจ้งก่อน และไม่มีการบันทึกเสียง",
    "ar-SA": "اتصل بمن لا يتحدث لغتك: شغّل ترجمة المكالمة ليسمع كل منكما الآخر بلغته مباشرة. يُبلَّغ من يرد أولًا، ولا يُسجَّل أي شيء.",
    "he": "התקשרו למי שלא דובר את השפה שלכם: הפעילו את תרגום השיחה, וכל אחד ישמע את השני בשפה שלו, בזמן אמת. מי שעונה מקבל על כך הודעה תחילה, ודבר אינו מוקלט.",
    "ja": "言葉の通じない相手にも電話できます。「通話の翻訳」をオンにすると、お互いの声がそれぞれの言語でその場で聞こえます。電話に出た方には最初にお知らせし、録音はしません。",
    "ko": "내 언어를 모르는 사람에게도 전화하세요. 통화 번역을 켜면 서로의 말을 각자의 언어로 바로 들을 수 있습니다. 전화를 받는 분께 먼저 안내하며, 아무것도 녹음하지 않습니다.",
    "zh-Hans": "给不会说您语言的人打电话：打开通话翻译，双方都能实时听到自己的语言。接电话的人会先收到提示，通话内容不会被录音。",
    "zh-Hant": "打電話給不會說您語言的人：開啟通話翻譯，雙方都能即時聽到自己的語言。接聽的人會先收到提示，通話內容不會被錄音。",
    "ca": "Truca a algú que no parla la teva llengua: activa la traducció de la trucada i cadascú sent l'altre en la seva pròpia llengua, en directe. Qui respon és avisat primer i no s'enregistra res.",
    "hi": "ऐसे व्यक्ति को कॉल करें जो आपकी भाषा नहीं बोलता: कॉल का अनुवाद चालू करें और दोनों एक-दूसरे को अपनी-अपनी भाषा में लाइव सुनें। फ़ोन उठाने वाले को पहले बताया जाता है और कुछ भी रिकॉर्ड नहीं होता।",
    "bn-BD": "নতুন: কথা বলার সময় ফোন কলের লাইভ অনুবাদ, ইংরেজি, হিন্দি ও আরবিসহ ৫০টির বেশি ভাষায়। বাংলা এখনো নেই। যিনি ফোন ধরেন তাঁকে আগে জানানো হয় এবং কিছুই রেকর্ড করা হয় না।",
    "gu-IN": "જે તમારી ભાષા બોલતા નથી તેમને કૉલ કરો: કૉલનો અનુવાદ ચાલુ કરો અને બંને એકબીજાને પોતાની ભાષામાં લાઇવ સાંભળો. ફોન ઉપાડનારને પહેલા જણાવવામાં આવે છે અને કંઈ રેકોર્ડ થતું નથી.",
    "kn-IN": "ನಿಮ್ಮ ಭಾಷೆ ಮಾತನಾಡದವರಿಗೂ ಕರೆ ಮಾಡಿ: ಕರೆಯ ಅನುವಾದವನ್ನು ಆನ್ ಮಾಡಿ, ಇಬ್ಬರೂ ಪರಸ್ಪರರ ಮಾತನ್ನು ತಮ್ಮದೇ ಭಾಷೆಯಲ್ಲಿ ಲೈವ್ ಆಗಿ ಕೇಳುತ್ತಾರೆ. ಫೋನ್ ಎತ್ತಿದವರಿಗೆ ಮೊದಲು ತಿಳಿಸಲಾಗುತ್ತದೆ ಮತ್ತು ಏನನ್ನೂ ರೆಕಾರ್ಡ್ ಮಾಡುವುದಿಲ್ಲ.",
    "ml-IN": "നിങ്ങളുടെ ഭാഷ സംസാരിക്കാത്തവരെയും വിളിക്കാം: കോളിന്റെ വിവർത്തനം ഓണാക്കുക, ഇരുവരും പരസ്പരം സ്വന്തം ഭാഷയിൽ തത്സമയം കേൾക്കും. ഫോൺ എടുക്കുന്നയാളെ ആദ്യം അറിയിക്കും, ഒന്നും റെക്കോർഡ് ചെയ്യുന്നില്ല.",
    "mr-IN": "तुमची भाषा न बोलणाऱ्यांनाही कॉल करा: कॉलचे भाषांतर सुरू करा आणि दोघेही एकमेकांना आपापल्या भाषेत लाइव्ह ऐका. फोन उचलणाऱ्याला आधी सांगितले जाते आणि काहीही रेकॉर्ड होत नाही.",
    "or-IN": "ନୂଆ: କଥା ହେବା ସମୟରେ ଫୋନ୍ କଲ୍‌ର ଲାଇଭ୍ ଅନୁବାଦ, ଇଂରାଜୀ ଓ ହିନ୍ଦୀ ସମେତ 50ରୁ ଅଧିକ ଭାଷାରେ। ଓଡ଼ିଆ ଏପର୍ଯ୍ୟନ୍ତ ନାହିଁ। ଫୋନ୍ ଉଠାଇବା ବ୍ୟକ୍ତିଙ୍କୁ ପ୍ରଥମେ ଜଣାଇ ଦିଆଯାଏ ଏବଂ କିଛି ରେକର୍ଡ ହୁଏ ନାହିଁ।",
    "pa-IN": "ਜੋ ਤੁਹਾਡੀ ਭਾਸ਼ਾ ਨਹੀਂ ਬੋਲਦਾ, ਉਸਨੂੰ ਵੀ ਕਾਲ ਕਰੋ: ਕਾਲ ਦਾ ਅਨੁਵਾਦ ਚਾਲੂ ਕਰੋ ਅਤੇ ਦੋਵੇਂ ਇੱਕ-ਦੂਜੇ ਨੂੰ ਆਪਣੀ-ਆਪਣੀ ਭਾਸ਼ਾ ਵਿੱਚ ਲਾਈਵ ਸੁਣੋ। ਫ਼ੋਨ ਚੁੱਕਣ ਵਾਲੇ ਨੂੰ ਪਹਿਲਾਂ ਦੱਸਿਆ ਜਾਂਦਾ ਹੈ ਅਤੇ ਕੁਝ ਵੀ ਰਿਕਾਰਡ ਨਹੀਂ ਹੁੰਦਾ।",
    "ta-IN": "உங்கள் மொழி பேசாதவரையும் அழைக்கலாம்: அழைப்பின் மொழிபெயர்ப்பை இயக்குங்கள், இருவரும் ஒருவரையொருவர் தங்கள் சொந்த மொழியில் நேரலையில் கேட்பீர்கள். எடுப்பவருக்கு முதலில் தெரிவிக்கப்படும், எதுவும் பதிவு செய்யப்படாது.",
    "te-IN": "మీ భాష మాట్లాడని వారికి కూడా కాల్ చేయండి: కాల్ అనువాదాన్ని ఆన్ చేయండి, ఇద్దరూ ఒకరి మాట ఒకరు సొంత భాషలో లైవ్‌గా వింటారు. ఫోన్ ఎత్తిన వారికి ముందుగా తెలియజేస్తాము, ఏదీ రికార్డ్ చేయము.",
    "ur-PK": "جو آپ کی زبان نہیں بولتا اسے بھی کال کریں: کال کا ترجمہ آن کریں اور دونوں ایک دوسرے کو اپنی اپنی زبان میں لائیو سنیں۔ فون اٹھانے والے کو پہلے بتایا جاتا ہے اور کچھ بھی ریکارڈ نہیں ہوتا۔",
}
for _code, _same in {"en-GB": "en-US", "en-AU": "en-US", "en-CA": "en-US", "es-MX": "es-ES", "fr-CA": "fr-FR"}.items():
    TRANSLATES[_code] = TRANSLATES[_same]


def with_translation(code: str, description: str) -> str:
    """A page's text with that sentence after its first paragraph."""
    if TRANSLATES[code] in description:
        return description
    first, rest = description.split("\n\n", 1)
    return f"{first}\n\n{TRANSLATES[code]}\n\n{rest}"

LIMITS = {"name": 30, "subtitle": 30, "keywords": 100}
WORD_SPLIT = re.compile(r"[\s,:;.!?&/()'\"、。，：・·－-]+")


def problems() -> list:
    """What Apple would refuse, or what wastes a searched word by standing twice."""
    out = []
    if set(WORDS) != set(TRANSLATES):
        out.append(f"What's New and words differ in languages: {set(WORDS) ^ set(TRANSLATES)}")
    for code, t in WORDS.items():
        for field, limit in LIMITS.items():
            if len(t[field]) > limit or not t[field].strip() or t[field] != t[field].strip() or "\u2014" in t[field]:
                out.append(f"{code} {field}: {len(t[field])}/{limit} {t[field]}")
        terms = t["keywords"].split(",")
        if any(x != x.strip() or not x for x in terms) or len({x.lower() for x in terms}) != len(terms):
            out.append(f"{code} keywords: an empty, padded or repeated term")
        taken = {w for w in WORD_SPLIT.split((t["name"] + " " + t["subtitle"]).lower()) if len(w) > 1}
        words = [w for x in terms for w in WORD_SPLIT.split(x.lower()) if len(w) > 1]
        for w in words:
            if w in taken:
                out.append(f"{code} keywords: '{w}' is already in the name or subtitle")
    return out


def main(version_id: str) -> None:
    from concurrent.futures import ThreadPoolExecutor
    from listing import asc
    from locales_more import EDITABLE_INFO, EDITABLE_VERSION, _locales, _state
    version = asc("GET", f"/v1/appStoreVersions/{version_id}?include=app")["data"]
    if _state(version["attributes"]) not in EDITABLE_VERSION:
        raise SystemExit(f"version {version['attributes']['versionString']} is {_state(version['attributes'])}: not editable")
    app_id = version["relationships"]["app"]["data"]["id"]
    # Names and subtitles belong to the app, not to one version: while the Mac or the iPhone version is in review Apple
    # locks them for both. The rest is still written then, and running this again once that review ends writes the names.
    info_id = next((i["id"] for i in asc("GET", f"/v1/apps/{app_id}/appInfos")["data"] if _state(i["attributes"]) in EDITABLE_INFO), None)
    infos = _locales(f"/v1/appInfos/{info_id}/appInfoLocalizations?limit=200") if info_id else {}
    opened = asc("GET", f"/v1/appStoreVersions/{version_id}/appStoreVersionLocalizations?limit=200")["data"]
    pages = {page["attributes"]["locale"]: page["id"] for page in opened}
    page_texts = {page["id"]: page["attributes"]["description"] for page in opened}

    def write(code: str) -> str:
        t = WORDS[code]
        try:
            if info_id:
                asc("PATCH", f"/v1/appInfoLocalizations/{infos[code]}", {"data": {"type": "appInfoLocalizations",
                    "id": infos[code], "attributes": {"name": t["name"], "subtitle": t["subtitle"]}}})
            asc("PATCH", f"/v1/appStoreVersionLocalizations/{pages[code]}", {"data": {"type": "appStoreVersionLocalizations",
                "id": pages[code], "attributes": {"keywords": t["keywords"], "whatsNew": TRANSLATES[code],
                "description": with_translation(code, page_texts[pages[code]])}}})
            return f"{code} {t['name']} | {t['subtitle']}" if info_id else f"{code} words and description written, NAME LOCKED by a review"
        except SystemExit as refused:  # one refused language must not stop the others; running again retries it
            return f"{code} REFUSED {refused}"

    with ThreadPoolExecutor(4) as pool:
        done = list(pool.map(write, WORDS))
    print("\n".join(done))
    if any(" REFUSED " in line for line in done):
        raise SystemExit("some languages were refused, see above")


if __name__ == "__main__":
    if "--json" in sys.argv:  # for .attachments/android/play-words.mjs: Google Play says the same in each language
        import json
        print(json.dumps({c: {"tail": re.split("[:－]", t["name"], maxsplit=1)[1].strip(), "translates": TRANSLATES[c]} for c, t in WORDS.items()}))
        raise SystemExit(0)
    wrong = problems()
    if wrong:
        raise SystemExit("\n".join(wrong))
    print(len(WORDS), "languages, words within Apple's limits and none standing twice")
    if len(sys.argv) > 1:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        main(sys.argv[1])
