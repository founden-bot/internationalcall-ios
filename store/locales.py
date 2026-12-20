#!/usr/bin/env python3
"""The App Store page of InternationalCall for iPhone in more languages than English (listing.py writes en-US).

  locales.py <app-apple-id>

Each locale gets its own name, subtitle, keywords, description and promotional text: the App Store searches each
storefront in its languages (the US store reads Spanish too), so people searching "llamar a casa desde el extranjero"
or "ligar para o Brasil" find the app in their own words. Screenshots fall back to the English ones.
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from listing import SITE, asc  # noqa: E402

ES_DESCRIPTION = """Llama a casa desde cualquier lugar del mundo: al fijo de tu familia, a tu banco, a una oficina de gobierno o a un número gratuito 800 de Estados Unidos, desde tu iPhone por wifi o datos móviles.

InternationalCall hace llamadas reales a celulares y teléfonos fijos de más de 200 países. La persona u oficina a la que llamas contesta en su teléfono de siempre y no necesita ninguna app.

Pensada para quienes viven, estudian, trabajan o viajan en el extranjero:
- Llama al servicio al cliente de tu banco desde fuera del país, también a los números 800 de Estados Unidos, que la mayoría de los teléfonos no puede marcar desde el extranjero
- Llama a oficinas de tu país: impuestos, migración y pasaportes, pensiones y préstamos estudiantiles
- Llama al fijo o al celular de tu familia
- Encuentra el número correcto en el directorio de bancos, dependencias y oficinas, y llama con un toque
- Elige un número de tus Contactos

Antes de comprar, verás el saldo en dólares estadounidenses y el precio que te cobrará el App Store. El saldo no caduca y no hay suscripción. El precio por minuto de cada número se ve antes de que suene, y una llamada que nadie contesta no cuesta nada.

Sin contrato, sin SIM y sin número propio. Tu saldo y tus llamadas quedan en tu cuenta de InternationalCall.co, que también funciona en internationalcall.co desde cualquier navegador.

InternationalCall no puede llamar a números de emergencia (911, 112). Ten siempre a mano un teléfono normal para emergencias."""

PT_DESCRIPTION = """Ligue para casa de qualquer lugar do mundo: para o fixo da sua família, para o seu banco, para um órgão do governo ou para um número gratuito 800 dos Estados Unidos, do seu iPhone pelo wi-fi ou dados móveis.

O InternationalCall faz ligações reais para celulares e telefones fixos em mais de 200 países. A pessoa ou o órgão para quem você liga atende no telefone de sempre e não precisa de nenhum app.

Feito para quem mora, estuda, trabalha ou viaja no exterior:
- Ligue para o atendimento do seu banco estando fora do país, inclusive para números 0800 e 800 dos Estados Unidos, que a maioria dos telefones não consegue discar do exterior
- Ligue para órgãos do seu país: Receita, imigração e passaportes, aposentadoria e crédito estudantil
- Ligue para o fixo ou o celular da sua família
- Encontre o número certo no diretório de bancos, órgãos e escritórios e ligue com um toque
- Escolha um número dos seus Contatos

Antes de comprar, confira o crédito em dólares americanos e o valor que a App Store vai cobrar. O crédito não expira e não há assinatura. O preço por minuto de cada número aparece antes de chamar, e uma ligação que ninguém atende não custa nada.

Sem contrato, sem chip e sem número próprio. Seu crédito e suas ligações ficam na sua conta InternationalCall.co, que também funciona em internationalcall.co em qualquer navegador.

O InternationalCall não liga para números de emergência (190, 192, 911, 112). Tenha sempre um telefone comum para emergências."""

FR_DESCRIPTION = """Appelez chez vous depuis n'importe où dans le monde : le fixe de votre famille, votre banque, une administration ou un numéro gratuit 800 des États-Unis, depuis votre iPhone en wi-fi ou en données mobiles.

InternationalCall passe de vrais appels vers les mobiles et les fixes de plus de 200 pays. La personne ou le service que vous appelez répond sur son téléphone habituel, sans aucune application.

Pensé pour celles et ceux qui vivent, étudient, travaillent ou voyagent à l'étranger :
- Appelez le service client de votre banque depuis l'étranger, y compris les numéros gratuits 800 des États-Unis, que la plupart des téléphones ne peuvent pas joindre depuis un autre pays
- Appelez les administrations de votre pays : impôts, immigration et passeports, retraite, prêts étudiants
- Appelez le fixe ou le mobile de votre famille
- Trouvez le bon numéro dans l'annuaire des banques, administrations et services, puis appelez d'un geste
- Choisissez un numéro dans vos Contacts

Avant d’acheter, vérifiez le montant du crédit en dollars américains et le prix facturé par l’App Store. Votre crédit n’expire jamais et il n’y a pas d’abonnement. Le prix à la minute de chaque numéro s'affiche avant que ça sonne, et un appel sans réponse ne coûte rien.

Sans contrat, sans carte SIM, sans numéro à vous. Votre crédit et vos appels restent sur votre compte InternationalCall.co, qui fonctionne aussi sur internationalcall.co dans n'importe quel navigateur.

InternationalCall ne peut pas appeler les numéros d'urgence (112, 911). Gardez toujours un téléphone classique pour les urgences."""

LOCALES = {
    "es-MX": {
        "name": "InternationalCall: Llamadas",
        "subtitle": "Llama a casa, bancos y al 800",
        "keywords": "llamar,extranjero,llamadas internacionales,banco,fijo,barato,eeuu,mexico,consulado,familia,voip",
        "promo": "Llama a casa en Navidad y Año Nuevo por wifi o con tu eSIM de viaje. Elige un contacto y revisa la tarifa. Tu familia contesta en su fijo o celular sin instalar nada.",
        "description": ES_DESCRIPTION,
    },
    "es-ES": {
        "name": "InternationalCall: Llamadas",
        "subtitle": "Llama a casa, bancos y al 800",
        "keywords": "llamar,extranjero,llamadas internacionales,banco,fijo,barato,eeuu,españa,consulado,familia,voip",
        "promo": "Llama a casa en Navidad y Año Nuevo por wifi o con una eSIM. Elige un contacto y consulta la tarifa. Tu familia responde en su fijo o móvil sin instalar nada.",
        "description": ES_DESCRIPTION.replace("celulares", "móviles").replace("celular", "móvil"),
    },
    "pt-BR": {
        "name": "InternationalCall: Ligações",
        "subtitle": "Ligue para casa e para o banco",
        "keywords": "ligar,exterior,ligação internacional,banco,0800,fixo,barato,eua,brasil,consulado,família,voip",
        "promo": "Ligue para casa no Natal e no Ano Novo pelo Wi-Fi ou com um eSIM. Escolha um contato e confira a tarifa. Sua família atende no fixo ou celular, sem instalar nada.",
        "description": PT_DESCRIPTION,
    },
    "fr-FR": {
        "name": "InternationalCall: Appels",
        "subtitle": "Appelez chez vous, la banque",
        "keywords": "appeler,étranger,appel international,banque,numéro vert,fixe,pas cher,usa,expatrié,consulat,voip",
        "promo": "Pour Noël et le Nouvel An, appelez vos proches en Wi-Fi ou avec une eSIM. Vérifiez le tarif avant d’appeler. Ils répondent sur leur fixe ou mobile, sans appli.",
        "description": FR_DESCRIPTION,
    },
}


def main(app_id: str) -> None:
    for code, t in LOCALES.items():
        assert len(t["name"]) <= 30 and len(t["subtitle"]) <= 30, code
        assert len(t["keywords"]) <= 100 and len(t["promo"]) <= 170 and len(t["description"]) <= 4000, code
    info_id = asc("GET", f"/v1/apps/{app_id}/appInfos")["data"][0]["id"]
    version_id = next(v["id"] for v in asc("GET", f"/v1/apps/{app_id}/appStoreVersions")["data"]
                      if v["attributes"]["appStoreState"] in ("PREPARE_FOR_SUBMISSION", "DEVELOPER_REJECTED", "REJECTED"))
    info_locs = {l["attributes"]["locale"]: l["id"] for l in asc("GET", f"/v1/appInfos/{info_id}/appInfoLocalizations")["data"]}
    version_locs = {l["attributes"]["locale"]: l["id"]
                    for l in asc("GET", f"/v1/appStoreVersions/{version_id}/appStoreVersionLocalizations")["data"]}
    lang_path = {"es-MX": "/es", "es-ES": "/es", "pt-BR": "/pt", "fr-FR": "/"}
    for code, t in LOCALES.items():
        info_attrs = {"name": t["name"], "subtitle": t["subtitle"], "privacyPolicyUrl": f"{SITE}/legal/privacy"}
        if code in info_locs:
            asc("PATCH", f"/v1/appInfoLocalizations/{info_locs[code]}", {"data": {"type": "appInfoLocalizations",
                "id": info_locs[code], "attributes": info_attrs}})
        else:
            asc("POST", "/v1/appInfoLocalizations", {"data": {"type": "appInfoLocalizations",
                "attributes": {"locale": code, **info_attrs},
                "relationships": {"appInfo": {"data": {"type": "appInfos", "id": info_id}}}}})
            # Adding a language to the app adds it to the version too: read the version's languages again.
            version_locs = {l["attributes"]["locale"]: l["id"]
                            for l in asc("GET", f"/v1/appStoreVersions/{version_id}/appStoreVersionLocalizations")["data"]}
        version_attrs = {"description": t["description"], "keywords": t["keywords"], "promotionalText": t["promo"],
                         "supportUrl": f"{SITE}/support",
                         "marketingUrl": f"{SITE}{lang_path[code]}?utm_source=app-store&utm_medium=listing"}
        if code in version_locs:
            asc("PATCH", f"/v1/appStoreVersionLocalizations/{version_locs[code]}", {"data": {
                "type": "appStoreVersionLocalizations", "id": version_locs[code], "attributes": version_attrs}})
        else:
            asc("POST", "/v1/appStoreVersionLocalizations", {"data": {"type": "appStoreVersionLocalizations",
                "attributes": {"locale": code, **version_attrs},
                "relationships": {"appStoreVersion": {"data": {"type": "appStoreVersions", "id": version_id}}}}})
        print(code, t["name"], "|", t["subtitle"])


if __name__ == "__main__":
    main(sys.argv[1])
