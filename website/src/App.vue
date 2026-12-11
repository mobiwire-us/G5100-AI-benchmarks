<script setup lang="ts">
import Header from './components/Header.vue'
import Footer from './components/Footer.vue'
</script>

<template>
  <div class="relative min-h-screen overflow-hidden">
    <Header />
    <main class="relative z-[1] pt-20">
      <RouterView />
    </main>
    <Footer />
  </div>
</template>
