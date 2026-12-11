<script setup lang="ts">
import { RouterLink, useRouter } from 'vue-router'
import { Mail } from 'lucide-vue-next'
import logo from '../assets/logo.jpg'

const router = useRouter()

const sectionLinks = [
  { id: 'platform', label: 'Platform' },
  { id: 'ecosystem', label: 'Ecosystem' },
  { id: 'benchmark', label: 'Benchmark' },
  { id: 'demo', label: 'Demo' },
  { id: 'resources', label: 'Resources' },
]

function goToSection(id: string) {
  const navigate = router.currentRoute.value.path === '/' ? Promise.resolve() : router.push('/')
  navigate.then(() => {
    requestAnimationFrame(() => {
      document.getElementById(id)?.scrollIntoView({ behavior: 'smooth', block: 'start' })
    })
  })
}
</script>

<template>
  <footer class="border-t border-lime-100 bg-white/80 backdrop-blur-xl">
    <div class="mx-auto grid max-w-[1280px] gap-9 px-6 py-16 md:grid-cols-[1.4fr_1fr_1fr]">
      <div>
        <RouterLink to="/" aria-label="MobiWire home">
          <img :src="logo" alt="MobiWire" class="h-12 w-auto object-contain" />
        </RouterLink>
        <p class="mt-5 max-w-[360px] text-[13px] leading-[1.75] text-[#60705c]">
          MobiWire designs industrial-grade Genio SOM boards and open tools for edge AI developers worldwide.
        </p>
      </div>

      <div>
        <h3 class="text-[11px] font-bold uppercase tracking-[0.18em] text-brand-deep">Explore</h3>
        <div class="mt-4 grid gap-2">
          <button
            v-for="link in sectionLinks"
            :key="link.id"
            type="button"
            class="text-left text-[13px] text-[#60705c] transition-colors hover:text-brand-deep"
            @click="goToSection(link.id)"
          >
            {{ link.label }}
          </button>
          <RouterLink
            to="/benchmark/pr2"
            class="text-[13px] text-[#60705c] transition-colors hover:text-brand-deep"
            active-class="font-semibold text-brand-deep"
          >
            PR2 Results
          </RouterLink>
        </div>
      </div>

      <div>
        <h3 class="text-[11px] font-bold uppercase tracking-[0.18em] text-brand-deep">Contact</h3>
        <a href="mailto:ai@mobiwire.com" class="mt-4 inline-flex items-center gap-2 text-[13px] text-[#60705c] transition-colors hover:text-brand-deep">
          <Mail :size="16" />
          ai@mobiwire.com
        </a>
        <p class="mt-3.5 max-w-[260px] text-[11px] leading-[1.7] text-[#9aa894]">
          Benchmark figures shown on this site are sample data for demonstration purposes.
        </p>
      </div>
    </div>

    <div class="border-t border-lime-100">
      <div class="mx-auto flex max-w-[1280px] flex-col gap-1.5 px-6 py-7 text-[11px] text-[#8b9a84] sm:flex-row sm:items-center sm:justify-between">
        <p>© 2026 MobiWire. All rights reserved.</p>
        <p>Built on MTK Genio · Powered by Edge AI</p>
      </div>
    </div>
  </footer>
</template>
