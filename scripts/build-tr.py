#!/usr/bin/env python3
"""Build the Turkish page (public/tr/index.html) from the English one (public/index.html).

The English page is the source. After changing it, run:

    python3 scripts/build-tr.py

Every English phrase below must still appear in the English page, or the script stops and names it,
so an edit can't leave the Turkish page silently out of date. Drawing annotations inside the SVG
symbols stay in English, as they would on a technical drawing.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "public" / "index.html"
OUT = ROOT / "public" / "tr" / "index.html"

# English -> Turkish. Longer phrases are applied first, so a phrase inside a longer one is safe.
PHRASES = {
    # head
    "<title>Duygu Koyuncu, Mechanical Engineer</title>": "<title>Duygu Koyuncu, Makine Mühendisi</title>",
    'content="Duygu Koyuncu, Mechanical Engineer"': 'content="Duygu Koyuncu, Makine Mühendisi"',
    "Duygu Koyuncu is a mechanical engineer in Ankara working on propulsion and power systems for aircraft and UAV platforms.":
        "Duygu Koyuncu, Ankara'da hava aracı ve İHA platformları için itki ve güç sistemleri üzerinde çalışan bir makine mühendisidir.",
    "Propulsion and power systems for aircraft and UAV platforms. Ankara, Türkiye.":
        "Hava aracı ve İHA platformları için itki ve güç sistemleri. Ankara, Türkiye.",
    '<link rel="canonical" href="https://duygukoyuncu.com/">': '<link rel="canonical" href="https://duygukoyuncu.com/tr/">',
    '<meta property="og:url" content="https://duygukoyuncu.com/">': '<meta property="og:url" content="https://duygukoyuncu.com/tr/">',
    '<meta property="og:locale" content="en_GB">\n  <meta property="og:locale:alternate" content="tr_TR">':
        '<meta property="og:locale" content="tr_TR">\n  <meta property="og:locale:alternate" content="en_GB">',

    # navigation and hero
    ">Skip to content<": ">İçeriğe geç<",
    'aria-label="Language"': 'aria-label="Dil"',
    'aria-label="Sections"': 'aria-label="Bölümler"',
    '<p class="eyebrow">Mechanical Engineer</p>': '<p class="eyebrow">Makine Mühendisi</p>',
    "Propulsion and power systems for aircraft and UAV platforms.": "Hava aracı ve İHA platformları için itki ve güç sistemleri.",
    " (opens in a new tab)": " (yeni sekmede açılır)",
    "Ring gear, 60T": "Halka dişli, 60 diş",
    "Planets ×3, 18T": "Planet dişliler ×3, 18 diş",
    "Sun gear, 24T": "Güneş dişli, 24 diş",
    "Carrier, 3 pins": "Taşıyıcı, 3 pim",
    ">Hold to assemble<": ">Birleştirmek için basılı tut<",
    " rpm in</span>": " rpm giriş</span>",
    " rpm out</span>": " rpm çıkış</span>",
    '<p id="state" role="status">Exploded view</p>': '<p id="state" role="status">Patlatılmış görünüş</p>',
    "<b>Fig. 1</b> · Planetary gearset": "<b>Şekil 1</b> · Planet dişli takımı",

    # section names (navigation, headings, links)
    ">Experience<": ">Deneyim<",
    ">Projects<": ">Projeler<",
    ">Education<": ">Eğitim<",
    ">Skills<": ">Yetkinlikler<",
    ">Profile<": ">Profil<",

    # profile
    "Mechanical engineer working on system design, optimisation and integration for aerospace and UAV platforms. I take products through the full development cycle, from initial design and prototyping to testing and documentation.":
        "Havacılık ve İHA platformları için sistem tasarımı, optimizasyonu ve entegrasyonu üzerine çalışan bir makine mühendisiyim. Ürünleri ilk tasarım ve prototiplemeden test ve dokümantasyona kadar tüm geliştirme döngüsü boyunca yürütüyorum.",
    "My work centres on propulsion systems, secondary power systems and the interfaces that connect them to next-generation aircraft: leading multidisciplinary work, running ground tests and coordinating complex technical processes.":
        "Çalışmalarım itki sistemleri, ikincil güç sistemleri ve bunları yeni nesil hava araçlarına bağlayan arayüzler üzerine yoğunlaşıyor: multidisipliner çalışmalara liderlik etmek, yer testleri yürütmek ve karmaşık teknik süreçleri koordine etmek.",
    'aria-label="At a glance"': 'aria-label="Kısaca"',
    ">Specification<": ">Özellikler<",
    "<dt>Discipline</dt><dd>Mechanical engineering</dd>": "<dt>Disiplin</dt><dd>Makine mühendisliği</dd>",
    "<dt>Focus</dt><dd>Propulsion systems, secondary power systems (APU), aircraft integration</dd>":
        "<dt>Odak</dt><dd>İtki sistemleri, ikincil güç sistemleri (APU), hava aracı entegrasyonu</dd>",
    "<dt>Platforms</dt><dd>Aircraft, UAVs, space</dd>": "<dt>Platformlar</dt><dd>Hava araçları, İHA'lar, uzay</dd>",
    "<dt>Tools</dt>": "<dt>Araçlar</dt>",
    "<dt>Languages</dt><dd>Turkish, English</dd>": "<dt>Diller</dt><dd>Türkçe, İngilizce</dd>",
    "<dt>Based in</dt>": "<dt>Konum</dt>",

    # experience: companies and roles
    ">Turkish Aerospace (TUSAŞ)<": ">Türk Havacılık ve Uzay Sanayii (TUSAŞ)<",
    ">TEI – TUSAŞ Engine Industries<": ">TEI – TUSAŞ Motor Sanayii<",
    ">TÜBİTAK Space Technologies Research Institute<": ">TÜBİTAK Uzay Teknolojileri Araştırma Enstitüsü<",
    ">TRMOTOR Power Systems<": ">TRMOTOR Güç Sistemleri<",
    ">Specialist Design Engineer<": ">Uzman Tasarım Mühendisi<",
    "Systems engineering and system architecture.": "Sistem mühendisliği ve sistem mimarisi.",
    ">Design Engineer, Propulsion Systems<": ">Tasarım Mühendisi, İtki Sistemleri<",
    "Design and analysis for propulsion systems.": "İtki sistemleri için tasarım ve analiz çalışmaları yürüttüm.",
    "Owned products across the whole development cycle: requirements, manufacturing, supply, assembly and testing.":
        "Gereksinimlerden üretime, tedarike, montaja ve teste kadar tüm geliştirme döngüsünde ürün sahipliği üstlendim.",
    "Wrote prototype assembly instructions and kept the design, production and test documentation.":
        "Prototip montaj talimatlarını yazdım; tasarım, üretim ve test dokümantasyonunu yönettim.",
    "Supported costing, procurement, production, assembly, quality control and testing.":
        "Maliyetlendirme, satın alma, üretim, montaj, kalite kontrol ve test aşamalarına destek verdim.",
    "Coordinated in-house and subcontractor manufacturing, supply and testing, on site and off site.":
        "Şirket içi ve alt yüklenici üretim, tedarik ve test süreçlerini sahada ve saha dışında koordine ettim.",
    ">Aircraft Propulsion Systems Integration Engineer<": ">Hava Aracı İtki Sistemleri Entegrasyon Mühendisi<",
    "Managed secondary power system interfaces for next-generation combat aircraft.":
        "Yeni nesil muharip uçaklar için ikincil güç sistemi arayüzlerini yönettim.",
    "Defined propulsion system to aircraft interfaces: aerodynamic, mechanical, electrical and control.":
        "İtki sistemi ile hava aracı arasındaki aerodinamik, mekanik, elektrik ve kontrol arayüzlerini tanımladım.",
    "Set multidisciplinary interface details to aviation and military standards and wrote engineering coordination notes.":
        "Multidisipliner arayüz detaylarını havacılık ve askeri standartlara uygun olarak belirledim ve mühendislik koordinasyon notları hazırladım.",
    "Led technical coordination between customers and subcontractors.":
        "Müşteriler ve alt yükleniciler arasındaki teknik koordinasyonu yürüttüm.",
    ">Candidate Engineer, Propulsion System Engineering<": ">Aday Mühendis, İtki Sistemleri Mühendisliği<",
    "Designed and integrated propulsion and secondary power systems, a turbofan engine and an APU, for aircraft platforms.":
        "Hava aracı platformları için itki ve ikincil güç sistemlerinin (turbofan motor ve APU) tasarımında ve entegrasyonunda görev aldım.",
    "Developed the system architecture for propulsion and secondary power systems.":
        "İtki ve ikincil güç sistemleri için sistem mimarisi geliştirdim.",
    "Carried out integration work for aircraft propulsion and auxiliary power units.":
        "Hava aracı itki sistemleri ve yardımcı güç üniteleri için entegrasyon çalışmaları yürüttüm.",
    ">LIFT-UP Graduation Project Student<": ">LIFT-UP Bitirme Projesi Öğrencisi<",
    'Release mechanism optimisation, described under <a href="#projects">Projects</a>.':
        'Ayırma mekanizması optimizasyonu; ayrıntılar <a href="#projects">Projeler</a> bölümünde.',
    ">Summer Intern, Propulsion Systems Maintenance and Repair<": ">Yaz Stajyeri, İtki Sistemleri Bakım ve Onarım<",
    "Ground-tested power systems for UAV platforms, including a turbodiesel aviation engine.":
        "İHA platformlarının güç sistemlerinde, bir turbodizel havacılık motoru dahil, yer testleri yaptım.",
    "Carried out maintenance on UAV power systems.": "İHA güç sistemlerinin bakım faaliyetlerinde görev aldım.",
    ">Candidate Engineer, Internship<": ">Aday Mühendis, Staj<",
    ">Student, Aviation Engines School<": ">Öğrenci, Havacılık Motorları Okulu<",
    ">Intern Engineer, Structural Design<": ">Stajyer Mühendis, Yapısal Tasarım<",
    "Structural design and production work for space platforms.":
        "Uzay platformları için yapısal tasarım ve üretim çalışmalarında görev aldım.",

    # projects
    'aria-label="Line drawing of a slider-crank linkage"': 'aria-label="Krank-biyel mekanizmasının çizimi"',
    'aria-label="Line drawing of a light aircraft\'s main landing gear"': 'aria-label="Hafif bir uçağın ana iniş takımının çizimi"',
    'aria-label="Line drawing of a shell-and-tube heat exchanger"': 'aria-label="Gövde-boru tipi ısı değiştiricinin çizimi"',
    'aria-label="Line drawing of a meshing gear pair"': 'aria-label="Birbirine geçen dişli çiftinin çizimi"',
    'aria-label="Floor plan of a production line laid out in a U shape"': 'aria-label="U şeklinde yerleştirilmiş bir üretim hattının yerleşim planı"',
    'aria-label="Side view of a folding multi-tool"': 'aria-label="Katlanır çok amaçlı bir aletin yan görünüşü"',
    'aria-label="A pixel grid turned into a matrix of values"': 'aria-label="Değer matrisine dönüştürülmüş bir piksel ızgarası"',
    ">Release mechanism optimisation<": ">Ayırma mekanizması optimizasyonu<",
    ">Graduation project · ": ">Bitirme projesi · ",
    "Optimised the slider-crank mechanism and clamp structure of release systems used in combat aircraft, as part of the TUSAŞ LIFT-UP programme.":
        "Muharip uçaklarda kullanılan ayırma sistemlerindeki krank-biyel mekanizmasını ve kelepçe yapısını TUSAŞ LIFT-UP programı kapsamında optimize ettim.",
    ">Landing gear<": ">İniş takımı<",
    ">Mechanical System Design · ": ">Mekanik Sistem Tasarımı · ",
    "Designed and built a prototype landing gear to the dimensions and parameters of the Cessna 172 Skyhawk.":
        "Cessna 172 Skyhawk'ın boyut ve parametrelerine göre bir iniş takımı tasarlayıp prototipini ürettim.",
    ">Shell-and-tube heat exchanger<": ">Gövde-boru tipi ısı değiştirici<",
    ">Heat Exchanger Design · ": ">Isı Değiştirici Tasarımı · ",
    "Designed a shell-and-tube heat exchanger and produced a working prototype.":
        "Gövde-boru tipi bir ısı değiştirici tasarlayıp çalışan bir prototipini ürettim.",
    ">Mud extractor drive<": ">Çamur çekme makinesi tahriki<",
    ">Machine Elements 1 · ": ">Makine Elemanları 1 · ",
    "Optimised shaft and gear parameters to deliver the required power, and designed the system.":
        "Gerekli gücü sağlamak için mil ve dişli parametrelerini optimize ettim ve sistemi tasarladım.",
    ">Plant layout<": ">Tesis yerleşimi<",
    "Studied aluminium cookware production methods, planned production and laid out the factory.":
        "Alüminyum mutfak eşyası üretim yöntemlerini inceledim, üretimi planladım ve fabrika yerleşimini oluşturdum.",
    ">Swiss Army knife<": ">İsviçre çakısı<",
    "Detailed drawings and a full SolidWorks model of a Swiss Army knife.":
        "Bir İsviçre çakısının detay çizimlerini ve SolidWorks'te tam modelini hazırladım.",
    ">Image processing<": ">Görüntü işleme<",
    ">Computer Programming · ": ">Bilgisayar Programlama · ",
    "Worked with images in MATLAB.": "MATLAB'de görüntülerle çalıştım.",

    # education
    ">BS, Mechanical Engineering<": ">Lisans, Makine Mühendisliği<",
    ">Mechanical Engineering<": ">Makine Mühendisliği<",
    ">Gazi University, Ankara<": ">Gazi Üniversitesi, Ankara<",
    ">MEF University, Istanbul<": ">MEF Üniversitesi, İstanbul<",
    'aria-label="Coursework"': 'aria-label="Dersler"',
    "Thermodynamics &amp; heat transfer": "Termodinamik ve ısı transferi",
    "Fluid mechanics &amp; dynamics": "Akışkanlar mekaniği ve dinamiği",
    ">Materials science<": ">Malzeme bilimi<",
    "CAD &amp; simulation": "CAD ve simülasyon",
    "Mechanics of materials &amp; structures": "Mukavemet ve yapılar",
    ">Finite element analysis<": ">Sonlu elemanlar analizi<",
    "Mechanical systems &amp; automation": "Mekanik sistemler ve otomasyon",
    "Robotics &amp; control": "Robotik ve kontrol",
    "Mechatronics &amp; sensors": "Mekatronik ve sensörler",
    "Energy systems &amp; sustainability": "Enerji sistemleri ve sürdürülebilirlik",
    ">Manufacturing processes<": ">İmalat yöntemleri<",
    "Transferred to Gazi University on GPA.": "Not ortalamasıyla Gazi Üniversitesi'ne yatay geçiş yaptım.",

    # skills
    '<h3 class="label">Software</h3>': '<h3 class="label">Yazılım</h3>',
    '<h3 class="label">Working style</h3>': '<h3 class="label">Kişisel yetkinlikler</h3>',
    '<h3 class="label">Languages</h3>': '<h3 class="label">Diller</h3>',
    '<h3 class="label">Events</h3>': '<h3 class="label">Etkinlikler</h3>',
    ">Project management<": ">Proje yönetimi<",
    ">Leadership<": ">Liderlik<",
    ">Teamwork<": ">Takım çalışması<",
    ">Communication<": ">İletişim<",
    ">Time management<": ">Zaman yönetimi<",
    ">Critical thinking<": ">Eleştirel düşünme<",
    "<dt>Turkish</dt><dd>Native</dd>": "<dt>Türkçe</dt><dd>Ana dil</dd>",
    "<dt>English</dt><dd>Fluent · ": "<dt>İngilizce</dt><dd>İleri düzey · ",
    "Defence Industry Symposium ’21": "Savunma Sanayii Sempozyumu ’21",

    # title block
    "<dt>Drawn by</dt>": "<dt>Çizen</dt>",
    "<dt>Title</dt><dd>Mechanical Engineer</dd>": "<dt>Unvan</dt><dd>Makine Mühendisi</dd>",
    "<dt>Location</dt>": "<dt>Konum</dt>",
    "<dt>Profile</dt>": "<dt>Profil</dt>",
    ">Back to top<": ">Başa dön<",
}

# Dates: months inside <time> and the words around them.
MONTHS = {"Jan": "Oca", "Feb": "Şub", "Mar": "Mar", "Apr": "Nis", "May": "May", "Jun": "Haz",
          "Jul": "Tem", "Aug": "Ağu", "Sep": "Eyl", "Oct": "Eki", "Nov": "Kas", "Dec": "Ara"}


def main():
    s = SRC.read_text(encoding="utf-8")
    missing = [en for en in PHRASES if en not in s]
    if missing:
        sys.exit("These English phrases are no longer in public/index.html; update scripts/build-tr.py:\n  "
                 + "\n  ".join(missing))
    for en in sorted(PHRASES, key=len, reverse=True):
        s = s.replace(en, PHRASES[en])

    s = s.replace('<html lang="en">', '<html lang="tr">', 1)
    s = re.sub(r"(<time [^>]*>)([A-Z][a-z]{2})\b", lambda m: m.group(1) + MONTHS[m.group(2)], s)
    s = s.replace("– Present", "– Günümüz")
    s = re.sub(r"\bFall (\d{4})", r"Güz \1", s)
    s = re.sub(r"\bSpring (\d{4})", r"Bahar \1", s)
    s = s.replace("<dd>D · Nov 2026</dd>", "<dd>D · Kas 2026</dd>")

    # The switch marks Turkish as the current page.
    s = s.replace('<a href="/" hreflang="en" lang="en" aria-current="page">EN</a>', '<a href="/" hreflang="en" lang="en">EN</a>')
    s = s.replace('<a href="/tr/" hreflang="tr" lang="tr">TR</a>', '<a href="/tr/" hreflang="tr" lang="tr" aria-current="page">TR</a>')

    # The page lives one folder down, so local files are one level up.
    for attr in ('href="styles.css"', 'src="js/main.js"', 'href="favicon.svg"'):
        s = s.replace(attr, attr.replace('"', '"../', 1))
    s = s.replace('href="fonts/', 'href="../fonts/')

    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text("<!-- Generated from public/index.html by scripts/build-tr.py. Edit the English page, then rerun. -->\n" + s,
                   encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)} ({len(PHRASES)} phrases)")


if __name__ == "__main__":
    main()
