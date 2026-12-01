<script setup lang="ts">
import { ref, useTemplateRef } from 'vue'

const siteName = '{{site_name}}'
const year = new Date().getFullYear()
/** Mobile menu of the dga header. Replaces assets/js/dga-header.js in Vue. */
const menuOpen = ref(false)
const toggle = useTemplateRef<HTMLButtonElement>('toggle')
const services = [
  { title: 'خدمة أولى', text: 'وصف مختصر للخدمة وما يحتاجه المستفيد.' },
  { title: 'خدمة ثانية', text: 'وصف مختصر للخدمة وما يحتاجه المستفيد.' },
  { title: 'خدمة ثالثة', text: 'وصف مختصر للخدمة وما يحتاجه المستفيد.' },
]

function closeMenu() {
  if (!menuOpen.value) return
  menuOpen.value = false
  toggle.value?.focus()
}
</script>

<template>
  <a class="dga-skip-link" href="#main">تخطَّ إلى المحتوى</a>
  <header class="dga-header dga-header--divider is-enhanced" :class="{ 'is-open': menuOpen }" @keydown.esc="closeMenu">
    <div class="dga-header__inner">
      <a class="dga-header__logo site-name" href="/">{{ siteName }}</a>
      <nav id="main-nav" class="dga-header__nav" aria-label="القائمة الرئيسية">
        <ul>
          <li><a class="dga-header__item" href="/" aria-current="page">الرئيسية</a></li>
          <li><a class="dga-header__item" href="#services">الخدمات</a></li>
          <li><a class="dga-header__item" href="#about">عن الجهة</a></li>
          <li><a class="dga-header__item" href="#contact">تواصل معنا</a></li>
        </ul>
      </nav>
      <ul class="dga-header__actions">
        <li>
          <button ref="toggle" class="dga-header__item dga-header__item--icon dga-header__toggle" type="button"
                  aria-controls="main-nav" aria-label="القائمة" :aria-expanded="menuOpen"
                  @click="menuOpen = !menuOpen">
            <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16" stroke="currentColor" stroke-width="1.75" stroke-linecap="round"/></svg>
          </button>
        </li>
      </ul>
    </div>
  </header>

  <main class="page" id="main" tabindex="-1">
    <section class="hero" aria-labelledby="hero-title">
      <h1 id="hero-title">مرحبًا بك في {{ siteName }}</h1>
      <p>خدمات إلكترونية سهلة ومتاحة للجميع، مبنية وفق معايير هيئة الحكومة الرقمية.</p>
      <div class="actions">
        <a class="dga-btn dga-btn--primary" href="#services">تصفح الخدمات</a>
        <a class="dga-btn dga-btn--secondary-outline" href="#about">تعرّف علينا</a>
      </div>
    </section>

    <section id="services" aria-labelledby="services-title">
      <h2 id="services-title" class="dga-card__title section-title">الخدمات</h2>
      <div class="cards">
        <article v-for="s in services" :key="s.title" class="dga-card dga-card--shadow">
          <div class="dga-card__body">
            <h3 class="dga-card__title"><a href="#services">{{ s.title }}</a></h3>
            <p class="dga-card__description">{{ s.text }}</p>
          </div>
        </article>
      </div>
    </section>

    <div id="about" class="dga-alert dga-alert--info" role="status">
      <div class="dga-alert__body">
        <p class="dga-alert__title">صفحة تجريبية</p>
        <p class="dga-alert__text">كل المكونات المتاحة في <a class="dga-link dga-link--inline" href="/dga/dga-demo.html">صفحة العرض</a>.</p>
      </div>
    </div>
  </main>

  <footer id="contact" class="dga-footer">
    <div class="dga-footer__inner">
      <div class="dga-footer__bottom">
        <div class="dga-footer__meta">
          <ul class="dga-footer__links"><li><a href="#">سياسة الخصوصية</a></li><li><a href="#">شروط الاستخدام</a></li></ul>
          <p class="dga-footer__copyright">جميع الحقوق محفوظة © {{ year }} {{ siteName }}</p>
        </div>
      </div>
    </div>
  </footer>
</template>

<style scoped>
.page { flex: 1; align-content: start; inline-size: 100%; max-inline-size: var(--dga-container-max-width-desktop); margin-inline: auto; padding: var(--dga-section-padding); display: grid; gap: var(--dga-section-gap); box-sizing: border-box; }
.hero h1 { margin: 0 0 var(--dga-spacing-md); font-size: var(--dga-display-md-font-size); line-height: var(--dga-display-md-line-height); font-weight: var(--dga-font-weight-bold); color: var(--dga-text-display); }
.hero p { margin: 0 0 var(--dga-spacing-3xl); max-inline-size: var(--dga-paragraph-max-width); font-size: var(--dga-text-xl-font-size); line-height: var(--dga-text-xl-line-height); color: var(--dga-text-primary-paragraph); }
.actions { display: flex; flex-wrap: wrap; gap: var(--dga-buttons-group-gap); }
.section-title { margin-block-end: var(--dga-spacing-xl); }
.cards { display: grid; gap: var(--dga-spacing-3xl); grid-template-columns: repeat(auto-fill, minmax(min(100%, 280px), 1fr)); }
.site-name { font-weight: var(--dga-font-weight-bold); color: var(--dga-text-primary-sa-flag); }
@media (max-width: 599px) {
  .hero h1 { font-size: var(--dga-display-xs-font-size); line-height: var(--dga-display-xs-line-height); }
  .hero p { font-size: var(--dga-text-lg-font-size); line-height: var(--dga-text-lg-line-height); }
}
</style>
