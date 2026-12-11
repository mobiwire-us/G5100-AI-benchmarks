<script setup lang="ts">
import { Bot, Cpu, Eye, GitBranch, ShieldCheck, Terminal } from 'lucide-vue-next'

const cards = [
  {
    icon: Terminal,
    tag: 'Software',
    title: 'Linux, your way',
    body: 'Official support for Yocto, Debian, Ubuntu and Android 17. Upstream-first Debian images and Canonical Ubuntu builds keep your stack close to mainline, while Genio Pro 5100 adds ROS for robotics.',
    stat: 'Yocto · Debian · Ubuntu · Android',
  },
  {
    icon: Bot,
    tag: 'GenAI',
    title: 'Models that run on-device',
    body: 'NeuroPilot SDK and the IoT AI Hub cover model conversion, profiling and deployment. The 8th-gen NPU runs a 7B-parameter LLM at 23 tokens/s with VLM support — no cloud round-trip required.',
    stat: '23 tokens/s on 7B LLM',
  },
  {
    icon: Eye,
    tag: 'Vision',
    title: 'From sensor to insight',
    body: 'Genio Pro 5100 handles up to 16 camera inputs with triple ISP and three 4K60 displays. Genio 720 pairs dual ISP with YOLOX, ByteTrack and Qwen3 VLM in a single fanless analytics box.',
    stat: 'Up to 16 camera streams',
  },
  {
    icon: ShieldCheck,
    tag: 'Industrial',
    title: 'Built for the long run',
    body: 'Industrial-grade temperature ranges from -40°C to 105°C junction, hardware root of trust, secure boot and TrustZone. Long-term availability reaches 2035 on Genio 720 and 2036 on Genio Pro 5100.',
    stat: '10-year supply commitment',
  },
]
</script>

<template>
  <section id="ecosystem" class="py-[70px] sm:py-[88px]">
    <div class="mx-auto max-w-[1280px] px-6">
      <div class="mb-12 grid gap-6 lg:grid-cols-[1.1fr_.9fr] lg:items-end">
        <div class="max-w-[680px]">
          <p class="text-[12px] font-bold uppercase tracking-[0.26em] text-brand-deep">Genio Ecosystem</p>
          <h2 class="mt-3.5 text-[28px] font-bold leading-tight tracking-[-0.02em] sm:text-[40px]">
            More than silicon. A complete edge AI stack.
          </h2>
          <p class="mt-4 text-[16px] leading-[1.75] text-[#60705c]">
            MobiWire SOMs inherit MediaTek's Genio software ecosystem — mature Linux distributions, AI tooling,
            reference designs and a decade-long supply commitment.
          </p>
        </div>
        <p class="rounded-2xl border border-lime-100 bg-white/60 p-4 text-[12px] leading-relaxed text-[#7a8a74]">
          Platform specifications and ecosystem information on this page are summarized from the
          <a href="https://genio.mediatek.com/" target="_blank" rel="noopener noreferrer" class="font-semibold text-brand-deep underline decoration-lime-300 underline-offset-4 hover:decoration-brand-green">
            MediaTek Genio Developer Center
          </a>.
          Benchmark figures remain MobiWire sample data.
        </p>
      </div>

      <div class="grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
        <article
          v-for="card in cards"
          :key="card.title"
          class="glass group flex flex-col rounded-[24px] p-6 transition-all duration-300 hover:-translate-y-1 hover:shadow-glow"
        >
          <div class="flex h-12 w-12 items-center justify-center rounded-2xl bg-gradient-to-br from-[#e6f6cd] to-[#d1fae5] text-brand-deep">
            <component :is="card.icon" :size="22" />
          </div>
          <p class="mt-5 text-[10px] font-bold uppercase tracking-[0.18em] text-brand-green">{{ card.tag }}</p>
          <h3 class="mt-1.5 text-[17px] font-bold leading-snug">{{ card.title }}</h3>
          <p class="mt-3 flex-1 text-[12px] leading-[1.75] text-[#60705c]">{{ card.body }}</p>
          <div class="mt-5 inline-flex items-center gap-2 rounded-xl bg-[#f0f8e6] px-3 py-2 text-[11px] font-semibold text-brand-deep">
            <GitBranch :size="13" />
            {{ card.stat }}
          </div>
        </article>
      </div>

      <div class="mt-8 flex flex-wrap items-center justify-between gap-4 rounded-[24px] border border-lime-200/70 bg-gradient-to-r from-[#f0f8e6] to-[#e8f7f0] px-7 py-6">
        <div>
          <div class="flex items-center gap-2 text-[11px] font-bold uppercase tracking-[0.16em] text-brand-deep">
            <Cpu :size="14" />
            From 2 TOPS to 53 TOPS
          </div>
          <p class="mt-2 text-[15px] font-semibold">
            Pick the right Genio SOM for your edge AI workload — then scale without changing your software stack.
          </p>
        </div>
        <a href="#benchmark" class="inline-flex shrink-0 items-center gap-2 rounded-full bg-brand-deep px-5 py-2.5 text-[13px] font-semibold text-white shadow-glow transition-all duration-300 hover:-translate-y-0.5 hover:bg-[#1f5d22]">
          Compare Benchmarks
        </a>
      </div>
    </div>
  </section>
</template>
