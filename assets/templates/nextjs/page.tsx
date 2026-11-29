import Link from "next/link";

const services = [
  { title: "خدمة أولى", text: "وصف مختصر للخدمة وما يحتاجه المستفيد." },
  { title: "خدمة ثانية", text: "وصف مختصر للخدمة وما يحتاجه المستفيد." },
  { title: "خدمة ثالثة", text: "وصف مختصر للخدمة وما يحتاجه المستفيد." },
];

export default function Home() {
  return (
    <>
      <header className="dga-header dga-header--divider">
        <div className="dga-header__inner">
          <Link className="dga-header__logo font-bold text-(--dga-text-primary-sa-flag)" href="/">{"{{site_name}}"}</Link>
          <nav className="dga-header__nav" id="main-nav" aria-label="القائمة الرئيسية">
            <ul>
              <li><Link className="dga-header__item" href="/" aria-current="page">الرئيسية</Link></li>
              <li><a className="dga-header__item" href="#services">الخدمات</a></li>
              <li><a className="dga-header__item" href="#about">عن الجهة</a></li>
              <li><a className="dga-header__item" href="#contact">تواصل معنا</a></li>
            </ul>
          </nav>
          <ul className="dga-header__actions">
            <li>
              <button className="dga-header__item dga-header__item--icon dga-header__toggle" type="button"
                aria-expanded="false" aria-controls="main-nav" aria-label="القائمة" hidden>
                <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16" stroke="currentColor" strokeWidth="1.75" strokeLinecap="round" /></svg>
              </button>
            </li>
          </ul>
        </div>
      </header>

      <main className="mx-auto grid w-full max-w-(--dga-container-max-width-desktop) flex-1 content-start gap-(--dga-section-gap) p-(--dga-section-padding)">
        <section aria-labelledby="hero-title">
          <h1 id="hero-title" className="m-0 mb-2 text-(length:--dga-display-md-font-size) leading-(--dga-display-md-line-height) font-bold text-dga-display max-sm:text-(length:--dga-display-xs-font-size) max-sm:leading-(--dga-display-xs-line-height)">
            مرحبًا بك في {"{{site_name}}"}
          </h1>
          <p className="m-0 mb-6 max-w-(--dga-paragraph-max-width) text-(length:--dga-text-xl-font-size) leading-(--dga-text-xl-line-height) text-dga-paragraph">
            خدمات إلكترونية سهلة ومتاحة للجميع، مبنية وفق معايير هيئة الحكومة الرقمية.
          </p>
          <div className="flex flex-wrap gap-(--dga-buttons-group-gap)">
            <a className="dga-btn dga-btn--primary" href="#services">تصفح الخدمات</a>
            <a className="dga-btn dga-btn--secondary-outline" href="#about">تعرّف علينا</a>
          </div>
        </section>

        <section id="services" aria-labelledby="services-title">
          <h2 id="services-title" className="dga-card__title mb-4">الخدمات</h2>
          <div className="grid gap-6 [grid-template-columns:repeat(auto-fill,minmax(min(100%,280px),1fr))]">
            {services.map((s) => (
              <article key={s.title} className="dga-card dga-card--shadow">
                <div className="dga-card__body">
                  <h3 className="dga-card__title"><a href="#services">{s.title}</a></h3>
                  <p className="dga-card__description">{s.text}</p>
                </div>
              </article>
            ))}
          </div>
        </section>

        <div className="dga-alert dga-alert--info" role="status" id="about">
          <div className="dga-alert__body">
            <p className="dga-alert__title">صفحة تجريبية</p>
            <p className="dga-alert__text">
              كل المكونات المتاحة في <a className="dga-link dga-link--inline" href="/dga/dga-demo.html">صفحة العرض</a>.
            </p>
          </div>
        </div>
      </main>

      <footer className="dga-footer" id="contact">
        <div className="dga-footer__inner">
          <div className="dga-footer__bottom">
            <div className="dga-footer__meta">
              <ul className="dga-footer__links">
                <li><a href="#">سياسة الخصوصية</a></li>
                <li><a href="#">شروط الاستخدام</a></li>
              </ul>
              <p className="dga-footer__copyright">جميع الحقوق محفوظة © {"{{year}}"} {"{{site_name}}"}</p>
            </div>
          </div>
        </div>
      </footer>
    </>
  );
}
