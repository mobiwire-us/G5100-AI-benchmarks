<script setup lang="ts">
import { ArrowRight, Cpu, Gauge, Layers3 } from 'lucide-vue-next'

const stats = [
  { value: '53 TOPS', label: 'Genio Pro 5100 NPU', icon: Cpu },
  { value: '16 CAM', label: 'Max camera inputs', icon: Gauge },
  { value: '5 SKUs', label: 'Genio SOM family', icon: Layers3 },
]

const bars = [
  { name: 'MobileNetV3-S', value: 100, text: '880 FPS' },
  { name: 'ResNet-50', value: 48, text: '420 FPS' },
  { name: 'YOLOv8n', value: 20, text: '180 FPS' },
  { name: 'DeepLabV3+', value: 6, text: '52 FPS' },
]
</script>

<template>
  <section id="top" class="relative overflow-hidden py-[70px] sm:py-[90px]">
    <div class="pointer-events-none absolute inset-0">
      <span class="hero-orb -left-[120px] -top-[180px] h-[460px] w-[460px] animate-float bg-[#d9f3a8]"></span>
      <span class="hero-orb -right-[130px] top-10 h-[400px] w-[400px] animate-float bg-[#c8ecd0] [animation-delay:-4s]"></span>
      <span class="hero-orb -bottom-[220px] left-[32%] h-[380px] w-[380px] bg-[#ecf8d4]"></span>
    </div>

    <div class="relative z-10 mx-auto grid max-w-[1280px] items-center gap-14 px-6 lg:grid-cols-[1.1fr_.9fr]">
      <div class="max-w-[680px]">
        <div class="inline-flex items-center gap-2.5 rounded-full border border-lime-200 bg-white/70 px-4 py-1.5 text-[11px] font-bold uppercase tracking-[0.18em] text-brand-deep backdrop-blur-md">
          <span class="relative flex h-2 w-2">
            <span class="absolute inline-flex h-full w-full animate-ping rounded-full bg-brand-lime opacity-75"></span>
            <span class="relative inline-flex h-2 w-2 rounded-full bg-brand-lime"></span>
          </span>
          Edge AI, Measured
        </div>

        <h1 class="mt-6 text-[42px] font-bold leading-[1.1] tracking-[-0.035em] sm:text-[56px] lg:text-[68px]">
          Powering Edge AI<br />with <span class="gradient-text">Genio SOM</span>
        </h1>

        <p class="mt-6 max-w-[620px] text-[16px] leading-[1.75] text-[#60705c] sm:text-[18px]">
          Explore real inference numbers for MobiWire system-on-modules built on the MTK Genio platform.
          Compare frames per second, latency, power draw and memory footprint across production-ready AI models.
        </p>

        <div class="mt-8 flex flex-wrap gap-3.5">
          <a
            href="#benchmark"
            class="inline-flex items-center gap-2 rounded-full bg-brand-deep px-6 py-3 text-sm font-semibold text-white shadow-glow transition-all duration-300 hover:-translate-y-0.5 hover:bg-[#1f5d22]"
          >
            Explore Benchmarks
            <ArrowRight :size="16" />
          </a>
          <a
            href="#demo"
            class="inline-flex items-center rounded-full border border-lime-200 bg-white/75 px-6 py-3 text-sm font-semibold text-brand-deep backdrop-blur-md transition-all duration-300 hover:-translate-y-0.5 hover:border-brand-lime hover:bg-white"
          >
            View Live Demos
          </a>
        </div>

        <div class="mt-14 grid max-w-[620px] grid-cols-3 gap-4">
          <div v-for="stat in stats" :key="stat.label" class="border-l-2 border-[#b7dc85] pl-4">
            <component :is="stat.icon" :size="20" class="mb-2 text-brand-green" />
            <div class="text-[17px] font-bold leading-tight sm:text-[21px]">{{ stat.value }}</div>
            <div class="mt-0.5 text-[12px] text-[#7a8a74]">{{ stat.label }}</div>
          </div>
        </div>
      </div>

      <div class="relative mx-auto w-full max-w-[520px]">
        <div class="absolute -inset-3 rotate-[3deg] rounded-[38px] bg-gradient-to-br from-lime-200/65 to-emerald-200/60"></div>
        <div class="glass relative rounded-[32px] p-7">
          <div class="flex items-start justify-between gap-3">
            <div>
              <p class="text-[11px] font-bold uppercase tracking-[0.18em] text-brand-deep">Inference Snapshot</p>
              <p class="mt-1 text-[13px] text-[#7a8a74]">Genio Pro 5100 SOM · INT8</p>
            </div>
            <span class="whitespace-nowrap rounded-full bg-[#f0f8e6] px-3 py-1 text-[11px] font-bold text-brand-deep">Sample Data</span>
          </div>

          <div class="mt-7 grid gap-[18px]">
            <div v-for="bar in bars" :key="bar.name">
              <div class="mb-2 flex justify-between text-[12px] text-[#46563f]">
                <span>{{ bar.name }}</span>
                <strong class="font-semibold text-brand-deep">{{ bar.text }}</strong>
              </div>
              <div class="h-2.5 overflow-hidden rounded-full bg-[#eef7e4]">
                <div
                  class="h-full rounded-full bg-gradient-to-r from-[#92d447] to-brand-deep transition-[width] duration-1000"
                  :style="{ width: `${bar.value}%` }"
                ></div>
              </div>
            </div>
          </div>

          <div class="mt-7 grid grid-cols-3 gap-3 border-t border-lime-100 pt-5 text-center">
            <div v-for="item in [{v:'4.8 W',l:'Typical power'},{v:'5.6 ms',l:'YOLO latency'},{v:'118 MB',l:'Model memory'}]" :key="item.l">
              <strong class="text-[18px] font-bold">{{ item.v }}</strong>
              <span class="text-[11px] text-[#7a8a74]">{{ item.l }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </section>
</template>
