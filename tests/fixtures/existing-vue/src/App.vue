<template>
  <nav class="navbar"><a href="/">Home</a></nav>
  <main>
    <h1>خدمات</h1>
    <div class="card"><h2 class="card-title">خدمة</h2><button class="btn btn-primary" @click="count++">ابدأ {{ count }}</button></div>
  </main>
</template>

<script setup>
import { ref } from "vue";
const count = ref(0);
</script>

<style scoped>
main { padding-left: 24px; }
.card { box-shadow: 0 2px 4px #00000022; }
</style>
